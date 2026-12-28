"""blender -b --factory-startup --python lander.py [-- look OUT]  -> Web/raw/lander.bin + lander.json (packed by Web/pack.mjs lander)
The lander seen from close by. 1 unit = 10 m, Z up, 0 is the floor of the lower stage: the same place and size as the ones in the ship's clamps.
Parts: body, bell (swivels), hi (the fixed half of a leg), lo (piston and foot, slides along the strut), jaw (one half of the clamp that lets go)."""
import bpy, sys, os, math, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); RAW = os.path.join(HERE, '..', 'Web', 'raw'); import meshkit as mk; from meshkit import MB, MATS, frame, axis_frame, unit
PI = math.pi; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; mk.WEB = True
MATS += ['suit', 'trim']; mk.MI.update({m: i for i, m in enumerate(MATS)}); mk.TILE.update(hull=4.2, hullb=3.4, tps=3., quilt=1.5, radiator=1.4, suit=1., trim=6.); mats = {m: bpy.data.materials.new(m) for m in MATS}
Z = lambda o=(0, 0, 0): axis_frame(o, (0, 0, 1), (1, 0, 0)); pol = lambda r, a, z: np.array((r * math.cos(a), r * math.sin(a), z)); T4 = lambda x=0., y=0., z=0.: np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]])
HI, LO = np.array((.70, 0, .40)), np.array((1.115, 0, -.44)); DIR = unit(LO - HI)      # the strut of a leg, along +X
def side(k, r, z, n=8): a = (k + .5) * 2 * PI / n; return frame(pol(r * math.cos(PI / n), a, z), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0))     # X along the wall, Y up
def body():
    m = MB(41); g = m.r; L = m.lathe; m.tag = 'body'; R = .70
    # lower stage: an eight-sided frame, foil and blankets between the posts
    L([(.02, .001), (.02, R - .02), (.60, R - .02), (.60, .001)], 8, 'dark', Z() @ np.diag([1., 1, 1, 1])); wd = 2 * R * math.sin(PI / 8)
    for k in range(8):
        a = k * PI / 4; p = pol(R, a, 0); m.beam(p + (0, 0, .0), p + (0, 0, .62), .045, .045, 'steel', (math.cos(a), math.sin(a), 0)); q = pol(R, a + PI / 4, 0)
        for z in (.015, .605): m.beam(p + (0, 0, z), q + (0, 0, z), .04, .05, 'steel', (0, 0, 1))
        M = side(k, R, .31); mt = 'gold' if k % 2 == 0 else ('quilt' if k in (1, 5) else 'gold'); rows, cols = (2, 2) if mt == 'gold' else (3, 2)
        for i in range(cols):
            for j in range(rows): m.box((wd - .05) / cols - .006, .54 / rows - .006, .030 + .010 * g.random(), mt, M @ T4((wd - .05) * ((i + .5) / cols - .5), .54 * ((j + .5) / rows - .5), -.012), inset=.016)
        for x in (-1, 0, 1): m.box(.008, .54, .006, 'steel', M @ T4(x * (wd / 2 - .028), 0, .030), inset=.001) if x or mt == 'gold' else None
        if k in (2, 6): # tanks that look out of the side
            m.ball(pol(.60, (k + .5) * PI / 4, .30), .20, 'silver', 36); L([(-.012, .202), (-.012, .212), (.012, .212), (.012, .202)], 36, 'steel', Z(pol(.60, (k + .5) * PI / 4, .30)))
        if k in (0, 4, 7): m.box(.20, .15, .07, 'hullb', M @ T4(.08, -.10, .02), inset=.012); m.box(.15, .10, .012, 'dark', M @ T4(.08, -.10, .09), inset=.003); [m.box(.13, .006, .010, 'steel', M @ T4(.08, -.135 + q * .018, .10), inset=.002) for q in range(5)]
        if k in (3,): [m.box(.40, .030, .014, 'radiator', M @ T4(0, -.18 + q * .040, .035), inset=.003) for q in range(9)]
        for q in range(3): x = g.uniform(-.20, .20); m.pipe([(M @ (x, -.27, .04, 1))[:3], (M @ (x, -.08, .046, 1))[:3], (M @ (x + .05, .04, .046, 1))[:3], (M @ (x + .05, .27, .04, 1))[:3]], .006, g.choice(['copper', 'steel', 'cable']), 8) if k not in (2, 6) else None
        [m.box(.014, .014, .006, 'dark', M @ T4(sx * (wd / 2 - .045), sy * .245, .028), inset=.003) for sx in (-1, 1) for sy in (-1, 1)]
    # floor plate, heat shield round the engine, plumbing
    L([(.0, .70), (-.02, .69), (-.03, .40), (-.045, .30), (-.045, .20)], 8, 'dark', Z()); L([(-.045, .34), (-.075, .30), (-.075, .22), (-.045, .20)], 40, 'steel', Z())
    for q in np.arange(.2, 6.28, PI / 6): m.pipe([pol(.62, q, -.012), pol(.45, q + .1, -.045), pol(.30, q + .15, -.06)], .008, 'copper' if int(q * 2) % 2 else 'steel', 8)
    for k in range(4): a = k * PI / 2; m.ball(pol(.47, a, .0), .115, 'gold' if k % 2 else 'silver', 28)
    # deck between the stages: rail, small tanks, boxes
    L([(.62, .001), (.62, .71), (.645, .70), (.645, .001)], 8, 'hullb', Z())
    for k in range(8):
        a = k * PI / 4; b = a + PI / 4; m.rod(pol(.67, a, .64), pol(.67, a, .755), .007, 'steel', 8); m.rod(pol(.67, a, .75), pol(.67, b, .75), .006, 'steel', 8) if k not in (7, 0) else None
    for a in (.75, 2.35, 3.95, 5.5): m.ball(pol(.56, a, .70), .070, 'silver', 24); L([(-.008, .071), (-.008, .078), (.008, .078), (.008, .071)], 24, 'steel', Z(pol(.56, a, .70)))
    for a, s in ((1.6, .13), (3.1, .16), (4.7, .12)): m.box(s, s * .7, .09, 'hullb', frame(pol(.57, a, .645), (0, 0, 1), (-math.sin(a), math.cos(a), 0)), inset=.012); m.box(s * .7, .02, .02, 'orange', frame(pol(.57, a, .735), (0, 0, 1), (-math.sin(a), math.cos(a), 0)), inset=.004)
    # cabin: drum, shoulder, collar, docking ring
    L([(.645, .40), (.69, .455), (.98, .475), (1.12, .41), (1.22, .30), (1.22, .235)], 48, ['steel', 'hull', 'hull', 'hullb', 'steel'], Z()); L([(1.22, .245), (1.33, .235), (1.33, .215)], 40, 'hullb', Z()); L([(1.33, .235), (1.35, .25), (1.38, .25), (1.40, .235), (1.40, .18), (1.375, .175), (1.375, .001)], 40, ['steel', 'steel', 'steel', 'steel', 'dark', 'dark'], Z())
    for z in (.72, .85, .965): L([(z - .006, .474), (z - .006, .484), (z + .006, .484), (z + .006, .474)], 48, 'steel', Z())
    for k in range(12): a = k * PI / 6 + .13; m.beam(pol(.473, a, .69), pol(.473, a, .98), .012, .014, 'hullb', (math.cos(a), math.sin(a), 0))
    for k in range(3): a = k * 2 * PI / 3 + .5; m.box(.05, .06, .05, 'steel', frame(pol(.21, a, 1.395), (0, 0, 1), (-math.sin(a), math.cos(a), 0)), inset=.012)
    # windows: two in front (+X) that look down, one on each side
    for a, t, w, h in ((.36, .30, .17, .15), (-.36, .30, .17, .15), (1.75, .0, .11, .11), (-1.75, .0, .11, .11)):
        n = (math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), -math.sin(t) * 0 + math.sin(t) * .25); M = frame(pol(.478, a, .88), n, (-math.sin(a), math.cos(a), 0))
        for sx, sy, bl, bw in ((0, 1, w + .05, .025), (0, -1, w + .05, .025), (1, 0, .025, h), (-1, 0, .025, h)): m.box(bl, bw, .035, 'dark', M @ T4(sx * (w / 2 + .0125), sy * (h / 2 + .0125), -.006), inset=.006)
        P = (np.array([(-w / 2, -h / 2, .008, 1), (w / 2, -h / 2, .008, 1), (w / 2, h / 2, .008, 1), (-w / 2, h / 2, .008, 1)]) @ M.T)[:, :3]; o = np.floor(g.random(2) * 40); m.add(P, [(0, 1, 2, 3)], (np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + o)[None] * mk.TILE.get('win', 6.), 'win'); [m.box(.012, .012, .008, 'steel', M @ T4(sx * (w / 2 + .013), sy * (h / 2 + .013), .028), inset=.003) for sx in (-1, 1) for sy in (-1, 1)]
        m.box(w + .07, .030, .05, 'hullb', M @ T4(0, h / 2 + .040, -.012), inset=.008)
    # hatch, porch and ladder in front
    M = frame(pol(.470, 0, .755), (1, 0, 0), (0, 1, 0)); m.box(.20, .17, .022, 'hullb', M @ T4(0, -.01, 0), inset=.008); m.torus(.028, .030, .005, 'steel', frame(pol(.470, 0, .755), (1, 0, 0), (0, 1, 0)) @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0)), 24, 8); m.box(.20, .10, .012, 'orange', M @ T4(0, .088, .004), inset=.002) if False else m.box(.16, .010, .004, 'orange', M @ T4(0, .060, .022), inset=.001)
    m.box(.24, .26, .012, 'steel', frame((.78, 0, .642), (0, 0, 1), (1, 0, 0)), inset=.003, bottom=True)
    for s in (-1, 1): m.pipe([(.66, s * .125, .65), (.66, s * .125, .78), (.70, s * .125, .80), (.90, s * .125, .77), (.905, s * .125, .65)], .007, 'orange', 8); m.rod((.90, s * .055, .64), (1.09, s * .055, -.24), .007, 'steel', 8)
    for k in range(11): t = (k + .5) / 11; m.rod((.90 + .19 * t, -.055, .64 - .88 * t), (.90 + .19 * t, .055, .64 - .88 * t), .006, 'steel', 8)
    # thrusters: four groups on arms, four nozzles each
    for k in range(4):
        a = k * PI / 2 + PI / 4; o = pol(.66, a, .93); m.beam(pol(.44, a, .90), pol(.63, a, .93), .030, .035, 'steel'); m.beam(pol(.44, a, .99), pol(.63, a, .95), .018, .018, 'steel'); m.box(.085, .085, .085, 'hullb', frame(o - (0, 0, .0425), (0, 0, 1), (math.cos(a), math.sin(a), 0)), inset=.014, bottom=True)
        for d in ((0, 0, 1), (0, 0, -1), (-math.sin(a), math.cos(a), 0), (math.sin(a), -math.cos(a), 0)): L([(.040, .014), (.055, .016), (.105, .036), (.105, .032), (.06, .010)], 18, ['steel', 'nozzle', 'nozzle', 'dark'], axis_frame(o, d, (math.cos(a), math.sin(a), 0)))
        m.box(.05, .05, .004, 'gold', frame(pol(.703, a, .93), (math.cos(a), math.sin(a), 0), (0, 0, 1)), inset=.001)
    # antennas, lamps, radar
    M = frame(pol(.40, 2.5, 1.18), (math.cos(2.5) * .6, math.sin(2.5) * .6, .8)); m.rod(pol(.34, 2.5, 1.08), pol(.43, 2.5, 1.21), .011, 'steel', 10); L([(.05, .001), (.052, .05), (.070, .11), (.095, .150), (.098, .150), (.074, .11), (.044, .001)], 32, 'hull', frame(pol(.40, 2.5, 1.19), (math.cos(2.5) * .7, math.sin(2.5) * .7, .7)) @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0))); m.rod(pol(.44, 2.5, 1.23), pol(.50, 2.5, 1.29), .006, 'steel', 8)
    for a, h in ((-2.2, .40), (3.6, .30)): m.rod(pol(.30, a, 1.2), pol(.36, a, 1.2 + h), .005, 'steel', 6, .002); m.ball(pol(.36, a, 1.2 + h), .008, 'orange', 10)
    for a in (.0, PI): m.box(.05, .04, .035, 'dark', frame(pol(.41, a + .0, 1.115), (math.cos(a), math.sin(a), .9)), inset=.006); m.box(.022, .022, .012, 'lamp_red' if a else 'lamp_green', frame(pol(.43, a, 1.145), (math.cos(a), math.sin(a), .9)), inset=.005)
    for a in (.42, -.42, PI + .42, PI - .42): d = np.array((math.cos(a) * .35, math.sin(a) * .35, -1.)); o = pol(.715, a, .55); m.box(.085, .065, .05, 'dark', frame(o, d), inset=.010, bottom=True); m.box(.062, .042, .008, 'lamp', frame(o + unit(d) * .049, d), inset=.002)
    m.box(.16, .12, .05, 'dark', frame((-.45, .22, -.03), (0, 0, -1)), inset=.01); L([(0, .034), (.05, .040), (.05, .030)], 20, 'steel', axis_frame((-.45, .22, -.07), (0, 0, -1)))
    for k in range(5): # pipes round the cabin
        a = 2.0 + k * .10; m.pipe([pol(.478, a, .66), pol(.492, a, .74), pol(.492, a + .02, .93), pol(.455, a + .06, 1.08)], .0055, ['copper', 'steel', 'cable'][k % 3], 8)
    m.greeble_cyl(.70, .95, .478, 26, .055, .022, a0=2.4, a1=5.0) if False else None
    for k in range(34): a = g.uniform(1.0, 5.3); z = g.uniform(.70, .96); m.greeble(frame(pol(.476, a, z), (math.cos(a), math.sin(a), 0), (0, 0, 1)), .045, .016)
    return m
