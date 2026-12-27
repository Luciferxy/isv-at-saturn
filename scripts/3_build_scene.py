"""blender -b --factory-startup --python 3_build_scene.py   -> Saturn_ISV.blend"""
import bpy, sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
import materials as mt, ship as sp
from meshkit import MB, unit
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.name = 'ISV at Saturn'; root_c = S.collection
S.unit_settings.system = 'METRIC'; S.unit_settings.scale_length = 10.; S.render.fps = 24; S.frame_start, S.frame_end = 1, 240
mats = mt.ship_materials(); root, shuttle = sp.build_ship(mats, root_c)

# ------------------------------------------------ hero camera (matches the scene art)
cams = bpy.data.collections.new('Cameras_Lights'); root_c.children.link(cams)
def camera(name, loc, target, lens, roll=0.):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = .1; c.clip_end = 80000; o = bpy.data.objects.new(name, c); cams.objects.link(o)
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); o.matrix_world = Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z'); return o
LENS = 50.
hero = camera('CAM_Hero', (-47., -85., 62.), (57.5, 2.2, -.5), LENS, math.radians(1.5)); S.camera = hero
S.render.resolution_x, S.render.resolution_y = 3840, 2160
bpy.context.view_layer.update(); CM = hero.matrix_world.copy(); CR = np.array(CM.to_3x3()); CP = np.array(CM.translation)
def cdir(x, y, z): return CR @ np.array([x, y, z], float)                       # camera space -> world
def ray(sx, sy, f=LENS / 36): return unit(cdir((sx - .5) / f, (.5 - sy) * 9 / 16 / f, -1.))  # screen 0..1 (top-left) -> world

# ------------------------------------------------ Saturn, rings, moons (scaled proxy: 1 unit = 20 km at 3013 units radius)
sat = bpy.data.collections.new('Saturn_System'); root_c.children.link(sat)
RS = 3013.4; D = RS / math.sin(math.atan(.305 * 36 / LENS)); C = CP + ray(.712, .475) * D
sun = unit(cdir(-.80, .43, .36)); sun_ship = unit(cdir(-.60, .52, .62)); pole = unit(cdir(.235, .93, .30)); pole = unit(pole)
z = pole; x = unit(np.cross((.3, .2, 1.), z)); y = np.cross(z, x); PM = Matrix(((x[0], y[0], z[0], C[0]), (x[1], y[1], z[1], C[1]), (x[2], y[2], z[2], C[2]), (0, 0, 0, 1)))
print('sun elevation over ring plane', math.degrees(math.asin(sun @ pole)), 'camera elevation', math.degrees(math.asin(unit(CP - C) @ pole)))

def sphere(name, r, seg, mat, flat=1.):
    m = MB(0); n = seg // 2; T = np.linspace(0, math.pi, n + 1); P = np.linspace(0, 2 * math.pi, seg + 1); t, p = np.meshgrid(T, P, indexing='ij')
    V = np.stack([r * np.sin(t) * np.cos(p), r * np.sin(t) * np.sin(p), r * flat * np.cos(t)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); w = seg + 1
    F = np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], -1); U = np.stack([p / (2 * math.pi), 1 - t / math.pi], -1).reshape(-1, 2)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', U[F].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sat.objects.link(o); return o

g = mt.G('Saturn Clouds'); tc = g.n('ShaderNodeTexCoord'); im = g.n('ShaderNodeTexImage', {0: tc.outputs['UV']}, image=mt.img('saturn_albedo', False), interpolation='Cubic'); hi = g.n('ShaderNodeTexImage', {0: tc.outputs['UV']}, image=mt.img('saturn_height'))
fc = g.n('ShaderNodeLayerWeight', {0: .5}).outputs[1]; dark = g.ramp(fc, [(0., 1.), (.55, .93), (.86, .60), (1., .30)])     # limb darkening through haze
col = g.mix(1., g.n('ShaderNodeHueSaturation', {'Saturation': .95, 'Value': .88, 'Color': im}), dark, 'MULTIPLY'); saturn_mat = g.end(g.n('ShaderNodeBsdfDiffuse', {0: col, 1: .3, 2: g.n('ShaderNodeBump', {'Strength': .25, 'Distance': 4., 'Height': hi})}))
planet = sphere('Saturn', RS, 768, saturn_mat, .902); planet.matrix_world = PM @ Matrix.Rotation(math.radians(205), 4, 'Z')

