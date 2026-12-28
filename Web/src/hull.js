// What is solid: the ship's real surfaces (public/ship/solid.bin, made by solid.mjs), asteroids, shuttles, drones. Nobody passes through.
import * as THREE from 'three'; import { MeshBVH } from 'three-mesh-bvh'; import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'; import { json, bin } from './load.js';
const V = (...a) => new THREE.Vector3(...a), hit = { point: V(), distance: 0, faceIndex: 0 }, a = V(), b = V(), c = V(), ray = new THREE.Ray();
export async function loadHull(ship, belt) {
  const [L, B] = await Promise.all([json('ship/solid.json'), bin('ship/solid.bin'), MeshoptDecoder.ready]), G = {};
  for (const p of L) { const v = new Uint8Array(p.verts * 8), I = new Uint32Array(p.tris * 3); MeshoptDecoder.decodeVertexBuffer(v, p.verts, 8, B.subarray(p.v[0], p.v[0] + p.v[1])); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(I.buffer), I.length, 4, B.subarray(p.i[0], p.i[0] + p.i[1])); const s = new Int16Array(v.buffer), f = new Float32Array(p.verts * 3); for (let i = 0; i < p.verts; i++) { f[i * 3] = Math.max(s[i * 4] / 32767, -1); f[i * 3 + 1] = Math.max(s[i * 4 + 1] / 32767, -1); f[i * 3 + 2] = Math.max(s[i * 4 + 2] / 32767, -1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(f, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); G[p.name] = shape(g); await 0; }
  return new Hull(ship, belt, G);
}
export const shape = (g) => { g.computeBoundingSphere(); return { bvh: new MeshBVH(g, { maxLeafSize: 8, indirect: false }), s: g.boundingSphere }; };
export class Hull {
  constructor(ship, belt, G) {
    this.ship = ship; this.belt = belt; this.L = []; this.last = new Map(); for (const k in ship.parts) { const P = ship.parts[k], n = k.startsWith('wing') ? 'wing' : k.startsWith('engine') ? 'engine' : k; if (G[n]) this.L.push({ part: k, o: P.body, node: P.node, ...G[n] }); } this.shuttle = G.shuttle; this.rocks = new Map();
  }
  /** things that come and go */
  join(life) { for (const f of life.ferries) this.L.push({ part: f.name, o: f.n.children[0], node: f.n, on: f.n, ...this.shuttle }); this.life = life; }
  rock(o) { const g = o.geo; let s = this.rocks.get(g); if (!s) { const f = new THREE.BufferGeometry(); f.setAttribute('position', g.attributes.position.clone()); f.setIndex(g.index.clone()); this.rocks.set(g, s = shape(f)); } return s; }
  /** every solid whose surroundings reach p: f(solid, matrix, scale) */
  each(p, reach, skip, f) {
    for (const q of this.L) { if (q.off || q.part === skip || q.on && (!q.on.visible || skip === 'life')) continue; const m = q.o.matrixWorld, s = q.k = m.getMaxScaleOnAxis(); if (a.copy(q.s.center).applyMatrix4(m).distanceTo(p) > q.s.radius * s + reach) continue; f(q); }
    const B = this.belt; if (B.group.visible) { const l = B.grid.get(Math.floor(p.x / B.cell) + ',' + Math.floor(p.y / B.cell) + ',' + Math.floor(p.z / B.cell)); if (l) for (const o of l) if (o.big && o.p.distanceTo(p) < o.r * 1.02 + reach) { const s = this.rock(o); f(o.q ??= { part: 'asteroid', rock: o, o: o.m, node: o.m, k: o.r * 2, ...s }); } }
  }
  /** nearest surface: { d, n, part, rock }. Beyond `reach` only a lower bound */
  probe(p, skip, reach = 3) {
    let d = reach, best = null, n = null, rock = null; this.each(p, d, skip, (q) => { const l = b.copy(p).applyMatrix4(c4.copy(q.o.matrixWorld).invert()), r = q.bvh.closestPointToPoint(l, hit, 0, d / q.k * 1.0001); if (!r) return; const w = c.copy(hit.point).applyMatrix4(q.o.matrixWorld), e = w.distanceTo(p); if (e < d) { d = e; best = q; n = (n ?? V()).copy(p).sub(w); } });
    const B = this.belt; if (B.group.visible) { const l = B.grid.get(Math.floor(p.x / B.cell) + ',' + Math.floor(p.y / B.cell) + ',' + Math.floor(p.z / B.cell)); if (l) for (const o of l) if (!o.big) { const e = o.p.distanceTo(p) - o.r; if (e < d) { d = e; best = { part: 'asteroid', rock: o }; n = (n ?? V()).copy(p).sub(o.p); } } }
    if (this.ice?.on) { const o = this.ice.near(p, d); if (o) { d = o.d; best = { part: 'ice', rock: o.rock }; n = (n ?? V()).copy(p).sub(o.rock.p); } }
    if (this.life && skip !== 'life') for (const o of this.life.drones) { if (o.name === skip) continue; const e = o.p.distanceTo(p) - .13; if (e < d) { d = e; best = { part: o.name }; n = (n ?? V()).copy(p).sub(o.p); } }
    return best ? { d, n: n.lengthSq() > 1e-12 ? n.normalize() : null, part: best.part, rock: best.rock ?? null } : { d: reach, n: null, part: null, rock: null };
  }
  /** first surface of one part along a line, in that part's own coordinates */
  ray(part, p, d) { const q = this.L.find((x) => x.part === part), s = q.o.scale.x, h = q.bvh.raycastFirst(ray.set(a.copy(p).sub(q.o.position).divideScalar(s), d), THREE.DoubleSide); if (!h) return null; const n = h.face.normal.clone(); if (n.dot(d) > 0) n.negate(); return { p: h.point.clone().multiplyScalar(s).add(q.o.position), n }; }
  /** does the way from p to q cross a surface? The share of the way that is free, 1 if all of it */
  cast(p, q, skip) { let t = 1; const l = p.distanceTo(q); if (l < 1e-6) return 1; this.each(p, l, skip, (s) => { const m = c4.copy(s.o.matrixWorld).invert(); ray.origin.copy(p).applyMatrix4(m); ray.direction.copy(q).applyMatrix4(m).sub(ray.origin); const L = ray.direction.length(); ray.direction.divideScalar(L); const h = s.bvh.raycastFirst(ray, THREE.DoubleSide, 0, L * t); if (h) t = Math.min(t, h.distance / L); }); return t; }
  /** Moves a ball of radius r from where it was to p. Surfaces may move too: the way is followed as each surface sees it, so a turning ring sweeps you along instead of through you.
      mem: where the ball was last time, seen from every solid nearby. Returns what it touches */
  slide(p, v, r, mem, dt, last = true, skip) {
    let touch = null; const seen = new Set();
    this.each(p, r + .6 + v.length() * dt * 2, skip, (q) => { const key = q.rock ?? q.part, m = q.o.matrixWorld, l = b.copy(p).applyMatrix4(c4.copy(m).invert()), was = mem.get(key); seen.add(key);
      if (was) { ray.origin.copy(was.l); ray.direction.copy(l).sub(was.l); const L = ray.direction.length(); if (L > 1e-7) { ray.direction.divideScalar(L); const h = q.bvh.raycastFirst(ray, THREE.DoubleSide, 0, L); if (h) { /* stop in front of the surface it would have gone through */ const n = h.face.normal.clone(); if (n.dot(ray.direction) > 0) n.negate(); c.copy(h.point).addScaledVector(n, r / q.k).applyMatrix4(m); p.copy(c); } } } });
    for (let i = 0; i < 4; i++) { const h = this.probe(p, skip, r + .02); if (h.d >= r || !h.n) break; p.addScaledVector(h.n, r - h.d + 1e-4); const s = this.speed(h, p, mem, dt), k = c.copy(v).sub(s).dot(h.n); if (k < 0) { v.addScaledVector(h.n, -k * 1.18); touch = { ...h, k: -k }; } else touch ??= { ...h, k: 0 }; }
    // remember, but never a place beyond a surface
    this.each(p, r + 1.2, skip, (q) => { const key = q.rock ?? q.part, l = b.copy(p).applyMatrix4(c4.copy(q.o.matrixWorld).invert()); let w = mem.get(key); if (!w) mem.set(key, w = { l: V(), m: q.o.matrixWorld.clone() }); w.l.copy(l); if (last) w.m.copy(q.o.matrixWorld); seen.add(key); }); for (const k of mem.keys()) if (!seen.has(k)) mem.delete(k);
    return touch;
  }
  /** how fast the surface itself moves at p */
  speed(h, p, mem, dt) { const w = mem.get(h.rock ?? h.part), q = this.L.find((x) => x.part === h.part) ?? h.rock?.q, o = (this.sp ??= V()).set(0, 0, 0); if (!w || !q || dt < 1e-4) return o; const l = b.copy(p).applyMatrix4(c4.copy(q.o.matrixWorld).invert()); return o.copy(p).sub(l.applyMatrix4(w.m)).divideScalar(dt).clampLength(0, 8); }
  node(o) { return o.part && this.ship.extra?.[o.part] ? this.ship.extra[o.part].node : o.part === 'ice' ? this.ice.handle(o.rock) : o.rock ? this.belt.handle(o.rock) : this.ship.parts[o.part].node; }
}
const c4 = new THREE.Matrix4();
