"""blender -b --factory-startup --python web_export.py  -> Web/raw/ship.bin + ship.json (packed afterwards by Web/pack.mjs)
Same ship as 3_build_scene.py, split into parts that can move, with ambient occlusion baked into the vertices."""
import bpy, sys, os, math, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, '..', 'Web', 'raw'); os.makedirs(OUT, exist_ok=True)
from mathutils import Matrix
import meshkit as mk; mk.WEB = True
import ship as sp
from meshkit import MB, MATS, frame, axis_frame, unit, cyl
PI = math.pi; pol = sp.pol
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
mats = {m: bpy.data.materials.new(m) for m in MATS + ['visor', 'suit', 'trim']}
for q in ('visor', 'suit', 'trim'):
    MATS.append(q); mk.MI[q] = len(MATS) - 1; mk.TILE[q] = 1. if q == 'suit' else 6.

PIV = dict(armL=(.0, .235, .175), armR=(.0, -.235, .175), legL=(0, .105, -.40), legR=(0, -.105, -.40), foreL=(.03, .335, -.075), foreR=(.03, -.335, -.075), shinL=(.075, .122, -.745), shinR=(.075, -.122, -.745))
def astronaut():
    """EVA suit with jetpack, 1 unit = 1 m here. X = forward, Z = up, origin at the chest. Arms and legs are separate so they can move."""
    m = MB(77); L = m.lathe; Z = lambda o: axis_frame(o, (0, 0, 1), (1, 0, 0)); T = np.linspace(0, 1, 26); m.tag = 'body'
    def ell(prof, c, ax=(0, 0, 1), sx=1., sy=1., seg=40, mat='suit'): M = axis_frame(c, ax, (1, 0, 0)); L(prof, seg, mat, M @ np.diag([1., sy, sx, 1.]))
    def limb(p, q, rad, mat='suit', seg=30): # radius profile along the limb, soft bulges between joints
        p, q = np.array(p, float), np.array(q, float); n = np.linalg.norm(q - p); R = np.interp(T, np.linspace(0, 1, len(rad)), rad); L([(0, .001)] + [(n * t, r) for t, r in zip(T, R)] + [(n, .001)], seg, mat, axis_frame(p, q - p))
    def band(c, ax, r, w, mat, h=.008, seg=30): L([(-w / 2, r - .01), (-w / 2, r + h), (-w / 2 + .006, r + h + .004), (w / 2 - .006, r + h + .004), (w / 2, r + h), (w / 2, r - .01)], seg, mat, axis_frame(c, ax))
    # torso shell, waist, hips
    ell([(-.45, .001), (-.45, .13), (-.40, .175), (-.33, .19), (-.25, .182), (-.18, .186), (-.08, .205), (.04, .222), (.14, .224), (.22, .200), (.275, .150), (.29, .125)], (0, 0, 0), sx=.84, sy=1.10)
    M = Z((0, 0, 0)) @ np.diag([1., 1.10, .84, 1.]); L([(-.235, .182), (-.235, .196), (-.205, .196), (-.205, .182)], 40, 'steel', M); L([(-.255, .180), (-.255, .191), (-.243, .191), (-.243, .180)], 40, 'orange', M)
    # neck ring, helmet: white shell, gold visor, brim, lamps, camera
    L([(.265, .148), (.265, .168), (.300, .172), (.312, .160), (.312, .145)], 44, 'steel', Z((.008, 0, 0)))
    hc = np.array((.012, 0, .435)); m.ball(hc, .163, 'trim', 48); A = np.linspace(0, 1.18, 18); V = axis_frame(hc + (.006, 0, .004), (1, 0, -.05), (0, 0, 1)) @ np.diag([1., 1.0, .90, 1.]); L([(.172 * math.cos(a), max(.172 * math.sin(a), .0008)) for a in A][::-1], 48, 'visor', V)
    L([(.060, .158), (.070, .170), (.086, .1735), (.092, .166), (.078, .157)], 48, 'trim', V, closed=True)
    for s in (-1, 1):
        m.box(.085, .042, .050, 'trim', frame(hc + (.03, s * .158, .075), (0, s, .25)), inset=.008); L([(0, .016), (.018, .018), (.018, .014)], 16, 'dark', axis_frame(hc + (.062, s * .180, .092), (1, 0, -.06))); L([(.013, .001), (.0131, .0135)][::-1], 16, 'lamp', axis_frame(hc + (.062, s * .180, .092), (1, 0, -.06)))
    m.box(.05, .035, .03, 'dark', frame(hc + (.03, .03, .158), (.1, 0, 1)), inset=.004); m.box(.10, .012, .004, 'orange', frame(hc + (-.03, 0, .1655), (-.18, 0, 1)))
    # chest pack: dials, valves, checklist mirror, hoses
    m.box(.135, .225, .085, 'trim', frame((.165, 0, .035), (1, 0, .06), (0, 0, 1)), inset=.012); m.box(.03, .09, .010, 'win_cool', frame((.254, -.045, .070), (1, 0, .06), (0, 0, 1)), inset=.002)
    for k in range(5): L([(0, .010), (.014, .010), (.016, .007), (.016, .001)], 14, 'dark' if k % 2 else 'steel', axis_frame((.250, .085 - k * .034, .010), (1, 0, 0)))
    for y, c in ((.075, 'lamp_red'), (.050, 'dark'), (.025, 'orange')): m.box(.012, .012, .008, c, frame((.254, y, .072), (1, 0, 0)), inset=.002)
    for s in (-1, 1): m.pipe([(.19, s * .10, -.01), (.235, s * .135, -.07), (.20, s * .20, -.13), (.09, s * .225, -.13), (-.06, s * .205, -.08), (-.15, s * .17, -.05)], .0135, 'cable' if s > 0 else 'orange', 12); band((.19, s * .10, -.01), (.045, s * .035, -.06), .0135, .018, 'steel', .005, 14)
    m.box(.02, .070, .045, 'solar', frame((.105, .175, .165), (.55, .75, .35)), inset=.001); m.box(.11, .008, .010, 'steel', frame((.12, .125, -.20), (1, .2, 0)))
    for s in (-1, 1): m.pipe([(.13, s * .115, .18), (.165, s * .125, .08), (.155, s * .12, -.05), (.11, s * .13, -.19)], .010, 'trim', 8)
    # life support pack, cloth covered, with jet unit wrapped round it
    P = frame((-.155, 0, .055), (-1, 0, 0), (0, 0, 1)); m.box(.66, .44, .175, 'suit', P, inset=.04); m.box(.60, .37, .02, 'trim', frame((-.330, 0, .055), (-1, 0, 0), (0, 0, 1)), inset=.008); m.box(.16, .28, .012, 'hullb', frame((-.350, 0, .22), (-1, 0, 0), (0, 0, 1)), inset=.003)
    for k in range(9): m.box(.008, .24, .010, 'dark', frame((-.350, 0, .04 - k * .020), (-1, 0, 0), (0, 0, 1)), inset=.002)
    m.box(.05, .10, .006, 'orange', frame((-.351, -.10, -.20), (-1, 0, 0), (0, 0, 1)), inset=.001); m.box(.02, .02, .010, 'lamp_red', frame((-.350, .14, -.20), (-1, 0, 0), (0, 0, 1)), inset=.003)
    for s in (-1, 1):
        m.box(.70, .050, .10, 'trim', frame((-.215, s * .232, .050), (0, s, 0), (0, 0, 1)), inset=.012); L([(-.20, .001), (-.185, .030), (-.15, .042), (.15, .042), (.185, .030), (.20, .001)], 24, 'gold', Z((-.375, s * .165, .03)))
        for z in (-.09, .13): L([(z, .0425), (z, .047), (z + .02, .047), (z + .02, .0425)], 24, 'steel', Z((-.375, s * .165, .03)))
        for z in (.395, -.305):
            m.box(.075, .075, .075, 'trim', frame((-.225, s * .262, z - .037), (0, 0, 1)), inset=.012)
            for d in ((-1, 0, 0), (0, s, 0), (0, 0, 1 if z > 0 else -1), (1, 0, 0)): o = np.array((-.225, s * .262, z)) + np.array(d) * .036; L([(0, .008), (.022, .017), (.022, .014), (.004, .006)], 14, 'steel', axis_frame(o, d))
        m.box(.40, .040, .032, 'trim', frame((.055, s * .262, -.150), (0, 0, 1)), inset=.008); m.box(.10, .055, .020, 'dark', frame((.215, s * .262, -.118), (0, 0, 1)), inset=.004); L([(0, .010), (.03, .008), (.055, .016), (.075, .016), (.082, .001)], 14, 'dark', axis_frame((.225, s * .262, -.100), (.1, 0, 1)))
    # arms: shoulder bearing, bellows elbow, glove with fingers round the hand controller
    for s, t in ((1, 'armL'), (-1, 'armR')):
        m.tag = t; sh, el, wr = np.array((0, s * .235, .165)), np.array((.03, s * .335, -.075)), np.array((.175, s * .285, -.105)); m.ball(sh, .098, 'suit', 28); limb(sh, el, (.090, .094, .088, .078, .074)); band(sh + (el - sh) * .22, el - sh, .091, .026, 'steel', .004); band(sh + (el - sh) * .42, el - sh, .089, .018, 'orange', .002); m.ball(el, .077, 'suit', 28); m.tag = 'fore' + t[-1]; m.ball(el, .0755, 'suit', 28); limb(el, wr, (.075, .073, .068, .060, .054)); d = unit(wr - el); band(wr, d, .051, .030, 'steel', .009); band(wr + d * .034, d, .050, .030, 'trim', .004)
        m.box(.075, .055, .010, 'trim', frame(el + (wr - el) * .55 + np.array((0, s * .02, .064)), (0, s * .3, 1), d), inset=.003); m.box(.05, .035, .004, 'win_cool', frame(el + (wr - el) * .55 + np.array((0, s * .023, .0745)), (0, s * .3, 1), d), inset=.001)
        pm = wr + d * .095; L([(-.055, .001), (-.055, .040), (-.02, .047), (.02, .045), (.045, .030), (.05, .001)], 22, 'trim', axis_frame(pm, d) @ np.diag([1., .72, 1., 1.])); up = np.array((0, 0, 1.)); sd = unit(np.cross(up, d))
        for k in range(4): b = pm + d * .035 + up * (.028 - k * .019) + sd * (-s) * .004; m.pipe([b, b + d * .030 - sd * s * .004 * 0, b + d * .046 - sd * (-s) * .016, b + d * .040 - sd * (-s) * .036, b + d * .020 - sd * (-s) * .042], .0105, 'trim', 10); m.ball(b + d * .020 - sd * (-s) * .042, .0105, 'dark', 10)
        b = pm + up * .040 + d * .005; m.pipe([b, b + d * .020 + up * .012, b + d * .040 + up * .010 - sd * (-s) * .012, b + d * .050 + up * .002 - sd * (-s) * .026], .012, 'trim', 10)
    # legs: hip, bellows knee, boot with a real sole
    for s, t in ((1, 'legL'), (-1, 'legR')):
        m.tag = t; hp, kn, an = np.array((0, s * .100, -.40)), np.array((.075, s * .122, -.745)), np.array((-.015, s * .128, -1.06)); m.ball(hp, .112, 'suit', 28); limb(hp, kn, (.110, .112, .104, .094, .088)); band(hp + (kn - hp) * .55, kn - hp, .101, .020, 'orange', .002); m.ball(kn, .089, 'suit', 28); m.tag = 'shin' + t[-1]; m.ball(kn, .0875, 'suit', 28); limb(kn, an, (.086, .088, .082, .072, .066)); band(an, an - kn, .066, .036, 'steel', .005); m.box(.13, .115, .012, 'trim', frame(kn + (.078, 0, .0), (1, 0, .12), (0, 0, 1)), inset=.01)
        f = frame(an + (.055, 0, -.115), (.10, 0, 1)); fx = f[:3, 0]; L([(-.105, .001), (-.100, .034), (-.07, .052), (0, .058), (.07, .056), (.115, .046), (.140, .024), (.146, .001)], 28, 'trim', axis_frame(an + (.045, 0, -.085), fx, (0, 0, 1)) @ np.diag([1., 1.05, .92, 1.])); limb(an, an + (.0, 0, -.075), (.064, .060, .056), 'trim'); m.box(.262, .112, .026, 'dark', frame(an + (.062, 0, -.150), f[:3, 2]), inset=.008)
        for k in range(7): m.box(.014, .112, .010, 'cable', frame(an + (.062, 0, -.158) + fx * (k - 3) * .036, -f[:3, 2]), inset=.002)
        band(an + (.02, 0, -.075), (.25, 0, -1), .062, .022, 'cable', .003)
    return m

