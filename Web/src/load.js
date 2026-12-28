// Fetching with progress, unpacking models, decoding pictures.
import * as THREE from 'three'; import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const F = __FILES__; export const url = (p) => p + (F[p] ? '?' + F[p] : '');
const got = {}, want = { 'ship/ship.bin': 10.6e6 }; export const progress = { on: () => {} };
const report = () => { let a = 0, b = 0; for (const k in want) { b += want[k]; a += Math.min(got[k] ?? 0, want[k]); } progress.on(b ? a / b : 0); };
export async function grab(p) {
  const r = await fetch(url(p)); if (!r.ok) throw Error(`${p}: ${r.status}`); const n = +r.headers.get('content-length') || want[p] || 3e5; want[p] = n; const R = r.body.getReader(), out = []; let len = 0;
  for (;;) { const { done, value } = await R.read(); if (done) break; out.push(value); len += value.length; got[p] = len; report(); } got[p] = n; report(); return new Blob(out);
}
export async function bin(p) { let b = await grab(p); const h = new Uint8Array(await b.slice(0, 2).arrayBuffer()); if (h[0] === 31 && h[1] === 139) b = await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).blob(); return new Uint8Array(await b.arrayBuffer()); }
export const json = async (p) => JSON.parse(await (await grab(p)).text());
export const gfx = { light: false, aniso: 8 };
/** A picture as a texture. Colour pictures are sRGB, everything else is plain data. */
export async function tex(p, { srgb = false, wrap = THREE.RepeatWrapping, max = 1e5 } = {}) {
  const b = await grab(p), o = { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let i = await createImageBitmap(b, o); const cap = gfx.light ? Math.min(max, 2048) : max;
  if (i.width > cap) { const s = cap / i.width, w = cap, h = Math.max(1, Math.round(i.height * s)); i.close(); i = await createImageBitmap(b, { ...o, resizeWidth: w, resizeHeight: h, resizeQuality: 'high' }); }
  const t = new THREE.Texture(i); t.flipY = false; t.wrapS = t.wrapT = wrap; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = gfx.aniso; t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; setTimeout(() => i.close?.(), 0); }; return t;
}
/** big pieces are cut into blocks of a few thousand faces, so what is out of sight is never drawn (same corners, shorter lists) */
function chunks(I, P, scale) {
  const out = [], go = (t) => { if (t.length <= 7000) { out.push(t); return; } const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < t.length; i += 7) for (let k = 0; k < 3; k++) { const x = P[I[t[i] * 3] * 16 + k]; if (x < lo[k]) lo[k] = x; if (x > hi[k]) hi[k] = x; } let ax = 0; for (let k = 1; k < 3; k++) if (hi[k] - lo[k] > hi[ax] - lo[ax]) ax = k; if ((hi[ax] - lo[ax]) / 32767 * scale < 3.5) { out.push(t); return; } const m = (lo[ax] + hi[ax]) / 2, a = [], b = []; for (const q of t) (P[I[q * 3] * 16 + ax] < m ? a : b).push(q); if (!a.length || !b.length) { out.push(t); return; } go(a); go(b); };
  const n = I.length / 3; if (n <= 7000) return [I]; go(Array.from({ length: n }, (_, i) => i)); return out.map((t) => { const x = new Uint32Array(t.length * 3); t.forEach((q, i) => { x[i * 3] = I[q * 3]; x[i * 3 + 1] = I[q * 3 + 1]; x[i * 3 + 2] = I[q * 3 + 2]; }); return x; });
}
/** ship.bin -> { part: { info, geos: [{ mat, geo }] } } */
export async function model(what = 'ship/ship') {
  const [J, B] = await Promise.all([json(what + '.json'), bin(what + '.bin'), MeshoptDecoder.ready]), out = {}; const S = 32;
  for (const p of J.parts) {
    const geos = p.groups.map((g) => {
      const V = new Uint8Array(g.verts * S), I = new Uint32Array(g.tris * 3); MeshoptDecoder.decodeVertexBuffer(V, g.verts, S, B.subarray(g.v[0], g.v[0] + g.v[1])); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(I.buffer), I.length, 4, B.subarray(g.i[0], g.i[0] + g.i[1]));
      if (g.mat.startsWith('win') && p.name.startsWith('ring')) { const N = new Int16Array(V.buffer), T = new Float32Array(V.buffer); for (let k = 0; k < g.verts; k++) if (N[k * 16 + 4] < -29000) { const y = T[k * 8 + 5], f = Math.floor(y); T[k * 8 + 5] = f + 1 - (y - f); } } /* on the rings, down is outwards: turn the rooms on the front side the right way up */
      const G = new THREE.BufferGeometry(), i16 = new THREE.InterleavedBuffer(new Int16Array(V.buffer), S / 2), f32 = new THREE.InterleavedBuffer(new Float32Array(V.buffer), S / 4), u8 = new THREE.InterleavedBuffer(V, S);
      G.setAttribute('position', new THREE.InterleavedBufferAttribute(i16, 3, 0, true)); G.setAttribute('normal', new THREE.InterleavedBufferAttribute(i16, 3, 4, true)); G.setAttribute('uv', new THREE.InterleavedBufferAttribute(f32, 2, 4, false)); G.setAttribute('color', new THREE.InterleavedBufferAttribute(u8, 4, 24, true)); G.setAttribute('lit', new THREE.InterleavedBufferAttribute(u8, 4, 28, true));
      return chunks(I, new Int16Array(V.buffer), p.scale).map((ix) => { const c = new THREE.BufferGeometry(); for (const k in G.attributes) c.setAttribute(k, G.attributes[k]); c.setIndex(new THREE.BufferAttribute(g.verts < 65536 ? new Uint16Array(ix) : ix, 1)); const b = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < ix.length; i++) b.expandByPoint(v.fromBufferAttribute(G.attributes.position, ix[i])); c.boundingBox = b; c.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); return { mat: g.mat, geo: c }; });
    }).flat(); out[p.name] = { info: p, geos }; if (J.strut) out.strut = J.strut;
  } return out;
}
