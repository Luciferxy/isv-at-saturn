// Packs raw/ship.bin (from scripts/web_export.py) into public/ship: reordered for the graphics chip, meshopt, then gzip.   node pack.mjs lander does the same with raw/lander.bin (scripts/lander.py) into public/moon.
import { MeshoptEncoder } from 'meshoptimizer'; import fs from 'node:fs'; import zlib from 'node:zlib';
const what = process.argv[2] ?? 'ship', to = what === 'ship' ? 'ship' : 'moon'; await MeshoptEncoder.ready; const J = JSON.parse(fs.readFileSync(`raw/${what}.json`)), raw = fs.readFileSync(`raw/${what}.bin`), S = 32, out = []; let pos = 0;
const put = (b) => { out.push(b); const p = pos; pos += b.length; return [p, b.length]; };
for (const p of J.parts) for (const g of p.groups) {
  const V = new Uint8Array(raw.subarray(g.v, g.v + g.verts * S)), I = new Uint32Array(raw.buffer.slice(raw.byteOffset + g.i, raw.byteOffset + g.i + g.tris * 12)); const [map, n] = MeshoptEncoder.reorderMesh(I, true, true), R = new Uint8Array(n * S);
  for (let k = 0; k < g.verts; k++) if (map[k] !== 0xffffffff) R.set(V.subarray(k * S, k * S + S), map[k] * S);
  g.verts = n; g.v = put(MeshoptEncoder.encodeVertexBuffer(R, n, S)); g.i = put(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(I.buffer), I.length, 4));
}
const z = zlib.gzipSync(Buffer.concat(out), { level: 9 }); fs.writeFileSync(`public/${to}/${what}.bin`, z); fs.writeFileSync(`public/${to}/${what}.json`, JSON.stringify(J)); console.log(what, (z.length / 1e6).toFixed(2), 'MB');