def bell():
    m = MB(5); m.tag = 'bell'; L = m.lathe; P = [(0, .055), (-.03, .07), (-.06, .095), (-.11, .145), (-.18, .200), (-.27, .245), (-.33, .262)]
    L([(z, r) for z, r in P[::-1]], 56, ['dark', 'dark', 'dark', 'steel', 'steel', 'steel'], Z()); L([(z + .002, r - .010) for z, r in P], 56, 'nozzle_in', Z()); L([(-.33, .250), (-.338, .258), (-.33, .262)], 56, 'steel', Z()); [L([(z - .006, r), (z, r + .010), (z + .006, r)], 56, 'steel', Z()) for z, r in ((-.09, .128), (-.17, .194), (-.25, .237))]
    L([(-.02, .066), (0, .075), (.05, .06), (.05, .001)], 32, 'steel', Z()); [m.pipe([(.05 * math.cos(q), .05 * math.sin(q), .05), (.11 * math.cos(q), .11 * math.sin(q), .02), (.12 * math.cos(q + .2), .12 * math.sin(q + .2), -.05), (.135 * math.cos(q + .3), .135 * math.sin(q + .3), -.085)], .008, 'copper', 8) for q in np.arange(0, 6.2, PI / 3)]; return m
def leg():
    m = MB(9); L = m.lathe; n = np.linalg.norm(LO - HI); F = axis_frame(HI, DIR, (0, 1, 0)); m.tag = 'hi'
    L([(-.03, .001), (-.03, .040), (.02, .046), (n * .56, .046), (n * .56, .054), (n * .56 + .035, .054), (n * .56 + .035, .034)], 24, ['steel', 'steel', 'hull', 'steel', 'steel', 'steel'], F); L([(n * .20, .048), (n * .20, .054), (n * .24, .054), (n * .24, .048)], 24, 'orange', F); K = HI + DIR * n * .52
    for s in (-1, 1):
        a = np.array((.585, s * .285, .03)); m.rod(a, K, .021, 'steel', 14); m.rod(a, a + (K - a) * .45, .028, 'hullb', 14); m.ball(a, .034, 'steel', 14); b = np.array((.62, s * .20, .58)); m.rod(b, HI + DIR * n * .16, .016, 'steel', 12); m.ball(b, .026, 'steel', 12)
    m.ball(K, .058, 'steel', 20); m.pipe([HI + (.05, .03, .02), HI + DIR * .2 + (.04, .05, 0), K + (.02, .07, .02)], .007, 'cable', 8); m.tag = 'lo'
    L([(n * .30, .030), (n - .03, .030), (n - .03, .040), (n, .040), (n, .001)], 22, ['silver', 'steel', 'steel', 'steel'], F); o = LO; m.ball(o, .046, 'steel', 20); L([(-.06, .001), (-.06, .20), (-.052, .225), (-.030, .232), (-.022, .20), (-.012, .10), (.02, .05), (.02, .001)], 40, ['dark', 'steel', 'gold', 'gold', 'steel', 'steel', 'steel'], Z(o)); [m.box(.13, .012, .018, 'steel', frame(o + np.array((math.cos(q) * .12, math.sin(q) * .12, -.012)), (0, 0, 1), (math.cos(q), math.sin(q), 0)), inset=.003) for q in np.arange(0, 6.2, PI / 4)]; return m