nodes = []
FLOOD = []   # floodlights: a real fixture on the hull plus a lamp used only for baking
def flood(m, p, d, own='ship', power=230., cone=74, tag=None):
    p, d = np.array(p, float), unit(d); old = m.tag; m.tag = tag; m.box(.26, .20, .13, 'dark', frame(p, d)); m.box(.19, .13, .03, 'lamp', frame(p + d * .125, d), inset=.004); m.tag = old
    l = bpy.data.lights.new('flood', 'SPOT'); l.energy = power * 2.2; l.spot_size = math.radians(cone); l.spot_blend = .8; l.color = (1., .90, .76); l.shadow_soft_size = .08; o = bpy.data.objects.new('flood', l); C.objects.link(o); M = frame(p + d * .20, -d); M = Matrix(M.tolist()); o.location = M.to_translation(); o.rotation_euler = M.to_euler(); FLOOD.append((o, own)); return o
def dense(me, longest=.85):
    """split long edges so that baked light has points to land on"""
    import bmesh; bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(6):
        e = [x for x in bm.edges if x.calc_length() > longest]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(32)); me.update()
def part(m, tag, name, pivot=(0, 0, 0), place=None, **k):
    o = m.build(name, C, mats, only=tag)
    if not name.startswith('man_'): dense(o.data, 1.5 if name in ('wing', 'vanes', 'booms') else .95 if name in ('truss', 'engine') else .75)
    nodes.append(dict(o=o, name=name, pivot=[float(x) for x in pivot], **k)); 
    if place is not None: o.location = place
    return o
