"""blender -b --factory-startup --python 5_inside.py -- [look|bake] [rooms...]
look: quick pictures of the rooms into the folder given by OUT. bake: light into Web/raw/lm_*.npy and the shapes into Web/raw/inside.*"""
import bpy, sys, os, math, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); RAW = os.path.join(HERE, '..', 'Web', 'raw'); import meshkit as mk, inside as I; from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; mode = A[0]; which = A[1:] or list(I.ROOMS)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[1].default_value = 0.
mats = {m: None for m in mk.MATS}
for k, (c, r, me, e) in I.MAT.items():
    q = mats['i_' + k] = bpy.data.materials.new('i_' + k); q.use_nodes = True; b = q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1) if not e else (.02, .02, .02, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me * .5
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
S.cycles.device = 'GPU'
EYES = dict(node=[(0, 0, 0)], node1=[(0, 0, 0)], tube=[(0, 0, 0)], hub=[(0, 0, 0)], airlock=[(0, 0, 0)], bridge=[(0, 0, 0)], lift=[(0, 0, 1.3)], view=[(0, 0, 0)], cargo=[(0, 0, 0)], reactor=[(-10, 4, 0), (-10, -4, 0), (0, 5, 5), (0, -5, -5), (9, 5, 0)], pod=[(-.6, 0, 0)], cockpit=[(.2, 0, .3)])
def turn(o, n, m):
    """Every separate piece is turned the right way: closed ones face outwards, open round ones (walls, rings) face the people in the room"""
    import bmesh; me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen = np.zeros(len(bm.faces), bool); bent = I.ROOMS[n][1]; eyes = EYES.get(n) or [tuple(q) for q in I.bend(np.array([(x, y, 1.6) for x in (-12, -6.9, -2.4, 6.9, 12) for y in (-4.4, -.3, 4.4)]))]; eyes = [Vector(e) for e in eyes]; glass = [i for i, x in enumerate(me.materials) if x.name in ('i_glass', 'i_leaf', 'i_leafb', 'i_clothw')]; f0 = 0
    from mathutils.bvhtree import BVHTree; tree = BVHTree.FromBMesh(bm); rnd = bm.faces.layers.int['round']
    for f in bm.faces:
        if seen[f.index]: continue
        st, isl = [f], []; seen[f.index] = True
        while st:
            q = st.pop(); isl.append(q)
            for e in q.edges:
                for k in e.link_faces:
                    if not seen[k.index]: seen[k.index] = True; st.append(k)
        out_ = all(me.materials[k.material_index].name == 'i_outer' for k in isl)   # the outer hull looks outwards
        if len(isl) < 6 and all(k.material_index in glass for k in isl) or len(isl) < 3: continue
        ed = {e for k in isl for e in k.edges}; rim = sum(e.calc_length() for e in ed if len(e.link_faces) == 1); area = sum(k.calc_area() for k in isl); size = math.sqrt(area) + 1e-9
        if len({e for e in ed if len(e.link_faces) == 1}) == 4 and len(isl) <= 40 and any(len(k.verts) == 4 for k in isl) and rim < size * 3.2 and len(isl) in (9, 10): continue    # a box without its back
        if rim < size * .04 or isl[0][rnd] == 2:
            c = sum((k.calc_center_median() for k in isl), Vector()) / len(isl); vol = sum((k.calc_center_median() - c).dot(k.normal) * k.calc_area() for k in isl)
            if vol < 0: [k.normal_flip() for k in isl]; f0 += 1
        elif isl[0][rnd] == 1:   # open and made on the lathe or bent from a line (boxes and panels are right as they are): the side with more free space in front of it is the one people see
            free = [0., 0.]; pick_ = isl if len(isl) <= 60 else [isl[int(q)] for q in np.linspace(0, len(isl) - 1, 60)]
            for k in pick_:
                c = k.calc_center_median(); nn = k.normal.copy()
                for q, sg in enumerate((1, -1)):
                    h = tree.ray_cast(c + nn * sg * .0015, nn * sg, 4.); free[q] += (h[3] if h[0] is not None else 4.) * k.calc_area()
            if free[1] > free[0] * 1.02: [k.normal_flip() for k in isl]; f0 += 1
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(32)); soften(me); me.update(); print('TURNED', n, f0); flicker(me, n); backs(me, n, eyes)
def soften(me):
    """stuffed things have no hard edges"""
    soft = {i for i, x in enumerate(me.materials) if x.name in ('i_cush', 'i_cushd', 'i_clothw', 'i_clothb', 'i_clotho', 'i_leafb')}; a = me.attributes.get('sharp_edge')
    if not a or not soft: return
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); le = np.empty(len(me.loops), np.int32); me.loops.foreach_get('edge_index', le); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); own = np.isin(np.repeat(mi, lt), list(soft)); ok = np.ones(len(me.edges), bool); np.logical_and.at(ok, le, own); v = np.empty(len(me.edges), bool); a.data.foreach_get('value', v); a.data.foreach_set('value', v & ~ok)
def backs(me, n, eyes):
    """look around from the eyes: which surfaces are seen from behind?"""
    from mathutils.bvhtree import BVHTree; T = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); bad = {}; N = 2500; tot = 0
    for e in eyes:
        for i in range(N):
            z = 1 - 2 * (i + .5) / N; r = math.sqrt(1 - z * z); d = Vector((math.cos(i * 2.399963) * r, math.sin(i * 2.399963) * r, z)); o = e
            for _ in range(6):
                h = T.ray_cast(o, d)
                if h[0] is None: break
                m = me.materials[me.polygons[h[2]].material_index].name
                if m == 'i_glass': o = h[0] + d * .002; continue
                tot += 1
                if h[1].dot(d) > .02 and m not in ('i_leaf', 'i_leafb'): b = bad.setdefault(m, [0, tuple(round(x, 2) for x in h[0])]); b[0] += 1
                break
    print('BACKS', n, sum(b[0] for b in bad.values()), 'of', tot, sorted(bad.items(), key=lambda q: -q[1][0])[:4])