g = mt.G('Saturn Limb Haze'); geo = g.n('ShaderNodeNewGeometry'); nv = g.vmath('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming']); lit = g.math('ADD', g.vmath('DOT_PRODUCT', geo.outputs['Normal'], tuple(sun)), -.04, clamp=True)
rim = g.ramp(nv, [(0, 0.), (.07, .10), (.135, .8), (.16, 1.), (.22, .42), (.36, .08), (.6, 0.)], 'EASE'); s = g.math('MULTIPLY', g.math('MULTIPLY', rim, g.math('SUBTRACT', 1., geo.outputs['Backfacing'])), g.math('POWER', lit, .8)); e = g.n('ShaderNodeEmission', {0: (.36, .46, .62), 1: g.math('MULTIPLY', s, .55)})
hz = sphere('Saturn_Limb_Haze', RS * 1.012, 512, g.end(g.n('ShaderNodeAddShader', {0: e, 1: g.n('ShaderNodeBsdfTransparent')})), .904); hz.matrix_world = PM
for a in ('shadow', 'diffuse', 'glossy'): setattr(hz, 'visible_' + a, False)

# rings: real boundaries, radius measured in the shader
KM = RS / 60268.; R0, R1 = 66900 * KM, 141500 * KM; n = 1440; A = np.linspace(0, 2 * math.pi, n, endpoint=False); q = 1 / math.cos(math.pi / n)
V = [(r * math.cos(a), r * math.sin(a), 0) for r in (R0 * .995, R1 * q) for a in A]; F = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
g = mt.G('Saturn Rings'); ob = g.n('ShaderNodeTexCoord').outputs['Object']; rad = g.vmath('LENGTH', ob); u = g.math('DIVIDE', g.math('SUBTRACT', rad, R0), R1 - R0); im = g.n('ShaderNodeTexImage', {0: g.n('ShaderNodeCombineXYZ', {0: u, 1: .5})}, image=mt.img('rings', False), extension='CLIP'); im.image.alpha_mode = 'CHANNEL_PACKED'
clump = g.ramp(g.noise(ob, .02, 12, .72).outputs[0], [(.3, .90), (.7, 1.08)]); c = g.vmath('SCALE', g.mix(1., im.outputs[0], clump, 'MULTIPLY'), scale=.80); N = tuple(pole)
df = g.n('ShaderNodeBsdfDiffuse', {0: c}); tr = g.n('ShaderNodeBsdfTranslucent', {0: g.vmath('SCALE', c, scale=.5)}); sh = g.n('ShaderNodeAddShader', {0: df, 1: tr}); vd = g.n('ShaderNodeCameraData').outputs['View Distance']; near = g.math('MULTIPLY', g.ramp(g.math('DIVIDE', vd, 2600.), [(.10, 0.), (.45, .55), (1., 1.)]), im.outputs[1])  # up close the sheet dissolves into real particles
ringmat = g.end(g.n('ShaderNodeMixShader', {0: near, 1: g.n('ShaderNodeBsdfTransparent'), 2: sh}))
me = bpy.data.meshes.new('Saturn_Rings'); me.from_pydata(V, [], F); me.materials.append(ringmat); rings = bpy.data.objects.new('Saturn_Rings', me); sat.objects.link(rings); rings.matrix_world = PM

def moon(name, pos, r, col, bump, haze=None):
    g = mt.G(name + ' Surface'); ob = g.n('ShaderNodeTexCoord').outputs['Object']; k = 1 / r; a = g.noise(ob, 2.2 * k, 9, .6).outputs[0]; cr = g.n('ShaderNodeTexVoronoi', {'Vector': ob, 'Scale': 7 * k}).outputs[0]
    h = g.math('ADD', a, g.math('MULTIPLY', g.ramp(cr, [(0, 0.), (.28, 0.), (.36, 1.), (.5, .6)]), .35)); c = g.mix(g.ramp(a, [(.35, 0.), (.65, 1.)]), tuple(v * .72 for v in col), col)
    if haze: c = col
    o = sphere(name, r, 128, g.end(g.n('ShaderNodeBsdfDiffuse', {0: c, 1: .4, 2: g.n('ShaderNodeBump', {'Strength': bump, 'Distance': r * .05, 'Height': h})}))); o.location = pos; return o
