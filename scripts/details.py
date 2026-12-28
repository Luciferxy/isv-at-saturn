"""blender -b --factory-startup --python details.py -- OUT : models the small hardware (switches, buttons, vents, screws) and takes flat pictures of it: colour, normal, roughness, light, shade"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import meshkit as mk; from meshkit import MB, frame, axis_frame; from atlas import CELL, SIZE, MODELLED
OUT = sys.argv[-1]; PI = math.pi
#        colour, roughness, light
PAL = dict(face=((.40, .40, .385), .55, 0), dface=((.075, .08, .085), .55, 0), rim=((.20, .205, .21), .45, 0), black=((.018, .018, .02), .45, 0), metal=((.52, .53, .54), .28, 0), wht=((.62, .62, .60), .5, 0), txt=((.60, .60, .58), .6, 0), hole=((.006, .006, .007), .9, 0),
           red=((.42, .035, .02), .35, 0), yel=((.62, .36, .03), .4, 0), amber=((.55, .24, .04), .4, .55), lred=((.55, .06, .03), .4, .7), lgrn=((.08, .45, .20), .4, .45), lcy=((.12, .42, .52), .35, .55), lwht=((.70, .66, .56), .4, .5), lcd=((.02, .10, .13), .2, .14), blue=((.05, .11, .20), .45, 0), copper=((.50, .24, .10), .35, 0))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; mats = {m: None for m in mk.MATS}
for k in PAL: mk.MATS.append('t_' + k); mk.MI['t_' + k] = len(mk.MATS) - 1; mats['t_' + k] = bpy.data.materials.new('t_' + k)
m = MB(5); g = m.r; Z = (0, 0, 1)
class At:
    """draws in a cell: x, y from its centre in pixels / 1000"""
    def __init__(s, n): x, y, w, h = CELL[n]; s.o = np.array(((x + w / 2) / 1000, (SIZE - y - h / 2) / 1000, 0.)); s.w, s.h = w / 1000, h / 1000
    def b(s, x, y, w, h, d, mat, z=0., i=None, a=0.): m.box(w, h, d, 't_' + mat, frame(s.o + (x, y, z), Z, (math.cos(a), math.sin(a), 0)), inset=min(w, h, d) * .3 if i is None else i)
    def c(s, x, y, r, d, mat, z=0., r1=None, seg=28): q = r * .82 if r1 is None else r1; m.lathe([(0, r), (d * .7, r), (d, q), (d, 1e-4)], seg, 't_' + mat, axis_frame(s.o + (x, y, z), Z, (1, 0, 0)))
    def ring(s, x, y, r, w, d, mat, z=0.): m.lathe([(0, r), (d, r - w * .25), (d, r - w * .75), (0, r - w)], 40, 't_' + mat, axis_frame(s.o + (x, y, z), Z, (1, 0, 0)))
    def text(s, x, y, w, h=.004, n=1): # tiny engraved writing
        for k in range(n):
            q = x - w / 2
            while q < x + w / 2 - .004: l = min(g.uniform(.004, .016), x + w / 2 - q); s.b(q + l / 2, y - k * h * 2, l, h, .0004, 'txt', .001 + getattr(s, 'z', 0), 0); q += l + .004
    def screw(s, x, y, r=.008): s.c(x, y, r, .004, 'metal', getattr(s, 'z', 0)); s.b(x, y, r * 1.5, r * .3, .0008, 'hole', getattr(s, 'z', 0) + .0038, 0, g.uniform(0, 3))
    def plate(s, mat='dface', e=.006, d=.008): s.b(0, 0, s.w - .002, s.h - .002, .004, 'hole', -.004, 0); s.b(0, 0, s.w - e, s.h - e, d, mat, 0, .004); s.z = d
    def toggle(s, x, y, k=1.): z = s.z; s.c(x, y, .011 * k, .004, 'metal', z, seg=6); s.c(x, y, .007 * k, .008, 'metal', z); u = g.choice([-1, 1]); m.rod(s.o + (x, y, z + .006), s.o + (x, y + u * .010 * k, z + .026), .0034 * k, 't_metal', 12, .0052 * k)
    def push(s, x, y, w, h, col): z = s.z; s.b(x, y, w + .008, h + .008, .003, 'black', z); s.b(x, y, w, h, .010, col, z + .001, .003)
    def knob(s, x, y, r): z = s.z; s.ring(x, y, r * 1.35, r * .1, .001, 'txt', z); s.c(x, y, r, .016, 'black', z, r * .86, 24); a = g.uniform(.3, 2.8); s.b(x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, r * .9, r * .16, .001, 'wht', z + .016, 0, a)
def frame_(s, x, y, w, h, t=.004): [s.b(x + a * w / 2, y + b * h / 2, *((t, h) if a else (w + t, t)), .0016, 'txt', s.z - .001, 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
LIT = ['amber', 'amber', 'lwht', 'lred', 'lgrn', 'lcy', 'wht', 'wht', 'dface', 'black']
def pick(p=.6): return g.choice(LIT) if g.random() < p else g.choice(['wht', 'rim', 'black'])
# overhead switches: rows of toggles, lit keys, knobs
c = At('sw1'); c.plate(); [c.screw(a * .366, b * .238) for a in (-1, 1) for b in (-1, 1)]
for i, x in enumerate((-.24, .0, .24)):
    frame_(c, x, 0, .222, .45); c.text(x, .212, .10, .006)
    for r in range(6):
        y = .165 - r * .066
        if (r + i) % 3 == 0: [(c.push(x - .085 + k * .034, y, .024, .030, pick(.75)), c.text(x - .085 + k * .034, y - .026, .02, .003)) for k in range(6)]
        elif (r + i) % 3 == 1: [(c.toggle(x - .080 + k * .032, y), c.text(x - .080 + k * .032, y + .027, .018, .003)) for k in range(6)]
        else: [(c.knob(x - .070 + k * .047, y, .014), c.text(x - .070 + k * .047, y - .025, .024, .003)) for k in range(4)]
c = At('sw2'); c.plate('rim'); [c.screw(a * .366, b * .238) for a in (-1, 1) for b in (-1, 1)]
c.b(-.23, .10, .26, .24, .004, 'dface', c.z); c.b(.20, .10, .32, .24, .004, 'dface', c.z); c.b(0, -.14, .70, .18, .004, 'dface', c.z); c.z += .004
[(c.push(-.33 + k * .040, .175 - r * .050, .030, .034, pick(.8)), c.text(-.33 + k * .040, .150 - r * .05, .02, .003)) for k in range(6) for r in range(4)]
[(c.c(.08 + k * .06, .15 - r * .085, .020, .003, 'metal', c.z), c.knob(.08 + k * .06, .15 - r * .085, .017)) for k in range(5) for r in range(2)]; [c.text(.08 + k * .06, .118 - r * .085, .03, .003) for k in range(5) for r in range(2)]
[(c.toggle(-.32 + k * .038, -.10, 1.1), c.toggle(-.32 + k * .038, -.17, 1.1), c.text(-.32 + k * .038, -.135, .024, .003)) for k in range(10)]; c.b(.12, -.135, .055, .075, .016, 'red', c.z, .006); c.text(.12, -.185, .05, .004); c.b(.205, -.135, .055, .075, .016, 'yel', c.z, .006); [c.push(.27 + k * .04, -.11 - r * .055, .028, .036, pick(1.)) for k in range(2) for r in range(2)]
# wall unit: emergency button, two lamps, key switch
c = At('unit'); c.plate('rim', .02, .03); [c.screw(a * .215, b * .215, .010) for a in (-1, 1) for b in (-1, 1)]; c.b(0, 0, .37, .37, .004, 'dface', c.z); c.z += .004; c.ring(-.09, -.07, .068, .018, .008, 'yel', c.z); c.c(-.09, -.07, .046, .034, 'red', c.z, .040); c.b(-.09, .10, .13, .09, .003, 'black', c.z); c.b(-.09, .10, .115, .075, .004, 'lcd', c.z); [c.b(-.09 - .04 + g.uniform(0, .03), .125 - k * .014, g.uniform(.02, .06), .005, .0008, 'lcy', c.z + .004, 0) for k in range(4)]
for k, q in enumerate(('lgrn', 'amber', 'lred')): c.ring(.09, .11 - k * .065, .024, .006, .006, 'metal', c.z); c.c(.09, .11 - k * .065, .017, .010, q, c.z)
c.c(.09, -.105, .026, .010, 'metal', c.z); c.b(.09, -.105, .030, .006, .001, 'hole', c.z + .010, 0, .8); c.text(-.09, -.155, .10, .005); c.text(.09, -.150, .07, .005)
# desk: keypad, coloured keys, sliders
c = At('btn'); c.plate('rim'); c.b(-.25, .0, .22, .33, .004, 'dface', c.z); c.b(.0, 0, .24, .33, .004, 'dface', c.z); c.b(.255, 0, .22, .33, .004, 'dface', c.z); c.z += .004
[c.push(-.325 + k * .050, .115 - r * .060, .036, .042, ['wht', 'wht', 'wht', pick(1.)][k]) for k in range(4) for r in range(5)]; [(c.push(-.09 + k * .045, .125 - r * .050, .032, .032, pick(.95)), c.text(-.09 + k * .045, .101 - r * .05, .02, .003)) for k in range(5) for r in range(4)]
for k in range(4): c.b(-.07 + k * .045, -.105, .006, .075, .001, 'hole', c.z, 0); c.b(-.07 + k * .045, -.105 + g.uniform(-.025, .025), .026, .014, .014, 'metal', c.z)
[c.knob(.19 + k * .065, .11, .021) for k in range(3)]; c.c(.255, -.005, .062, .004, 'metal', c.z); c.c(.255, -.005, .052, .012, 'black', c.z, .030); m.ball(c.o + (.255, -.005, c.z + .002), .040, 't_rim', 32); [c.push(.19 + k * .065, -.115, .046, .034, q) for k, q in enumerate(('amber', 'lcy', 'lred'))]; [c.screw(a * .368, b * .175, .006) for a in (-1, 1) for b in (-1, 1)]
c = At('kbd'); c.plate('dface', .01, .012)
for r in range(5):
    x = -.295; row = [.034] * 15 if r else [.034] * 15
    if r == 4: row = [.05, .04, .04, .22, .04, .04, .05]
    for w in row:
        if x + w > .30: break
        c.b(x + w / 2, .092 - r * .044, w - .006, .036, .012, 'amber' if (r, round(x, 2)) == (0, -.29) else g.choice(['rim', 'rim', 'rim', 'black']), c.z, .004); c.b(x + w / 2 - .004, .098 - r * .044, .007, .009, .0004, 'txt', c.z + .012, 0); x += w + .0045
c = At('port'); c.plate('rim', .006, .008)
for k in range(7): x = -.27 + k * .09; q = k % 3; (c.ring(x, 0, .034, .010, .008, 'metal', c.z), c.c(x, 0, .024, .001, 'hole', c.z), [c.c(x + .010 * math.cos(a), .010 * math.sin(a), .003, .004, 'copper', c.z) for a in (0, 1.57, 3.14, 4.71)]) if q == 0 else (c.b(x, .01, .055, .040, .004, 'metal', c.z), c.b(x, .01, .042, .026, .0042, 'hole', c.z, 0)) if q == 1 else (c.c(x, .018, .010, .008, pick(1.), c.z), c.toggle(x, -.018)); c.text(x, -.048, .04, .004)
c = At('stick'); c.plate('rim', .01, .014); c.b(0, 0, .30, .30, .004, 'dface', c.z, .002); c.z += .004; [c.screw(a * .165, b * .165, .008) for a in (-1, 1) for b in (-1, 1)]; [c.ring(0, 0, .115 - k * .017, .016, .006 + k * .005, 'black', c.z) for k in range(6)]; [c.push(-.11 + k * .073, -.128, .040, .022, pick(1.)) for k in range(4)]
# vents, hatch, breakers, fan, handle
c = At('slats'); c.plate('face', .004, .006); c.b(0, 0, .20, .33, .0008, 'hole', c.z, 0); [c.b(0, .15 - k * .0231, .20, .013, .010, 'face', c.z - .002, .003) for k in range(14)]
c = At('grille'); c.plate('rim', .006, .012); [c.screw(a * .235, b * .170, .009) for a in (-1, 0, 1) for b in (-1, 1)]; c.b(0, 0, .43, .29, .0008, 'hole', c.z, 0); [c.b(0, .135 - k * .0169, .43, .0075, .012, 'rim', c.z - .002, .002) for k in range(17)]; [c.b(x, 0, .010, .29, .012, 'rim', c.z - .001, .003) for x in (-.11, .11)]
c = At('hatch'); c.plate('face', .004, .004); c.b(0, 0, .46, .33, .002, 'hole', c.z - .001, 0); c.b(0, 0, .444, .314, .012, 'face', c.z, .006); c.z += .012; [c.screw(a * .200, b * .135, .010) for a in (-1, 1) for b in (-1, 1)]; [(c.b(a * .10, -.145, .07, .022, .010, 'metal', c.z - .004, .003), c.b(a * .10, -.145, .03, .006, .001, 'hole', c.z + .006, 0)) for a in (-1, 1)]; c.b(0, .02, .16, .07, .0010, 'rim', c.z - .0002, 0); c.text(0, .035, .13, .007, 2)
c = At('breaker'); c.plate('dface', .006, .010)
for r in range(4):
    for k in range(9): x, y = -.15 + k * .0375, .135 - r * .088; c.b(x, y, .026, .062, .010, 'black', c.z, .002); u = 1 if g.random() < .85 else -1; c.b(x, y + u * .012, .016, .026, .010, 'wht' if u > 0 else 'lred', c.z + .008, .003)
    c.text(0, .092 - r * .088, .30, .004)
[c.screw(a * .178, b * .178, .007) for a in (-1, 1) for b in (-1, 1)]
c = At('fan'); c.plate('rim', .006, .010); [c.screw(a * .165, b * .165, .010) for a in (-1, 1) for b in (-1, 1)]; c.c(0, 0, .155, .0008, 'hole', c.z, .155, 48); [c.ring(0, 0, .160 - k * .026, .007, .010, 'metal', c.z) for k in range(6)]; [c.b(0, 0, .31, .006, .008, 'metal', c.z + .003, .001, k * PI / 4) for k in range(4)]; c.c(0, 0, .030, .014, 'rim', c.z)
c = At('latch'); c.plate('rim', .010, .010); [c.screw(a * .100, b * .160, .008) for a in (-1, 1) for b in (-1, 1)]; c.b(0, 0, .15, .26, .0008, 'hole', c.z, 0); c.b(0, .075, .13, .080, .016, 'dface', c.z - .004); c.b(0, -.02, .055, .20, .026, 'metal', c.z, .010); c.c(0, .078, .030, .034, 'metal', c.z)
c = At('screw'); c.z = 0; c.c(0, 0, .027, .008, 'metal', 0, .022, 32); c.b(0, 0, .036, .007, .001, 'hole', .0076, 0, .6); c.b(0, 0, .036, .007, .001, 'hole', .0076, 0, .6 + PI / 2)
c = At('bolt'); c.c(0, 0, .030, .003, 'rim', 0, .028, 32); c.c(0, 0, .022, .014, 'metal', .003, .018, 6)
o = m.build('details', S.collection, mats, 30)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = SIZE / 1000; cam.clip_end = 10; co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); co.location = (SIZE / 2000, SIZE / 2000, 2); S.camera = co
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; S.cycles.device = 'GPU'; S.render.resolution_x = S.render.resolution_y = SIZE; S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'; S.cycles.samples = 48; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
def shade(k, ch):
    q = mats['t_' + k]; q.use_nodes = True; t = q.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], u.inputs[0]); (r, gg, b), ro, li = PAL[k]
    if ch == 'colour': e.inputs[0].default_value = (r, gg, b, 1)
    elif ch == 'rough': e.inputs[0].default_value = (ro, ro, ro, 1)
    elif ch == 'light': e.inputs[0].default_value = (r * li, gg * li, b * li, 1)
    elif ch == 'ao': a = t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 16; a.inputs['Distance'].default_value = .05; t.links.new(a.outputs['AO'], e.inputs[0])
    else: a = t.nodes.new('ShaderNodeNewGeometry'); v = t.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = v.inputs[2].default_value = (.5, .5, .5); t.links.new(a.outputs['Normal'], v.inputs[0]); t.links.new(v.outputs[0], e.inputs[0])
for ch in ('colour', 'rough', 'light', 'ao', 'normal'):
    for k in PAL: shade(k, ch)
    S.render.filepath = f'{OUT}/dt_{ch}.png'; bpy.ops.render.render(write_still=True)
print('DETAILS', len(o.data.polygons))
