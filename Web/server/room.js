// The rules of the crew mission. The same code runs in three places: in the browser (playing alone), in the local server (server/dev.js) and on Cloudflare (cloudflare/worker.js).
export const TIME = 480, MAX = 8, SEATS = ['Orange', 'Blue', 'Green', 'Yellow', 'Red', 'Violet', 'White', 'Teal'];
export const KINDS = { tear: { need: 3.4, name: 'Seal the torn wings' }, fire: { need: 4.2, name: 'Put out the fires' }, can: { need: 1.6, name: 'Bring coolant to the reactor' }, dish: { need: 6.5, name: 'Free the frozen dishes' }, clamp: { need: 4, name: 'Release the reactor core' } };
/** more crew, more damage. The core can only be released when everything else is done */
export function plan(crew) { const n = Math.min(MAX, Math.max(1, crew)), T = [], add = (k, c) => { for (let i = 0; i < c; i++) T.push({ id: T.length, k, i, p: 0, done: 0, by: -1, at: null }); }; add('tear', Math.min(12, 3 + 2 * n)); add('fire', Math.min(10, 2 + n)); add('can', Math.min(8, 1 + n)); add('dish', Math.min(4, 1 + (n >> 1))); add('clamp', Math.min(8, 3 + n)); return T; }
const num = (a, n, m) => Array.isArray(a) && a.length === n && a.every((x) => Number.isFinite(x) && Math.abs(x) <= m);
export class Room {
  /** io: to(id, message), all(message, except), now() in ms, run(on) starts or stops tick() once a second, size(n) tells how many are in */
  constructor(io) { this.io = io; this.P = new Map(); this.phase = 'lobby'; this.T = []; this.seed = 1; this.ends = 0; this.left = 0; this.sent = 0; this.dirty = false; }
  get open() { return this.phase === 'run' && this.T.every((t) => t.done || t.k === 'clamp'); }
  crew() { return [...this.P].map(([, p]) => p.seat); }
  state() { return { t: 'm', phase: this.phase, seed: this.seed, left: this.phase === 'run' ? Math.max(0, this.ends - this.io.now()) : this.left, open: this.open, T: this.T.map((t) => [t.k, t.i, +t.p.toFixed(3), t.done, t.by, t.at]) }; }
  join(id, seat) { if (this.P.has(id)) return true; if (this.P.size >= MAX) return false; const used = new Set(this.crew()); if (seat === undefined || used.has(seat)) { seat = 0; while (used.has(seat)) seat++; } this.P.set(id, { seat, at: this.io.now(), n: 0, w: 0 }); this.io.to(id, { t: 'you', seat, crew: this.crew() }); this.io.to(id, this.state()); this.io.all({ t: 'in', seat }, id); this.io.size?.(this.P.size); return true; }
  leave(id) { const p = this.P.get(id); if (!p) return; this.P.delete(id); for (const t of this.T) if (t.k === 'can' && t.by === p.seat && !t.done) { t.by = -1; t.at = p.p ?? null; this.dirty = true; } this.io.all({ t: 'out', seat: p.seat }); this.io.size?.(this.P.size); if (!this.P.size) { this.phase = 'lobby'; this.T = []; this.io.run(false); } else this.flush(true); }
  msg(id, m) {
    const p = this.P.get(id), now = this.io.now(); if (!p || !m || typeof m !== 'object') return; if (now - p.w > 1000) { p.w = now; p.n = 0; } if (++p.n > 40) return;   // nobody needs more than 40 messages a second
    if (m.t === 's') { if (!num(m.p, 3, 4000) || !num(m.q, 4, 1.01)) return; const dt = Math.min((now - p.at) / 1000, .35); p.at = now; p.p = m.p; const f = m.f & 31, w = Number.isInteger(m.w) ? m.w : -1; this.io.all({ t: 's', i: p.seat, p: m.p, q: m.q, f, w }, id); if (w >= 0) this.work(p, w, dt); }
    else if (m.t === 'take') { const t = this.T[m.id]; if (this.phase === 'run' && t?.k === 'can' && !t.done && t.by < 0 && !this.T.some((x) => x.by === p.seat && !x.done)) { t.by = p.seat; t.at = null; this.flush(true); } }
    else if (m.t === 'drop') { for (const t of this.T) if (t.k === 'can' && t.by === p.seat && !t.done) { t.by = -1; t.p = 0; t.at = p.p ?? null; this.flush(true); } }
    else if (m.t === 'go' && this.phase !== 'run') { this.phase = 'run'; this.seed = 1 + Math.floor(Math.random() * 2e9); this.T = plan(this.P.size); for (const [, q] of this.P) q.at = now; this.ends = now + TIME * 1000; this.io.run(true); this.flush(true); }
    else if (m.t === 'wave') this.io.all({ t: 'wave', i: p.seat }, id);
  }
  work(p, i, dt) { const t = this.T[i]; if (this.phase !== 'run' || !t || t.done || t.k === 'clamp' && !this.open || t.k === 'can' && t.by !== p.seat) return; t.p = Math.min(1, t.p + dt / KINDS[t.k].need); this.dirty = true; if (t.p >= 1) { t.done = 1; this.io.all({ t: 'done', id: i, i: p.seat }); if (this.T.every((x) => x.done)) { this.left = Math.max(0, this.ends - this.io.now()); this.phase = 'won'; this.io.run(false); } this.flush(true); } else this.flush(); }
  tick() { if (this.phase !== 'run') return; for (const [id, p] of [...this.P]) if (this.io.now() - p.at > 20000) { /* silent for too long: the page is gone or asleep */ this.leave(id); this.io.kick?.(id); } if (this.phase !== 'run') return; if (this.io.now() >= this.ends) { this.phase = 'lost'; this.left = 0; this.io.run(false); } this.flush(true); }
  flush(now) { const t = this.io.now(); if (!now && (!this.dirty || t - this.sent < 150)) return; this.sent = t; this.dirty = false; this.io.all(this.state()); }
}
/** five letters that cannot be misread */
export const code = () => Array.from({ length: 5 }, () => 'ABCDEFGHJKLMNPRSTUVWXYZ'[Math.floor(Math.random() * 23)]).join('');
export const isCode = (s) => /^[A-HJ-NPR-Z]{5}$/.test(s);