m = sp.nose(); part(m, False, 'shield'); part(m, 'booms', 'booms')
m = sp.command()
for a in (.25, .75, 1.25, 1.75): flood(m, pol(20.9, a * PI, 4.05), pol(-1.0, a * PI, .62), tag='command'); flood(m, pol(28.3, a * PI, 3.75), pol(-1.1, a * PI, .30), tag='command', power=150)
for k in range(6): flood(m, pol(40.35, k * PI / 3, 2.72), pol(1. if k % 2 else -1., k * PI / 3, .5), tag='tunnel', power=110)
for k in range(8): a = (k + .5) * PI / 4; flood(m, pol(50.6, a, 3.45), pol(.9 if k % 2 else -.7, a, .55), tag='node', power=170)
m.T = ['command' if t is None else t for t in m.T]
for t in ('command', 'pods', 'tunnel', 'node'): part(m, t, t)
for t, (top, face) in sp.DISH.items(): part(m, t, t, top, face=face)
def lit_ring(seed, own):
    m = sp.ring(seed)
    for k in range(4):
        for s in (-1, 1): a = k * PI / 2; flood(m, pol(s * 1.55, a, 3.62), pol(s * .16, a, 1), own, 1500., 80); flood(m, pol(s * 1.05, a + PI / 4 + .16, 10.0), pol(-s * .12, a + PI / 4 + .10, -1), own, 150., 60)
    return m