def flicker(me, n):
    """two surfaces in the same place, looking the same way, flicker on screen: name them"""
    from mathutils.bvhtree import BVHTree; co = [v.co for v in me.vertices]; P = [tuple(p.vertices) for p in me.polygons]; T = BVHTree.FromPolygons(co, P); bad = {}; A = 0.
    for p in me.polygons:
        if p.area < .004: continue
        nm = me.materials[p.material_index].name; cs = [p.center] + [p.center.lerp(co[v], .7) for v in p.vertices]
        for c in cs[:5]:
            for loc, nn, k, d in T.find_nearest_range(c, .0025):
                if k <= p.index or nn.dot(p.normal) < .995 or me.polygons[k].area < .004 or set(P[k]) & set(P[p.index]): continue
                key = (nm, me.materials[me.polygons[k].material_index].name)
                if nm == key[1] == 'i_outer' or nm == key[1] and nm in ('i_leaf', 'i_leafb'): continue
                b = bad.setdefault(key, [0, tuple(round(x, 2) for x in c)]); b[0] += 1; break
    if bad: print('FLICKER', n, sum(b[0] for b in bad.values()), sorted(bad.items(), key=lambda q: -q[1][0])[:4])
def I_ROUND(isl):
    """made on the lathe: many faces, none of them a box side"""
    return len(isl) >= 12
DEC, SPOT = {}, {}
def places(m, bent):
    """where people can sit or lie, and controls: feet, height of the eyes, where they look"""
    out = []
    for q in getattr(m, 'spots', []):
        (x, y, z), (dx, dy) = q['p'], q['d']; a = x / I.R0 if bent else 0.; p = I.bend(np.array([(x, y, z)]))[0] if bent else np.array((x, y, z)); d = np.array((math.cos(a) * dx, dy, math.sin(a) * dx)); out.append({**q, 'p': [round(float(v), 3) for v in (p[0], p[2], -p[1])], 'd': [round(float(v), 3) for v in (d[0], d[2], -d[1])]})
    return out