def jaw():
    """an arm that holds the lander at its rail, hinge at 0, closed: the pad lies against the lander on +X"""
    m = MB(3); m.tag = 'jaw'; m.lathe([(-.09, .001), (-.09, .055), (.09, .055), (.09, .001)], 24, 'steel', axis_frame((0, 0, 0), (0, 1, 0))); m.beam((0, 0, 0), (0, 0, -.62), .10, .13, 'orange', (1, 0, 0)); m.beam((-.07, 0, -.05), (-.07, 0, -.50), .035, .05, 'steel', (1, 0, 0)); m.beam((0, 0, -.60), (.16, 0, -.66), .08, .16, 'steel', (0, 0, 1)); m.box(.20, .14, .05, 'dark', frame((.15, 0, -.66), (1, 0, 0), (0, 1, 0)), inset=.012, bottom=True); [m.box(.05, .012, .004, 'dark', frame((.052, 0, -.15 - k * .09), (1, 0, 0), (0, 1, .6)), inset=.001) for k in range(5)]; return m
nodes = []
def part(m, tag, dense):
    o = m.build(tag, C, mats, only=tag); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(5):
        e = [x for x in bm.edges if x.calc_length() > dense]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.data.set_sharp_from_angle(angle=math.radians(32)); o.data.update(); nodes.append(o); return o