part(lit_ring(3, 'ringA'), None, 'ringA', place=(35.4, 0, 0), at=[35.4, 0, 0]); part(lit_ring(4, 'ringB'), None, 'ringB', place=(45.4, 0, 0), at=[45.4, 0, 0])
m = sp.spine()
for x in (54.9, 63.7, 71.8, 80.1):
    for k in range(4): a = (k + .5) * PI / 2; flood(m, pol(x, a, 2.72), pol(.75 if x < 80 else -.9, a + (.5 if k % 2 else -.5), 1.), power=260., cone=96)
for s in (-1, 1): flood(m, (81.6, s * 1.9, 1.9), (.75, s * .15, 1), power=420., cone=80); flood(m, (97.3, s * 1.9, 1.95), (-.6, s * 1., .35), power=420., cone=80); flood(m, (97.6, s * 1.9, -1.9), (-.75, s * .1, -1), power=420., cone=80)
part(m, False, 'truss')  # only what has no tag: with None the parts that come off were in it too, and stayed behind
for t in dict.fromkeys(m.T):
    if t is None: continue
    i = next(q for q, x in enumerate(m.T) if x == t)
    if t.startswith('lander'): part(m, t, t, sp.LAND[t][0], out=sp.LAND[t][1])
    else: part(m, t, t)
