import { DurableObject } from 'cloudflare:workers'; import { Room, MAX, code, isCode } from '../../../server/room.js';
const OK = /^(https:\/\/saturn\.at-christmas\.workers\.dev|http:\/\/localhost(:\d+)?)$/;
export default { async fetch(q, env) {
  const u = new URL(q.url), from = q.headers.get('origin') ?? ''; if (!OK.test(from)) return new Response('Only for the Saturn game', { status: 403 });
  if (u.pathname === '/crew-any') return Response.json({ code: await env.LOBBY.getByName('all').find() }, { headers: { 'access-control-allow-origin': from, vary: 'origin', 'cache-control': 'no-store' } });
  const c = u.pathname.slice(6); if (!u.pathname.startsWith('/crew/') || !isCode(c)) return new Response('Not found', { status: 404 }); if (q.headers.get('upgrade') !== 'websocket') return new Response('Expected a WebSocket', { status: 426 }); return env.CREW.getByName(c).fetch(q);
} };
/** one crew. Sleeps while nobody plays, so waiting costs nothing */
export class Crew extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.S = new Map(); this.timer = null; ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('b', 'b'));
    this.room = new Room({ to: (id, m) => this.send(id, JSON.stringify(m)), all: (m, x) => { const s = JSON.stringify(m); for (const id of this.S.keys()) if (id !== x) this.send(id, s); }, now: Date.now, kick: (id) => { const w = this.S.get(id); this.S.delete(id); try { w?.close(4000, 'silent'); } catch { /* it was gone */ } }, run: (on) => { clearInterval(this.timer); this.timer = on ? setInterval(() => this.room.tick(), 1000) : null; this.report(); }, size: () => this.report() });
    for (const w of ctx.getWebSockets()) { const a = w.deserializeAttachment(); if (!a) continue; this.S.set(a.id, w); this.open = a.open; this.name = a.name; this.room.P.set(a.id, { seat: a.seat, at: Date.now(), n: 0, w: 0 }); } }
  send(id, s) { try { this.S.get(id)?.send(s); } catch { /* closing */ } }
  report() { if (this.open) this.ctx.waitUntil(this.env.LOBBY.getByName('all').report(this.name, this.room.P.size, this.room.phase === 'run')); }
  fetch(q) { const u = new URL(q.url), [here, there] = Object.values(new WebSocketPair()), id = crypto.randomUUID(); this.name = u.pathname.slice(6); if (u.searchParams.has('open')) this.open = true; if (this.room.P.size >= MAX) { there.accept(); there.send('{"t":"full"}'); there.close(4001, 'full'); return new Response(null, { status: 101, webSocket: here }); } this.ctx.acceptWebSocket(there); this.S.set(id, there); this.room.join(id); there.serializeAttachment({ id, seat: this.room.P.get(id).seat, open: !!this.open, name: this.name }); return new Response(null, { status: 101, webSocket: here }); }
  webSocketMessage(w, m) { const a = w.deserializeAttachment(); if (!a || typeof m !== 'string' || m.length > 600) return; try { this.room.msg(a.id, JSON.parse(m)); } catch { /* not for us */ } }
  webSocketClose(w) { const a = w.deserializeAttachment(); if (!a) return; this.S.delete(a.id); this.room.leave(a.id); } webSocketError(w) { this.webSocketClose(w); }
}
/** knows which open crews still have room */
export class Lobby extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.L = new Map(); }
  report(name, n, run) { if (n) this.L.set(name, { n, run, at: Date.now() }); else this.L.delete(name); }
  find() { let best = null; for (const [k, o] of this.L) { if (Date.now() - o.at > 36e5) { this.L.delete(k); continue; } if (o.n < MAX && (!best || +o.run < +best[1].run || o.run === best[1].run && o.n > best[1].n)) best = [k, o]; } const c = best?.[0] ?? code(); if (!best) this.L.set(c, { n: 1, run: false, at: Date.now() }); return c; }
}
