// The line to the other crew members. Alone, the rules (server/room.js) run right here, without any server.
import { Room } from '../server/room.js';
/** the crew server: its own small Worker for the public site, this computer's own server everywhere else */
const HOST = location.hostname === 'saturn.at-christmas.workers.dev' ? 'https://saturn-crew.at-christmas.workers.dev' : location.hostname === 'localhost' && +new URLSearchParams(location.search).get('crewport') ? `http://localhost:${+new URLSearchParams(location.search).get('crewport')}` : location.origin;
export const anyCrew = async () => (await (await fetch(HOST + '/crew-any', { cache: 'no-store' })).json()).code;
export class Net {
  constructor(on) { addEventListener('pagehide', () => this.ws?.close()); addEventListener('pageshow', (e) => { if (e.persisted && this.code) this.dial(); }); setInterval(() => { if (this.ws?.readyState === 1) this.ws.send('b'); }, 15000); this.on = on; this.code = null; this.ws = null; this.room = null; this.tries = 0; }
  get live() { return !!this.room || this.ws?.readyState === 1; }
  solo() { this.close(); let timer = 0; this.room = new Room({ to: (id, m) => queueMicrotask(() => this.on(m)), all: (m, x) => { if (x !== 'me') queueMicrotask(() => this.on(m)); }, now: () => performance.now(), run: (on) => { clearInterval(timer); timer = on ? setInterval(() => this.room?.tick(), 1000) : 0; } }); this.stopTimer = () => clearInterval(timer); this.room.join('me'); }
  /** a crew with others: five letters */
  join(code, open = false) { this.close(); this.code = code; this.open = open; this.dial(); }
  dial() { const w = this.ws = new WebSocket(`${HOST.replace(/^http/, 'ws')}/crew/${this.code}${this.open ? '?open' : ''}`); let ok = false; w.onopen = () => { ok = true; }; w.onmessage = (e) => { if (w !== this.ws) return; this.tries = 0; try { this.on(JSON.parse(e.data)); } catch { /* not for us */ } }; w.onclose = (e) => { if (w !== this.ws) return; if (e.code === 4001) { this.close(); this.on({ t: 'full' }); return; } if (this.tries++ < 6) { this.on({ t: 'lost-line' }); setTimeout(() => { if (w === this.ws) this.dial(); }, 400 * 1.7 ** this.tries); } else { this.close(); this.on({ t: 'no-line' }); } }; }
  send(m) { if (this.room) this.room.msg('me', m); else if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(m)); }
  close() { this.stopTimer?.(); this.stopTimer = null; this.room = null; const w = this.ws; this.ws = null; this.code = null; this.tries = 0; w?.close(); }
}