part(sp.vanes(), None, 'vanes'); w = part(sp.wing(), None, 'wing', place=(88., 1.9, 0)); cm = sp.conduit()
for k in range(6): a = k * PI / 3 + PI / 3; flood(cm, pol(103.9, a, 3.45), pol(1., a, .42), power=300., cone=78)
part(cm, None, 'conduit'); e = part(sp.engine(), None, 'engine', place=(105.6, *pol(0, PI / 6, 4.75)[1:]))
extra = []
def inst(o, loc, rot):
    q = bpy.data.objects.new(o.name + '_i', o.data); C.objects.link(q); q.location = loc; q.rotation_euler = rot; extra.append(q)
w.rotation_euler = (0, math.radians(-24), 0); inst(w, (88., -1.9, 0), (0, math.radians(24), PI)); inst(e, (105.6, 0, 0), (0, 0, 0))
for k in range(1, 6): a = k * PI / 3 + PI / 6; inst(e, pol(105.6, a, 4.75), (a, 0, 0))
e.rotation_euler = (PI / 6, 0, 0)
part(sp.shuttle(), None, 'shuttle', place=(0, 0, 400)); am = astronaut(); [part(am, t, 'man_' + t, PIV.get(t, (0, 0, 0)), place=(0, 0, 500)) for t in ('body', 'armL', 'armR', 'legL', 'legR', 'foreL', 'foreR', 'shinL', 'shinR')]

# ---------------- ambient occlusion into a corner colour layer
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
S.cycles.device = 'GPU'; S.cycles.samples = 48; W = bpy.data.worlds.new('w'); S.world = W; W.light_settings.distance = 2.6
for n in nodes:
    a = n['o'].data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); n['o'].data.color_attributes.active_color = a
bpy.context.view_layer.update()
for o in C.objects: o.select_set(False)
for n in nodes:
    small = n['name'].startswith('man_'); W.light_settings.distance = .22 if small else 2.6
    n['o'].select_set(True); bpy.context.view_layer.objects.active = n['o']; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); n['o'].select_set(False)
# ---------------- light that belongs to the ship: windows and floodlights (rgb), engine glow (alpha)
W.use_nodes = True; W.node_tree.nodes['Background'].inputs[1].default_value = 0.
def glow(name, col, s):
    b = mats[name].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = s
for q in mats.values(): q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .5, .5, 1); q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.
S.cycles.samples = 384; S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 2; S.cycles.sample_clamp_indirect = 4.
jets = []; jm = bpy.data.materials.new('jet'); jm.use_nodes = True; jb = jm.node_tree.nodes['Principled BSDF']; jb.inputs['Base Color'].default_value = (0, 0, 0, 1); jb.inputs['Emission Color'].default_value = (1, 1, 1, 1); jb.inputs['Emission Strength'].default_value = 5.; mats['jet'] = jm
for k in range(7):
    b = MB(1); MATS.append('jet') if 'jet' not in MATS else None; mk.MI['jet'] = MATS.index('jet'); b.lathe([(14.7, .02), (14.8, .7), (19, .8), (23, .4), (25, .02)], 12, 'jet'); o = b.build(f'jet{k}', C, mats); a = (k - 1) * PI / 3 + PI / 6; o.location = (105.6, 0, 0) if k == 0 else pol(105.6, a, 4.75); jets.append(o)
def bake(layer, who):
    for n in nodes:
        if n['name'].startswith('man_') or n['name'] == 'shuttle': continue
        a = n['o'].data.color_attributes.new(layer, 'FLOAT_COLOR', 'CORNER'); n['o'].data.color_attributes.active_color = a; own = n['name'] if n['name'].startswith('ring') else 'ship'
        for o, w in FLOOD: o.hide_render = who == 'jet' or w != own
        n['o'].select_set(True); bpy.context.view_layer.objects.active = n['o']; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); n['o'].select_set(False)
glow('win', (1., .66, .34), 5.); glow('win_cool', (.62, .82, 1.), 4.); glow('lamp_red', (1., .05, .02), 0.)
for j in jets: j.hide_render = True
bake('LIT', 'lamps')
for j in jets: j.hide_render = False
glow('win', (0, 0, 0), 0.); glow('win_cool', (0, 0, 0), 0.); S.cycles.samples = 160; bake('JET', 'jet')