B = part(body(), 'body', .13); E = part(bell(), 'bell', .2); lg = leg(); HIo = part(lg, 'hi', .16); LOo = part(lg, 'lo', .16); J = part(jaw(), 'jaw', .2); E.location = (0, 0, -.02)
inst = []
for k in range(1, 4):
    for o in (HIo, LOo): q = bpy.data.objects.new(o.name + str(k), o.data); q.rotation_euler = (0, 0, k * PI / 2); C.objects.link(q); inst.append(q)
J.location = (0, 0, 40)
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; S.cycles.device = 'GPU'; W = bpy.data.worlds.new('w'); S.world = W
if A and A[0] == 'look':
    COL = dict(hull=(.62, .62, .60), hullb=(.34, .35, .36), gold=(.75, .45, .12), silver=(.7, .71, .73), steel=(.35, .36, .37), dark=(.05, .05, .055), quilt=(.7, .69, .66), copper=(.6, .28, .13), orange=(.5, .2, .1), nozzle=(.25, .2, .18), nozzle_in=(.05, .05, .05), win=(1, .7, .4), lamp=(1, 1, 1), radiator=(.6, .6, .6), cable=(.03, .03, .03))
    for k, c in COL.items(): q = mats[k]; q.use_nodes = True; b = q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = 1. if k in ('gold', 'silver', 'steel', 'copper') else 0.; b.inputs['Roughness'].default_value = .35 if k in ('gold', 'silver') else .5
    W.use_nodes = True; W.node_tree.nodes['Background'].inputs[1].default_value = .5; l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 4; l.rotation_euler = (.9, .2, .6); C.objects.link(l); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(c); S.camera = c; c.data.lens = 45; S.render.resolution_x, S.render.resolution_y = 1100, 900; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'; from mathutils import Vector
    for i, (a, b) in enumerate((((4.6, -2.9, 1.3), (0, 0, .35)), ((-3.6, 3.6, -1.6), (0, 0, .2)))): c.location = a; c.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{A[1]}/lander{i}.png'; bpy.ops.render.render(write_still=True)
    print('LANDER', [(o.name, len(o.data.polygons)) for o in nodes]); sys.exit()
