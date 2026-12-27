"""PBR materials (Cycles) following the material reference sheet."""
import bpy, os, math
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')


def img(name, data=True):
    p = os.path.abspath(f'{TEX}/{name}.png'); i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i


class G:
    """terse node-graph helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.x = 0
        s.out = s.n('ShaderNodeOutputMaterial')
    def n(s, t, inp=None, **kw):
        n = s.t.nodes.new(t); s.x -= 180; n.location = (s.x, (s.x * 7 % 600))
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (inp or {}).items(): s.set(n, k, v)
        return n
    def set(s, n, k, v):
        i = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], i)
        else: i.default_value = (*v, 1.) if hasattr(v, '__len__') and len(v) == 3 and i.type == 'RGBA' else v
    def math(s, op, a, b=0., c=0., clamp=False): return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def vmath(s, op, a, b=(0, 0, 0), scale=None):
        n = s.n('ShaderNodeVectorMath', {0: a, 1: b}, operation=op)
        if scale is not None: s.set(n, 'Scale', scale)
        return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH') else 'Vector']
    def ramp(s, f, stops, interp='LINEAR'):
        n = s.n('ShaderNodeValToRGB', {0: f}); e = n.color_ramp.elements; n.color_ramp.interpolation = interp
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if hasattr(c, '__len__') else (c, c, c, 1)
        return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.set(n, 0, f); s.set(n, 6, a); s.set(n, 7, b); return n.outputs[2]
    def noise(s, vec, scale, detail=5., rough=.55, dist=0.): return s.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist})
    def bsdf(s, **kw): return s.n('ShaderNodeBsdfPrincipled', {k.replace('_', ' '): v for k, v in kw.items()})
    def end(s, sh): s.t.links.new(sh.outputs[0] if isinstance(sh, bpy.types.Node) else sh, s.out.inputs['Surface']); return s.m


def textured(name, src, bump=.05, tint=None, var=.18, rough_add=0., coat=0., stain=.2, gain=1.):
    g = G(name); uv = g.n('ShaderNodeTexCoord'); u = uv.outputs['UV']; ob = uv.outputs['Object']
    a = g.n('ShaderNodeTexImage', {0: u}, image=img(src + '_albedo', False)); h = g.n('ShaderNodeTexImage', {0: u}, image=img(src + '_height')); rm = g.n('ShaderNodeTexImage', {0: u}, image=img(src + '_roughmetal'))
    sp = g.n('ShaderNodeSeparateColor', {0: rm}); big = g.noise(ob, .23, 6, .6).outputs[0]
    v = g.ramp(big, [(.3, 1 - var * 1.7), (.7, 1 + var * .15)]); c = g.mix(1., a.outputs[0], v, 'MULTIPLY')
    # soot / heat staining in large soft patches
    st = g.ramp(g.noise(ob, .6, 8, .65).outputs[0], [(.58, 0.), (.78, 1.)]); c = g.mix(g.math('MULTIPLY', st, stain), c, (.09, .07, .055))
    if gain != 1.: c = g.vmath('SCALE', c, scale=gain)
    if tint: c = g.mix(1., c, tint, 'MULTIPLY')
    b = g.n('ShaderNodeBump', {'Strength': 1., 'Distance': bump, 'Height': h.outputs[0]})
    r = g.math('ADD', sp.outputs[1], rough_add, clamp=True)
    return g.end(g.bsdf(Base_Color=c, Roughness=r, Metallic=sp.outputs[2], Normal=b, Coat_Weight=coat))


def foil(name, col, rough=.2):
    """crumpled MLI: random facet normals at three scales + fine wrinkle bump"""
    g = G(name); ob = g.n('ShaderNodeTexCoord').outputs['Object']; wp = g.noise(ob, 1.6, 4, .6).outputs[1]
    p = g.vmath('ADD', ob, g.vmath('SCALE', g.vmath('SUBTRACT', wp, (.5, .5, .5)), scale=.55)); n = g.n('ShaderNodeNewGeometry').outputs['Normal']
    for sc, k in ((1.9, .42), (4.6, .50), (11., .34)):
        v = g.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': sc}); n = g.vmath('ADD', n, g.vmath('SCALE', g.vmath('SUBTRACT', v.outputs['Color'], (.5, .5, .5)), scale=k))
    n = g.vmath('NORMALIZE', n); rg = g.noise(ob, 5., 6, .6, 1.5).outputs[0]; b = g.n('ShaderNodeBump', {'Strength': .7, 'Distance': .05, 'Height': rg, 'Normal': n})
    v = g.noise(ob, .9, 4).outputs[0]; c = g.mix(g.ramp(v, [(.35, 0.), (.7, 1.)]), col, tuple(x * .62 for x in col))
    return g.end(g.bsdf(Base_Color=c, Metallic=1., Roughness=g.math('MULTIPLY_ADD', v, .22, rough - .08), Normal=b))


def metal(name, col, rough, met=1., var=.35, bump=.012, scale=2.2, grime=(.07, .05, .035), g_amt=.45):
    g = G(name); ob = g.n('ShaderNodeTexCoord').outputs['Object']; a = g.noise(ob, scale, 8, .65).outputs[0]; f = g.noise(ob, scale * 9, 5, .6).outputs[0]
    c = g.mix(g.ramp(a, [(.3, 0.), (.7, 1.)]), tuple(x * (1 - var) for x in col), col); c = g.mix(g.math('MULTIPLY', g.ramp(g.noise(ob, scale * .6, 9, .7).outputs[0], [(.52, 0.), (.72, 1.)]), g_amt), c, grime)
    b = g.n('ShaderNodeBump', {'Strength': .6, 'Distance': bump, 'Height': f}); r = g.math('MULTIPLY_ADD', a, .3, rough - .15, clamp=True)
    return g.end(g.bsdf(Base_Color=c, Metallic=met, Roughness=r, Normal=b))


def nozzle(name, inside=False):
    """heat-tempered bell: straw > purple > blue near the throat, dark steel at the lip. Object X runs 0 (throat) .. 6 (lip)"""
    g = G(name); ob = g.n('ShaderNodeTexCoord').outputs['Object']; x = g.n('ShaderNodeSeparateXYZ', {0: ob}).outputs[0]
    nz = g.noise(g.vmath('MULTIPLY', ob, (.6, 1.6, 1.6)), 1.4, 7, .65).outputs[0]; t = g.math('DIVIDE', g.math('SUBTRACT', x, 8.6), 5.9); t = g.math('ADD', t, g.math('MULTIPLY_ADD', nz, .22, -.11), clamp=True)
    c = g.ramp(t, [(0, (.30, .22, .15)), (.12, (.46, .30, .13)), (.24, (.36, .13, .16)), (.34, (.13, .12, .36)), (.46, (.12, .20, .32)), (.62, (.17, .165, .17)), (1., (.075, .073, .075))])
    if inside: c = g.ramp(t, [(0, (.25, .2, .18)), (.4, (.08, .075, .08)), (1., (.035, .034, .036))])
    w = g.n('ShaderNodeTexWave', {'Vector': ob, 'Scale': 2.6, 'Distortion': .15}, wave_type='BANDS', bands_direction='X').outputs[0]
    b = g.n('ShaderNodeBump', {'Strength': .45, 'Distance': .02, 'Height': g.math('ADD', w, g.math('MULTIPLY', nz, .5))})
    return g.end(g.bsdf(Base_Color=c, Metallic=1., Roughness=g.math('MULTIPLY_ADD', nz, .3, .22), Normal=b))


def window(name, c1, c2, strength):
    """lit interior: some rooms dim, furniture-like blocks, brighter ceiling strip"""
    g = G(name); tc = g.n('ShaderNodeTexCoord'); uv = g.vmath('SCALE', tc.outputs['UV'], scale=6.)
    room = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.vmath('FLOOR', g.vmath('SCALE', tc.outputs['Object'], scale=.55))}, noise_dimensions='3D').outputs[0]
    v = g.n('ShaderNodeTexVoronoi', {'Vector': uv, 'Scale': 6.}, distance='CHEBYCHEV'); blk = g.n('ShaderNodeSeparateColor', {0: v.outputs['Color']}).outputs[0]
    s = g.math('MULTIPLY', g.ramp(blk, [(0, .12), (.45, .5), (1, 1.)]), g.ramp(room, [(.0, .10), (.35, .45), (1, 1.)])); c = g.mix(blk, c1, c2)
    e = g.n('ShaderNodeEmission', {0: c, 1: g.math('MULTIPLY', s, strength)}); gl = g.n('ShaderNodeBsdfGlossy', {0: (.9, .95, 1.), 1: .04}); fr = g.n('ShaderNodeFresnel', {0: 1.5})
    return g.end(g.n('ShaderNodeMixShader', {0: fr, 1: e, 2: gl}))


def emit(name, col, s):
    g = G(name); return g.end(g.n('ShaderNodeEmission', {0: col, 1: s}))


def plain(name, col, rough, met=0.):
    g = G(name); return g.end(g.bsdf(Base_Color=col, Roughness=rough, Metallic=met))


def plume(name):
    """emissive gas volume: hot blue-white core, violet sheath, fades over 220 m. Object X starts at the throat (9.2)"""
    g = G(name); ob = g.n('ShaderNodeTexCoord').outputs['Object']; sx = g.n('ShaderNodeSeparateXYZ', {0: ob}); x = sx.outputs[0]
    r = g.math('SQRT', g.math('ADD', g.math('POWER', sx.outputs[1], 2.), g.math('POWER', sx.outputs[2], 2.))); t = g.math('DIVIDE', g.math('SUBTRACT', x, 9.2), 22., clamp=True); q = g.math('SUBTRACT', 1., t)
    w = g.math('MULTIPLY', g.math('MULTIPLY_ADD', g.math('POWER', g.math('MULTIPLY', t, 4., clamp=True), .6), .95, .62), g.math('MULTIPLY_ADD', t, -.35, 1.)); u = g.math('POWER', g.math('DIVIDE', r, w), 2.)
    sheath = g.math('MULTIPLY', g.math('EXPONENT', g.math('MULTIPLY', u, -3.2)), g.math('POWER', q, 3.)); core = g.math('MULTIPLY', g.math('EXPONENT', g.math('MULTIPLY', u, -16.)), g.math('POWER', q, 6.))
    nz = g.ramp(g.noise(g.vmath('MULTIPLY', ob, (.22, 1.3, 1.3)), 1.2, 4, .6).outputs[0], [(.3, .45), (.7, 1.)])
    e1 = g.n('ShaderNodeEmission', {0: g.ramp(t, [(0, (.30, .42, 1.)), (.35, (.20, .20, 1.)), (1, (.32, .10, .8))]), 1: g.math('MULTIPLY', g.math('MULTIPLY', sheath, nz), 1.9)}); e2 = g.n('ShaderNodeEmission', {0: (.62, .76, 1.), 1: g.math('MULTIPLY', core, 7.5)})
    g.t.links.new(g.n('ShaderNodeAddShader', {0: e1, 1: e2}).outputs[0], g.out.inputs['Volume']); return g.m


def ship_materials():
    m = {}
    m['hull'] = textured('ISV Hull Panels', 'hull', gain=1.22); m['hullb'] = textured('ISV Hull Mechanical', 'hullb', .05, gain=1.4)
    m['tps'] = textured('ISV Ceramic TPS Tiles', 'tps', .06, gain=1.1); m['quilt'] = textured('ISV Beta-Cloth Blanket', 'quilt', .16, var=.1)
    m['gold'] = foil('ISV MLI Gold Kapton', (.95, .58, .16)); m['silver'] = foil('ISV MLI Aluminized Mylar', (.86, .87, .89), .18)
    m['steel'] = metal('ISV Galvanized Truss', (.34, .345, .355), .5); m['dark'] = metal('ISV Dark Alloy', (.055, .056, .06), .5, .7)
    m['copper'] = metal('ISV Copper Coil', (.62, .27, .13), .36, 1., .5, .01, 3., g_amt=.4); m['orange'] = metal('ISV Copper Jacket', (.50, .20, .10), .42, .85, .4, .01, 1.8)
    m['radiator'] = textured('ISV Thermal Radiator', 'radiator', .07, var=.1, gain=2.4); m['wing'] = textured('ISV Heat-Rejection Blanket', 'wing', .07, var=.12, gain=1.45, stain=.08); m['solar'] = textured('ISV Photovoltaic Array', 'solar', .02, var=.05, coat=1.)
    m['nozzle'] = nozzle('ISV Nozzle Heat Tint'); m['nozzle_in'] = nozzle('ISV Nozzle Interior', True)
    m['win'] = window('ISV Window Warm', (1., .50, .16), (1., .76, .42), 4.2); m['win_cool'] = window('ISV Window Cool', (.5, .75, 1.), (.85, .95, 1.), 3.)
    m['hot'] = emit('ISV Radiator Edge Glow', (1., .16, .035), 7.); m['lamp'] = emit('ISV Lamp White', (1., .93, .82), 28.); m['lamp_red'] = emit('ISV Beacon Red', (1., .04, .02), 30.); m['lamp_green'] = emit('ISV Beacon Green', (.05, 1., .2), 18.)
    m['throat'] = emit('ISV Fusion Throat', (.42, .56, 1.), 26.); m['cable'] = plain('ISV Cable Bundle', (.022, .022, .024), .55); m['black'] = plain('ISV Black', (.012, .012, .013), .7); m['glass'] = plain('ISV Glass', (.01, .012, .015), .05)
    return m