moon('Enceladus', CP + ray(.333, .285) * 9000, 56., (.86, .88, .90), .7); moon('Titan', CP + ray(.175, .075) * 14000, 60., (.80, .48, .16), 0., True); moon('Mimas', CP + ray(.055, .56) * 15000, 20., (.6, .59, .57), .7)

# ------------------------------------------------ light: one hard distant sun, warm bounce comes from Saturn itself
l = bpy.data.lights.new('Sun_5800K', 'SUN'); l.energy = 5.2; l.angle = math.radians(.25); l.color = (1., .955, .90); lo = bpy.data.objects.new('Sun_5800K', l); cams.objects.link(lo); lo.matrix_world = Vector(sun).to_track_quat('Z', 'Y').to_matrix().to_4x4()
# amber planet-shine on the ship only: big soft light from Saturn's direction (keeps the shadow side readable, as on the lighting sheet)
fl = bpy.data.lights.new('Saturn_Bounce', 'SUN'); fl.energy = .42; fl.angle = math.radians(60); fl.color = (1., .74, .46); fo = bpy.data.objects.new('Saturn_Bounce', fl); cams.objects.link(fo); fo.matrix_world = Vector(unit(C - np.array([60, 0, 0.]))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
rl = bpy.data.lights.new('Cold_Sky_Fill', 'SUN'); rl.energy = .26; rl.angle = math.radians(120); rl.color = (.62, .76, 1.); ro = bpy.data.objects.new('Cold_Sky_Fill', rl); cams.objects.link(ro); ro.matrix_world = Vector(unit(cdir(-.5, -.3, .8))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
only = bpy.data.collections['ISV_Ship']; lo.light_linking.receiver_collection = sat
l2 = l.copy(); l2.name = 'Sun_5800K_Ship'; l2.energy = 6.2; ls = bpy.data.objects.new('Sun_5800K_Ship', l2); cams.objects.link(ls); ls.matrix_world = Vector(sun_ship).to_track_quat('Z', 'Y').to_matrix().to_4x4(); ls.light_linking.receiver_collection = only
for o in (fo, ro): o.light_linking.receiver_collection = only

# ------------------------------------------------ stars (camera rays only)
W = bpy.data.worlds.new('Deep Space'); S.world = W; W.use_nodes = True; t = W.node_tree; t.nodes.clear(); N_ = t.nodes.new; Lk = t.links.new
tc = N_('ShaderNodeTexCoord'); out = N_('ShaderNodeOutputWorld'); add = None
def M(op, a, b=0., cl=False):
    n = N_('ShaderNodeMath'); n.operation = op; n.use_clamp = cl
    for i, v in enumerate((a, b)):
        if isinstance(v, bpy.types.NodeSocket): Lk(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
tot = None
for sc, size, br, keep in ((90., .055, 1.6, .72), (240., .11, .8, .60), (34., .024, 5., .80)):
    v = N_('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; Lk(tc.outputs['Generated'], v.inputs['Vector']); sp_ = N_('ShaderNodeSeparateColor'); Lk(v.outputs['Color'], sp_.inputs[0])
    d = M('POWER', M('SUBTRACT', 1., M('DIVIDE', v.outputs['Distance'], size), True), 1.8); k = M('POWER', M('DIVIDE', M('SUBTRACT', sp_.outputs[0], keep), 1 - keep, True), 3.); s = M('MULTIPLY', M('MULTIPLY', d, k), br); hue = N_('ShaderNodeBlackbody'); Lk(M('ADD', M('MULTIPLY', sp_.outputs[1], 7500.), 3800.), hue.inputs[0])
    e = N_('ShaderNodeVectorMath'); e.operation = 'SCALE'; Lk(hue.outputs[0], e.inputs[0]); Lk(s, e.inputs['Scale'])
    if tot is None: tot = e.outputs[0]
    else: a = N_('ShaderNodeVectorMath'); a.operation = 'ADD'; Lk(tot, a.inputs[0]); Lk(e.outputs[0], a.inputs[1]); tot = a.outputs[0]
nz = N_('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 9.; Lk(tc.outputs['Generated'], nz.inputs['Vector']); rp = N_('ShaderNodeValToRGB'); Lk(nz.outputs[0], rp.inputs[0]); rp.color_ramp.elements[0].position = .42; rp.color_ramp.elements[0].color = (.0008, .0011, .0018, 1); rp.color_ramp.elements[1].position = .85; rp.color_ramp.elements[1].color = (.0045, .0062, .010, 1)
a = N_('ShaderNodeVectorMath'); a.operation = 'ADD'; Lk(tot, a.inputs[0]); Lk(rp.outputs[0], a.inputs[1]); bg = N_('ShaderNodeBackground'); Lk(a.outputs[0], bg.inputs[0]); lp = N_('ShaderNodeLightPath'); Lk(lp.outputs['Is Camera Ray'], bg.inputs[1]); Lk(bg.outputs[0], out.inputs[0])

# ------------------------------------------------ shuttle: on approach, port side
shuttle.matrix_world = Matrix.Translation(CP + ray(.735, .80) * 150) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(7), 4, 'Y') @ Matrix.Rotation(math.radians(-14), 4, 'X')
# extra cameras
camera('CAM_Side', (60, -190, 8), (60, 0, 0), 50); camera('CAM_Engines', (143, -25, 15), (108, 0, 0), 38); camera('CAM_Rings_Close', (12., -23., 9.), (36., 0, 1.), 32); camera('CAM_Tanks', (70., -20., 15.), (69., 0., .5), 34); camera('CAM_Nose', (-9., -15., 6.), (13., 0., .3), 35)

# ------------------------------------------------ render settings + lens glare
S.render.engine = 'CYCLES'; cy = S.cycles; cy.device = 'GPU'; cy.samples = 384; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .012; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 5; cy.transparent_max_bounces = 48; cy.sample_clamp_indirect = 6.; cy.caustics_reflective = cy.caustics_refractive = False
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1
ng = bpy.data.node_groups.new('ISV Lens', 'CompositorNodeTree'); S.compositing_node_group = ng; ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
r = ng.nodes.new('CompositorNodeRLayers'); b = ng.nodes.new('CompositorNodeGlare'); b.inputs['Type'].default_value = 'Bloom'; b.inputs['Threshold'].default_value = 1.6; b.inputs['Strength'].default_value = .22; b.inputs['Size'].default_value = .5; b.inputs['Maximum'].default_value = 12.
b.inputs['Quality'].default_value = 'High'; o = ng.nodes.new('NodeGroupOutput'); ng.links.new(r.outputs['Image'], b.inputs['Image']); ng.links.new(b.outputs['Image'], o.inputs[0]); r.location.x = -400; o.location.x = 400
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '16'; S.render.filepath = '//renders/'
# ================================================ second scene: low pass over the ring particles
S2 = S.copy(); S2.name = 'ISV over the Ring Plane'; S2.use_fake_user = True
r.scene = S; ng2 = ng.copy(); ng2.name = 'ISV Lens (Ring Plane)'; S2.compositing_node_group = ng2; [setattr(n, 'scene', S2) for n in ng2.nodes if n.type == 'R_LAYERS']
for c in (cams, sat, bpy.data.collections['6_Transport_Shuttle']):
    if c.name in S2.collection.children: S2.collection.children.unlink(c)
c2 = bpy.data.collections.new('RingPlane_Set'); S2.collection.children.link(c2); ZP = -30.
C2 = np.array([60., 0, 0]) + unit((.70, .60, 0)) * RS * 1.86; C2[2] = ZP
inst = bpy.data.objects.new('Saturn_System_Instance', None); inst.instance_type = 'COLLECTION'; inst.instance_collection = sat; c2.objects.link(inst)
inst.matrix_world = Matrix.Translation(C2) @ Matrix.Rotation(math.radians(5), 4, 'X') @ PM.inverted() if False else Matrix.Translation(C2) @ PM.inverted()
g = mt.G('Ring Ice'); ob = g.n('ShaderNodeTexCoord').outputs['Object']; a = g.noise(ob, 2.2, 10, .65).outputs[0]; rnd = g.n('ShaderNodeObjectInfo').outputs['Random']
cc = g.mix(g.ramp(a, [(.35, 0.), (.7, 1.)]), (.20, .185, .17), (.66, .70, .74)); ice = g.end(g.bsdf(Base_Color=g.mix(1., cc, g.ramp(rnd, [(0, .35), (1, 1.05)]), 'MULTIPLY'), Roughness=.55, Subsurface_Weight=0., Normal=g.n('ShaderNodeBump', {'Strength': 1., 'Distance': .22, 'Height': a})))
import bmesh; from mathutils import noise as mn
R = np.random.default_rng(5); cam2 = np.array([-40., -66., -21.])
for k in range(8):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5 if k < 3 else 4, radius=.5); of = Vector(R.random(3) * 50); st = Vector(R.uniform(.65, 1.2, 3))
    planes = [(unit(R.normal(size=3)), R.uniform(.30, .44)) for _ in range(11)]
    for v in bm.verts:
        p = np.array(v.co)
        for nrm, dd in planes: # chipped facets
            ex = p @ nrm - dd
            if ex > 0: p = p - nrm * ex * .92
        p = Vector(p); v.co = Vector([p[i] * st[i] for i in range(3)]) * (1 + .20 * mn.fractal(p * 3 + of, 1., 2., 5))
    me = bpy.data.meshes.new(f'Ice_{k}'); bm.to_mesh(me); bm.free(); me.materials.append(ice); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); rock = bpy.data.objects.new(f'Ice_{k}', me); c2.objects.link(rock)
    n = 60000; far = R.random(n) ** 1.9 * 1900 + 5; th = R.uniform(-.9, 2.1, n); P = np.stack([cam2[0] + far * np.cos(th), cam2[1] + far * np.sin(th), ZP - 3 + R.normal(0, 4.2, n)], 1)
    s_ = np.minimum(.055 * (1 - R.random(n)) ** -.58, 3.6); s_ *= np.clip(far / 90, .6, 2.6) ; P[:, 2] += (R.random(n) < .02) * R.uniform(0, 10, n)
    near = np.linalg.norm(P - cam2, axis=1) < s_ * 1.5 + 4; P[near, 2] -= 60
    nn = R.normal(size=(n, 3)); nn /= np.linalg.norm(nn, axis=1)[:, None]; t1 = np.cross(nn, R.normal(size=(n, 3))); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(nn, t1); h = (s_ / 2)[:, None]
    V = np.stack([P - t1 * h - t2 * h, P + t1 * h - t2 * h, P + t1 * h + t2 * h, P - t1 * h + t2 * h], 1).reshape(-1, 3); me = bpy.data.meshes.new(f'Ice_Scatter_{k}'); me.vertices.add(4 * n); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(4 * n); me.loops.foreach_set('vertex_index', np.arange(4 * n, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, 4 * n, 4, dtype=np.int32)); me.update(calc_edges=True)
    e = bpy.data.objects.new(f'Ice_Scatter_{k}', me); c2.objects.link(e); e.instance_type = 'FACES'; e.use_instance_faces_scale = True; e.show_instancer_for_render = False; e.show_instancer_for_viewport = False; rock.parent = e
def light(name, d, en, col, ang):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = en; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); c2.objects.link(o); o.matrix_world = Vector(unit(d)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    if name != 'RP_Sun': o.light_linking.receiver_collection = only
light('RP_Sun', sun, 5.4, (1., .955, .90), .25); light('RP_Saturnshine', C2 - np.array([60, 0, -900]), .45, (1., .76, .5), 60); light('RP_Ringshine', (-.35, -.55, -.75), .95, (1., .90, .78), 90)
cd = bpy.data.cameras.new('CAM_RingPlane'); cd.lens = 27; cd.clip_end = 80000; co = bpy.data.objects.new('CAM_RingPlane', cd); c2.objects.link(co); co.matrix_world = Matrix.Translation(cam2) @ (Vector((52, 0, 6)) - Vector(cam2)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); S2.camera = co
print('sun world', sun)
print('faces', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
out = os.path.join(HERE, '..', 'Saturn_ISV.blend'); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); print('SAVED')