S.cycles.samples = 96; W.light_settings.distance = .9
for o in nodes: a = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = a
for o in C.objects: o.select_set(False)
for o in nodes: o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); o.select_set(False)
bufs, pos, out = [], 0, dict(parts=[], strut=dict(hi=[.70, .40, 0], dir=[float(DIR[0]), float(DIR[2]), 0], foot=[1.115, -.50, 0])); AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], np.float32)
def put(a):
    global pos; b = a.tobytes(); b += b'\0' * (-len(b) % 4); bufs.append(b); q = pos; pos += len(b); return q
for o in nodes:
    me = o.data; me.calc_loop_triangles(); nl, nv, nt = len(me.loops), len(me.vertices), len(me.loop_triangles); get = lambda c, k, n, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); co = get(me.vertices, 'co', nv * 3).reshape(-1, 3); vi = get(me.loops, 'vertex_index', nl, np.int32); nr = get(me.corner_normals, 'vector', nl * 3).reshape(-1, 3); uv = get(me.uv_layers[0].data, 'uv', nl * 2).reshape(-1, 2); ao = get(me.color_attributes['AO'].data, 'color', nl * 4).reshape(-1, 4)[:, 0]; tl = get(me.loop_triangles, 'loops', nt * 3, np.int32).reshape(-1, 3); tm = get(me.loop_triangles, 'material_index', nt, np.int32)
    P = co[vi] @ AX.T; nr = nr @ AX.T; scale = float(np.abs(P).max()) * 1.0001; V = np.zeros(nl, dtype=[('p', '<i2', 4), ('n', '<i2', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('l', 'u1', 4)]); V['p'][:, :3] = np.round(P / scale * 32767); V['n'][:, :3] = np.round(nr * 1023) * 32; V['u'] = np.round(uv * 16384) / 16384; V['c'][:, :3] = 255; V['c'][:, 3] = np.minimum(np.round(np.clip(ao, 0, 1) * 63) * 4, 255); G = []
    for k, q in enumerate(x.name for x in me.materials):
        t = tl[tm == k].ravel()
        if len(t): u, inv = np.unique(V[t].view('V32').reshape(-1), return_inverse=True); G.append(dict(mat=q, verts=len(u), tris=len(t) // 3, v=put(np.frombuffer(u.tobytes(), np.uint8)), i=put(inv.astype(np.uint32))))
    out['parts'].append(dict(name=o.name, scale=scale, lo=P.min(0).round(3).tolist(), hi=P.max(0).round(3).tolist(), groups=G)); print('PART', o.name, nt, 'ao %.2f' % ao.mean())
open(f'{RAW}/lander.bin', 'wb').write(b''.join(bufs)); json.dump(out, open(f'{RAW}/lander.json', 'w'))