def decals(m, bent):
    """the flat hardware and labels: corners (n, 4, 3), place in the detail sheet (n, 4, 2), which kind"""
    D = getattr(m, 'D', [])
    if not D: return None
    P = np.array([d[0] for d in D]); return (I.bend(P.reshape(-1, 3)).reshape(P.shape) if bent else P), np.array([d[1] for d in D]), np.array([d[2] == 'decal' for d in D])
def show(n):
    """for pictures: the decals as an object of their own"""
    if DEC.get(n) is None: return
    P, U, k = DEC[n]; me = bpy.data.meshes.new('dec'); N = len(P); me.vertices.add(N * 4); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(N * 4); me.loops.foreach_set('vertex_index', np.arange(N * 4, dtype=np.int32)); me.polygons.add(N); me.polygons.foreach_set('loop_start', np.arange(N, dtype=np.int32) * 4); uv = me.uv_layers.new(); uv.data.foreach_set('uv', U.astype(np.float32).ravel()); me.update(calc_edges=True); o = bpy.data.objects.new('dec', me); C.objects.link(o)
    q = bpy.data.materials.get('dec') or bpy.data.materials.new('dec'); q.use_nodes = True; t = q.node_tree; b = t.nodes['Principled BSDF']; x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.environ['KIT']); t.links.new(x.outputs[0], b.inputs['Base Color']); t.links.new(x.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5; me.materials.append(q)
def make(n):
    f, bent, size = I.ROOMS[n]; m = f(); o = m.build(n, C, mats); me = o.data; me.attributes.new('round', 'INT', 'FACE').data.foreach_set('value', np.array([1 if t == 'round' else 2 if t == 'solid' else 0 for t in m.T], np.int32))
    if bent:
        import bmesh; bm = bmesh.new(); bm.from_mesh(me)   # long pieces need corners along the bend
        for _ in range(4):
            e = [x for x in bm.edges if abs(x.verts[0].co.x - x.verts[1].co.x) > 2.3]
            if not e: break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
        bm.to_mesh(me); bm.free(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); me.vertices.foreach_set('co', I.bend(V.reshape(-1, 3)).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(32)); me.update()
    turn(o, n, m); o['n'] = n; DEC[n] = decals(m, bent); SPOT[n] = places(m, bent); return o, size
if mode == 'check':
    for n in which:
        for o in list(C.objects): bpy.data.objects.remove(o)
        make(n)
if mode == 'look':
    OUT = os.environ['OUT']; S.cycles.samples = int(os.environ.get('N', 48)); S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1280, 720; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = float(os.environ.get('EX', .4)); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(cam); S.camera = cam; cam.data.lens = 19
    CAM = dict(lobby=((-9, -1.5, 1.65), (3, 1.6, 1.3)), cabins=((-9.2, 0, 1.62), (6, 0, 1.25)), lounge=((11, 2.6, 1.7), (-3, -2.2, 1.1)), garden=((-12, -.6, 1.7), (3, 1.2, 1.3)), mess=((-12, 1.2, 1.7), (3, -.5, 1.2)), tube=((-3.8, 0, 0), (4, .3, -.1)), node=((-3.2, 1, .6), (1, -2, -.3)), hub=((-2.4, .3, .3), (1, -.3, -.6)), airlock=((-3.6, .3, .5), (3, 0, .0)), lift=((0, -2.6, 1.6), (0, 1, 1.2)), bridge=((7.0, 1.0, -.35), (-2, -.35, -.95)), node1=((-3.2, 1, .6), (1, -2, -.3)), lab=((-13, .5, 1.7), (3, -2, 1.2)), gym=((-13, 1.5, 1.7), (3, -1, 1.2)), medbay=((-13, 1.5, 1.7), (2, -1, 1.1)), view=((-3.8, 0, 0), (4, .3, -.1)), cargo=((-7.5, .3, .2), (4, -.4, -.3)), reactor=((-12.5, 6.5, 3.), (6, -2, -1.5)), pod=((-2.5, .3, .3), (2, 0, -.2)), cockpit=((1.75, 0, .55), (-1.4, 0, -.05)))
    for n in which:
        for o in list(C.objects):
            if o != cam: bpy.data.objects.remove(o)
        o, _ = make(n); show(n); g = bpy.data.materials['i_glass']; a, b = CAM[n]; I2 = I.bend if I.ROOMS[n][1] else lambda q: np.asarray(q, float); a, b = I2(np.array([a]))[0], I2(np.array([b]))[0]; cam.location = a; cam.rotation_euler = Matrix(mk.frame(a, np.array(a) - np.array(b), np.cross((0, 0, 1), np.array(a) - np.array(b))).tolist()).to_euler(); S.render.filepath = f'{OUT}/in_{n}.png'; bpy.ops.render.render(write_still=True); print('ROOM', n, 'faces', len(o.data.polygons), flush=True)
if mode == 'bake':
    E = lambda a, b, r=2.4: [((x, 0, 0), (d, 0, 0), r) for x, d in ((a, -1), (b, 1)) if x is not None]
    ENDS = dict(tube=E(-4.1, 4.1), node=E(-3.7, 3.7) + [((0, s * 3.9, 0), (0, s, 0), 2.4) for s in (-1, 1)], hub=E(-1.9, 1.9), airlock=E(-4.1, None), view=E(-4.1, 4.1), cargo=E(-8.4, 8.4), reactor=E(-14.6, None), pod=E(-2.8, None), bridge=E(None, 8.2))
    LAMP = dict(lobby=(5.6, 5.6, 3.4), cabins=(2.7, 2.7, 2.85), lounge=(6.4, 5.8, 3.7), garden=(6.4, 6.4, 3.8), mess=(6., 6., 3.5), lab=(5.5, 5.5, 3.4), gym=(6., 6., 3.6), medbay=(5.5, 5.5, 3.4)); PROBE = dict(node=(0, 0, 0), lift=(0, 0, 1.4), bridge=(3.2, 0, -.6), reactor=(-9, 4, 0), pod=(-1.2, 0, 0), cockpit=(.0, 0, .35))
    S.cycles.samples = int(os.environ.get('N', 700)); S.cycles.max_bounces = 7; S.cycles.diffuse_bounces = 6; S.cycles.sample_clamp_indirect = 3.; S.cycles.use_denoising = False; S.render.bake.margin = 5; S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = True; S.render.bake.use_pass_color = False
    bufs = []; pos = 0; J = dict(parts=[]); PI2 = math.pi / 2; AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], np.float32); tag = '_'.join(which) if A[1:] else 'all'
    def put(a):
        global pos; b = a.tobytes(); b += b'\0' * (-len(b) % 4); bufs.append(b); q = pos; pos += len(b); return q
    for n in which:
        for o in list(C.objects): bpy.data.objects.remove(o)
        o, size = make(n); me = o.data
        if n in LAMP:   # lamps on the light strips: they are not seen, but light the room without specks
            col = tuple(I.MAT['grow' if n == 'garden' else 'lightc' if n in ('lab', 'medbay') else 'light'][0]); lw, rw, h = LAMP[n]
            for k in range(I.BAYS):
                x = -I.L / 2 + I.BAY * (k + .5); at = [(I.TF(sd, x, w, h) @ I.T4(0, I.SL / 2 - .17, .15), .14, 11.) for sd, w in ((-1, lw), (1, rw))] + [(I.CF(x, sd * y, h - .12), .16, 9.) for sd, w in ((-1, lw), (1, rw)) if w > 3 for y in (3.0,)]
                for M, wd, pw in at:
                    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 1.6, wd; l.energy = pw; l.color = col; q = bpy.data.objects.new('p', l); C.objects.link(q); a = x / I.R0; R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); p = M[:3, 3]; o3 = I.bend(p[None])[0]; X, Y, Z = (R @ M[:3, c] for c in range(3)); q.matrix_world = Matrix(np.vstack([np.column_stack([X, -Y, -Z, o3]), (0, 0, 0, 1)]).tolist())
        for q, d, rr in ENDS.get(n, []):   # light that comes in from the next piece, otherwise the edges where they meet stay black
            l = bpy.data.lights.new('e', 'AREA'); l.shape = 'DISK'; l.size = rr * 2; l.energy = 2.6 * rr * rr; l.color = (1., .88, .74); o2 = bpy.data.objects.new('e', l); C.objects.link(o2); o2.location = Vector(q) + Vector(d) * 1.3; o2.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
        g = [i for i, x in enumerate(me.materials) if x.name == 'i_glass']   # the glass lets light pass, so it is left out while baking
        uv = me.uv_layers.new(name='LM'); me.uv_layers.active = uv; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.2 / size, area_weight=.2, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        im = bpy.data.images.new('lm', size, size, float_buffer=True, is_data=True)
        for q in me.materials: t = q.node_tree; x = t.nodes.get('LMT') or t.nodes.new('ShaderNodeTexImage'); x.name = 'LMT'; x.image = im; t.nodes.active = x
        if g: t = bpy.data.materials['i_glass'].node_tree; out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(tr.outputs[0], out.inputs[0])
        bpy.ops.object.bake(type='DIFFUSE'); px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px); np.save(f'{RAW}/lm_{n}.npy', px.reshape(size, size, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im)
        me.calc_loop_triangles(); nl, nv, nt = len(me.loops), len(me.vertices), len(me.loop_triangles); co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); u1 = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u1); u1 = u1.reshape(-1, 2); u2 = np.empty(nl * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', u2); u2 = u2.reshape(-1, 2)
        tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm); P = co[vi] @ AX.T; nr = nr @ AX.T; scale = float(np.abs(P).max()) * 1.0001
        V = np.zeros(nl, dtype=[('p', '<i2', 4), ('n', '<i2', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('l', '<u2', 2)]); V['p'][:, :3] = np.round(P / scale * 32767); V['n'][:, :3] = np.round(nr * 1023) * 32; V['u'] = np.round(u1 * 4096) / 4096; V['c'] = 255; W3 = P[tl]; e = [np.linalg.norm(W3[:, a] - W3[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))]; thin = np.linalg.norm(np.cross(W3[:, 1] - W3[:, 0], W3[:, 2] - W3[:, 0]), axis=1) / (np.max(e, 0) + 1e-9) < .021; worn = np.isin(tm, [k for k, q in enumerate(me.materials) if q.name[2:] in ('frame', 'gun', 'gasket', 'steel', 'desk', 'wallb', 'wall', 'yellow', 'ceil', 'beige')]); V['c'][tl[worn & ~thin].ravel(), :3] = 212; V['l'] = np.round(np.clip(u2, 0, 1) * 65535); G = []
        for k, q in enumerate(x.name for x in me.materials):
            t = tl[tm == k].ravel()
            if len(t): u, inv = np.unique(V[t].view('V32').reshape(-1), return_inverse=True); G.append(dict(mat=q[2:], verts=len(u), tris=len(t) // 3, v=put(np.frombuffer(u.tobytes(), np.uint8)), i=put(inv.astype(np.uint32))))
        if DEC[n] is not None:   # labels and switches lie on a surface: they take their light from the place below them
            from mathutils.bvhtree import BVHTree; Pd, Ud, kd = DEC[n]; T3 = vi[tl]; B = BVHTree.FromPolygons([tuple(q) for q in co], [tuple(int(v) for v in q) for q in T3]); m1 = Pd.mean(1); nd = np.cross(Pd[:, 1] - Pd[:, 0], Pd[:, 3] - Pd[:, 0]); nd /= np.linalg.norm(nd, axis=1)[:, None]; Ld = np.zeros((len(Pd), 4, 2)); lost = 0
            for k in range(len(Pd)):
                best, area = None, 0.
                for loc, nn, t, dist in B.find_nearest_range(tuple(m1[k]), .035 if n not in ('node', 'lift') else .14):
                    q = co[T3[t]]; ar = np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])); fc = np.cross(q[1] - q[0], q[2] - q[0]) @ nd[k] / (ar + 1e-12)
                    if fc > (.85 if n not in ('node', 'lift') else .55) and ar > area: best, area = t, ar
                if best is None: lost += 1; best = min(B.find_nearest_range(tuple(m1[k]), .2) or [(0, 0, 0, 9.)], key=lambda q: q[3])[2]
                q = co[T3[best]]; e1, e2 = q[1] - q[0], q[2] - q[0]; G2 = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]]); w_ = np.linalg.lstsq(G2, np.stack([(Pd[k] - q[0]) @ e1, (Pd[k] - q[0]) @ e2]), rcond=None)[0].T; w_ = np.clip(w_, -.15, 1.15); uvq = u2[tl[best]]; Ld[k] = uvq[0] + w_[:, :1] * (uvq[1] - uvq[0]) + w_[:, 1:] * (uvq[2] - uvq[0])
            for nm, sel in (('trim', ~kd), ('decal', kd)):
                N_ = int(sel.sum())
                if not N_: continue
                Vd = np.zeros(N_ * 4, dtype=V.dtype); Vd['p'][:, :3] = np.round(Pd[sel].reshape(-1, 3) @ AX.T / scale * 32767); Vd['n'][:, :3] = np.round(np.repeat(nd[sel], 4, 0) @ AX.T * 1023) * 32; Vd['u'] = Ud[sel].reshape(-1, 2); Vd['c'] = 255; Vd['l'] = np.round(np.clip(Ld[sel].reshape(-1, 2), 0, 1) * 65535); ix = (np.arange(N_)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).astype(np.uint32); G.append(dict(mat=nm, verts=N_ * 4, tris=N_ * 2, v=put(np.frombuffer(Vd.tobytes(), np.uint8)), i=put(ix.ravel())))
            print('LABELS', n, len(Pd), 'lost', lost)
        if n not in ('cockpit',) or True:   # what the room looks like from its middle, for reflections
            cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(cam); S.camera = cam; cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; pp = np.array(PROBE.get(n, (I.BAY / 2, 0, 1.45) if I.ROOMS[n][1] else (.6, 0, 0)), float); cam.location = I.bend(pp[None])[0] if I.ROOMS[n][1] else pp; cam.rotation_euler = (PI2, 0, 0); cam.data.clip_start = .02
            for q in list(C.objects):
                if q.type == 'LIGHT' and q.name.startswith('p'): q.hide_render = True
            S.render.resolution_x, S.render.resolution_y = 256, 128; S.cycles.samples, k0 = 160, S.cycles.samples; S.cycles.use_denoising = True; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.filepath = f'{RAW}/pr_{n}.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f'{RAW}/pr_{n}.exr'); px2 = np.empty(256 * 128 * 4, np.float32); im.pixels.foreach_get(px2); np.save(f'{RAW}/pr_{n}.npy', px2.reshape(128, 256, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im); os.remove(f'{RAW}/pr_{n}.exr'); S.cycles.samples = k0; S.cycles.use_denoising = False
        J['parts'].append(dict(name=n, spots=SPOT[n], probe=[round(float(v), 3) for v in (pp[0], pp[2], -pp[1])], scale=scale, lo=P.min(0).round(3).tolist(), hi=P.max(0).round(3).tolist(), groups=G)); L3 = px.reshape(-1, 4)[:, :3]; lum = L3[L3.max(1) > 1e-5].mean(1); print('BAKED', n, nt, 'tris', 'light', np.percentile(lum, [5, 25, 50, 75, 95]).round(4), flush=True)
    open(f'{RAW}/inside_{tag}.bin', 'wb').write(b''.join(bufs)); json.dump(J, open(f'{RAW}/inside_{tag}.json', 'w'))