RAMP = [(0, (.30, .22, .15)), (.12, (.46, .30, .13)), (.24, (.36, .13, .16)), (.34, (.13, .12, .36)), (.46, (.12, .20, .32)), (.62, (.17, .165, .17)), (1., (.075, .073, .075))]
bufs = []; pos = 0; J = dict(parts=[])
AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], np.float32)   # Blender z-up -> three.js y-up
def put(a):
    global pos; b = a.tobytes(); b += b'\0' * (-len(b) % 4); bufs.append(b); q = pos; pos += len(b); return q
for n in nodes:
    me = n['o'].data; me.calc_loop_triangles(); nl, nv, nt = len(me.loops), len(me.vertices), len(me.loop_triangles)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    ao = np.empty(nl * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', ao); ao = ao.reshape(-1, 4)[:, 0]
    lit = np.zeros((nl, 4), np.float32)
    for q, k in (('LIT', slice(0, 3)), ('JET', slice(3, 4))):
        if q in me.color_attributes: c = np.empty(nl * 4, np.float32); me.color_attributes[q].data.foreach_get('color', c); lit[:, k] = c.reshape(-1, 4)[:, :3][:, :(k.stop - k.start)]
    print(n['name'], 'lit', np.percentile(lit[:, 0], [50, 90, 99]).round(3), 'jet', np.percentile(lit[:, 3], [50, 99]).round(3))
    tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    P = (co[vi] - np.array(n['pivot'], np.float32)); scale = float(np.abs(P).max()) * 1.0001; tint = np.ones((nl, 3), np.float32); lm = np.empty(nl, np.int32)
    for k in range(3): lm[tl[:, k]] = tm
    names = [x.name for x in me.materials]
    for k, q in enumerate(names):
        if q in ('nozzle', 'nozzle_in') and n['name'] == 'engine':
            s = lm == k; t = np.clip((P[s, 0] - 8.6) / 5.9, 0, 1); uv[s, 0] = t; uv[s, 1] = np.arctan2(P[s, 2], P[s, 1]) / 6.2832
            if q == 'nozzle': tint[s] = np.stack([np.interp(t, [r[0] for r in RAMP], [r[1][c] for r in RAMP]) for c in range(3)], 1)
    P = P @ AX.T; nr = nr @ AX.T; V = np.zeros(nl, dtype=[('p', '<i2', 4), ('n', '<i2', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('l', 'u1', 4)])
    V['p'][:, :3] = np.round(P / scale * 32767); V['n'][:, :3] = np.round(nr * 1023) * 32; V['u'] = np.round(uv * 16384) / 16384; V['c'][:, :3] = np.round(np.clip(tint, 0, 1) * 255); V['c'][:, 3] = np.round(np.clip(ao, 0, 1) * 255 / 4) * 4 // 1 % 256 if False else np.minimum(np.round(np.clip(ao, 0, 1) * 63) * 4, 255)
    V['l'] = np.round(np.sqrt(np.clip(lit / 2., 0, 1)) * 127) * 2     # stored as a square root, 2.0 = brightest
    g = []
    for k, q in enumerate(names):
        t = tl[tm == k].ravel()
        if not len(t): continue
        u, inv = np.unique(V[t].view('V32').reshape(-1), return_inverse=True); g.append(dict(mat=q, verts=len(u), tris=len(t) // 3, v=put(np.frombuffer(u.tobytes(), np.uint8)), i=put(inv.astype(np.uint32))))
    c3 = lambda v: [round(float(x), 5) for x in AX @ np.array(v, np.float32)]
    lo, hi = P.min(0), P.max(0); d = dict(name=n['name'], scale=scale, pivot=c3(n['pivot']), lo=lo.round(3).tolist(), hi=hi.round(3).tolist(), groups=g)
    for k in ('face', 'at', 'out'):
        if k in n: d[k] = c3(n[k])
    J['parts'].append(d); J['floods'] = len(FLOOD); print(n['name'], nt, 'tris', sum(x['verts'] for x in g), 'verts', 'ao %.2f' % ao.mean(), flush=True)
open(f'{OUT}/ship.bin', 'wb').write(b''.join(bufs)); json.dump(J, open(f'{OUT}/ship.json', 'w')); print('RAW MB', pos / 1e6, 'tris', sum(x['tris'] for q in J['parts'] for x in q['groups']))
