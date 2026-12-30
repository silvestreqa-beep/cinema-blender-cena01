# -*- coding: utf-8 -*-
"""Passo 4: fichas de personagem/objeto (4 angulos, luz neutra) no Blender.
Criatura (40 m de largura, pele cinza-clara: dobras grandes, rugas medias, poros pequenos, cicatriz/mancha),
balsa e agua. Gera PNGs em fichas/_brutos/ ; scripts/render_fichas.py monta as folhas.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d
BRUTOS = arg("--saida", os.path.join(ROOT, "fichas", "_brutos"))
W = int(arg("--w", "640")); H = int(arg("--h", "640")); SAMPLES = int(arg("--samples", "20"))
os.makedirs(BRUTOS, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES; scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05; scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3; scene.cycles.diffuse_bounces = 2; scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 2; scene.cycles.volume_bounces = 0
scene.render.resolution_x = W; scene.render.resolution_y = H; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'

def mat_novo(nome):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, b

def esfera(nome, raio, loc, escala=(1, 1, 1), seg=48, anel=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=anel, radius=raio, location=loc)
    o = bpy.context.object; o.name = nome
    o.data.transform(Matrix.Diagonal((escala[0], escala[1], escala[2], 1.0)))
    for p in o.data.polygons: p.use_smooth = True
    return o

def cilindro(nome, raio, prof, loc, rot=(0, 0, 0), vert=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vert, radius=raio, depth=prof, location=loc, rotation=rot)
    o = bpy.context.object; o.name = nome
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------------- mundo neutro + luz de estudio ----------------
world = bpy.data.worlds.new("Estudio"); scene.world = world; world.use_nodes = True
wn = world.node_tree
for n in list(wn.nodes): wn.nodes.remove(n)
wout = wn.nodes.new('ShaderNodeOutputWorld'); bg = wn.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.22, 0.23, 0.25, 1.0); bg.inputs['Strength'].default_value = 0.9
wn.links.new(bg.outputs['Background'], wout.inputs['Surface'])

def sol(nome, energia, pos, alvo, angle=30.0):
    d = bpy.data.lights.new(nome, 'SUN'); d.energy = energia; d.angle = math.radians(angle); d.color = (1, 1, 1)
    o = bpy.data.objects.new(nome, d); scene.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()

sol("Key", 3.6, (-22, -28, 32), (0, 0, 5))
sol("Fill", 1.4, (28, -18, 14), (0, 0, 5))
sol("Rim", 2.8, (6, 30, 24), (0, 0, 5))

# ---------------- material pele (3 escalas + imperfeicao) ----------------
m_pele, nt, b = mat_novo("Pele_ficha")
ruido_cor = nt.nodes.new('ShaderNodeTexNoise'); ruido_cor.inputs['Scale'].default_value = 0.28; ruido_cor.inputs['Detail'].default_value = 4.0
rampa = nt.nodes.new('ShaderNodeValToRGB'); rampa.color_ramp.elements[0].position = 0.40; rampa.color_ramp.elements[0].color = (0.50, 0.53, 0.52, 1.0)
rampa.color_ramp.elements[1].position = 0.60; rampa.color_ramp.elements[1].color = (0.68, 0.71, 0.70, 1.0)
# cicatriz: faixa mais escura onde o ruido passa de um limite
rampa2 = nt.nodes.new('ShaderNodeValToRGB')
rampa2.color_ramp.elements[0].position = 0.68; rampa2.color_ramp.elements[0].color = (0.30, 0.28, 0.27, 1.0)
rampa2.color_ramp.elements[1].position = 0.70; rampa2.color_ramp.elements[1].color = rampa.color_ramp.elements[0].color
nt.links.new(ruido_cor.outputs['Fac'], rampa.inputs['Fac'])
# mancha/cicatriz sobre a cor base
ruido_cic = nt.nodes.new('ShaderNodeTexNoise'); ruido_cic.inputs['Scale'].default_value = 0.12; ruido_cic.inputs['Detail'].default_value = 6.0; ruido_cic.inputs['Distortion'].default_value = 2.5
mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MIX'
nt.links.new(ruido_cic.outputs['Fac'], rampa2.inputs['Fac'])
nt.links.new(rampa2.outputs['Color'], mix.inputs['Color1'])
nt.links.new(rampa.outputs['Color'], mix.inputs['Color2'])
rampa3 = nt.nodes.new('ShaderNodeValToRGB'); rampa3.color_ramp.elements[0].position = 0.64; rampa3.color_ramp.elements[1].position = 0.70
nt.links.new(ruido_cic.outputs['Fac'], rampa3.inputs['Fac']); nt.links.new(rampa3.outputs['Color'], mix.inputs['Fac'])
nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.48; b.inputs['Subsurface Weight'].default_value = 0.08
b.inputs['Subsurface Radius'].default_value = (0.25, 0.12, 0.08); b.inputs['Coat Weight'].default_value = 0.3
n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.16; n1.inputs['Detail'].default_value = 3.0; n1.inputs['Distortion'].default_value = 1.4
n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.7; n2.inputs['Detail'].default_value = 5.0
n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 12.0; n3.inputs['Detail'].default_value = 2.0
b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = 0.6; b1.inputs['Distance'].default_value = 0.7
b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = 0.35; b2.inputs['Distance'].default_value = 0.12
b3 = nt.nodes.new('ShaderNodeBump'); b3.inputs['Strength'].default_value = 0.22; b3.inputs['Distance'].default_value = 0.02
nt.links.new(n1.outputs['Fac'], b1.inputs['Height']); nt.links.new(n2.outputs['Fac'], b2.inputs['Height']); nt.links.new(n3.outputs['Fac'], b3.inputs['Height'])
nt.links.new(b1.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], b3.inputs['Normal']); nt.links.new(b3.outputs['Normal'], b.inputs['Normal'])

# ---------------- criatura (40 m de largura) ----------------
grupo_cr = bpy.data.objects.new("FichaCriatura", None); scene.collection.objects.link(grupo_cr)
def parte(o, disp=1.0, tex_esc=3.0):
    o.parent = grupo_cr; o.data.materials.append(m_pele)
    if disp > 0:
        s = o.modifiers.new("Sub", 'SUBSURF'); s.levels = 2; s.render_levels = 2
        tx = bpy.data.textures.new(o.name + "_t", 'CLOUDS'); tx.noise_scale = tex_esc; tx.noise_depth = 2
        d = o.modifiers.new("Disp", 'DISPLACE'); d.texture = tx; d.strength = disp; d.mid_level = 0.5
corpo = esfera("F_Corpo", 1.0, (0, 0, 0), (20, 8, 12.5)); parte(corpo, 1.5, 3.4)
cabeca = esfera("F_Cabeca", 1.0, (0, -1.6, 6.8), (9.5, 6.2, 6.8)); parte(cabeca, 0.9, 2.2)
for i in range(-2, 3):
    c = esfera(f"F_Crista{i}", 1.0, (i * 6.2, 3.6, 7.6 - abs(i) * 0.5), (1.9, 1.3, 6.4 - abs(i) * 0.7), 24, 16)
    parte(c, 0.5, 1.6)
m_esclera, nt2, b2s = mat_novo("Esclera_f"); b2s.inputs['Base Color'].default_value = (0.62, 0.55, 0.38, 1); b2s.inputs['Roughness'].default_value = 0.16
m_iris, nt3, b3s = mat_novo("Iris_f"); b3s.inputs['Base Color'].default_value = (0.30, 0.16, 0.035, 1); b3s.inputs['Roughness'].default_value = 0.2
m_pup, nt4, b4s = mat_novo("Pup_f"); b4s.inputs['Base Color'].default_value = (0.004, 0.004, 0.004, 1); b4s.inputs['Roughness'].default_value = 0.1
m_orb, nt5, b5s = mat_novo("Orb_f"); b5s.inputs['Base Color'].default_value = (0.06, 0.085, 0.105, 1); b5s.inputs['Roughness'].default_value = 0.8
oe = esfera("F_Esclera", 1.6, (0, -6.05, 11.4)); oe.data.materials.append(m_esclera); oe.parent = grupo_cr
oi = esfera("F_Iris", 0.74, (0, -7.7, 11.4), (1, 0.22, 1), 32, 16); oi.data.materials.append(m_iris); oi.parent = grupo_cr
op = esfera("F_Pupila", 0.33, (0, -7.9, 11.4), (1, 0.16, 1), 24, 12); op.data.materials.append(m_pup); op.parent = grupo_cr
bpy.ops.mesh.primitive_torus_add(major_radius=1.72, minor_radius=0.3, major_segments=40, minor_segments=12, location=(0, -6.0, 11.4), rotation=(math.radians(90), 0, 0))
oor = bpy.context.object; oor.name = "F_Orbita"; oor.data.materials.append(m_orb); oor.parent = grupo_cr
for p in oor.data.polygons: p.use_smooth = True

# piso neutro
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -12.6)); piso = bpy.context.object; piso.name = "Piso"
m_piso, np_, bp_ = mat_novo("Piso"); bp_.inputs['Base Color'].default_value = (0.26, 0.27, 0.29, 1); bp_.inputs['Roughness'].default_value = 0.75
piso.data.materials.append(m_piso)

# ---------------- balsa ----------------
grupo_ba = bpy.data.objects.new("FichaBalsa", None); scene.collection.objects.link(grupo_ba)
m_mad, nt, bm = mat_novo("Madeira_f"); bm.inputs['Base Color'].default_value = (0.16, 0.09, 0.05, 1); bm.inputs['Roughness'].default_value = 0.85
m_rop, nt, br = mat_novo("Roupa_f"); br.inputs['Base Color'].default_value = (0.35, 0.11, 0.05, 1); br.inputs['Roughness'].default_value = 0.85
m_pel, nt, bph = mat_novo("Pele_h_f"); bph.inputs['Base Color'].default_value = (0.55, 0.36, 0.24, 1); bph.inputs['Roughness'].default_value = 0.6
for i in (-1, 0, 1):
    t_ = cilindro(f"F_Tronco{i}", 0.17, 2.5, (i * 0.36, 0, 0), (math.radians(90), 0, 0), 16); t_.parent = grupo_ba; t_.data.materials.append(m_mad)
t_ = cilindro("F_Naufrago", 0.15, 0.62, (0, 0.1, 0.62)); t_.parent = grupo_ba; t_.data.materials.append(m_rop)
t_ = esfera("F_CabecaH", 0.16, (0, 0.1, 1.1), (1, 1, 1), 20, 12); t_.parent = grupo_ba; t_.data.materials.append(m_pel)

# ---------------- agua (retalho de oceano) ----------------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); agua = bpy.context.object; agua.name = "F_Agua"
om = agua.modifiers.new("Ocean", 'OCEAN'); om.geometry_mode = 'GENERATE'; om.resolution = 8; om.viewport_resolution = 8
om.size = 1.0; om.spatial_size = 14; om.repeat_x = 2; om.repeat_y = 2; om.wave_scale = 0.5; om.choppiness = 0.8
om.wind_velocity = 7; om.damping = 0.5; om.depth = 30; om.time = 3.2; om.random_seed = 11
om.use_foam = False
m_ag, nt, ba = mat_novo("Agua_f"); ba.inputs['Base Color'].default_value = (0.045, 0.085, 0.11, 1)
ba.inputs['Roughness'].default_value = 0.14; ba.inputs['IOR'].default_value = 1.333; ba.inputs['Coat Weight'].default_value = 0.5
agua.data.materials.append(m_ag)
# ajusta posicao para centralizar
agua.location = (-14, -14, 0)

# ---------------- cameras ----------------
cam_data = bpy.data.cameras.new("CamFicha"); cam = bpy.data.objects.new("CamFicha", cam_data)
scene.collection.objects.link(cam); scene.camera = cam

VISTAS = {
    "criatura": [
        ("frente", (0, -64, 4), (0, 0, 4), 50),
        ("lado", (64, 0, 4), (0, 0, 4), 50),
        ("costas", (0, 64, 4), (0, 0, 4), 50),
        ("close", (0, -19, 11.4), (0, -6.2, 11.3), 50),
    ],
    "balsa": [
        ("frente", (0, -5.2, 1.5), (0, 0, 0.7), 50),
        ("lado", (5.2, 0, 1.5), (0, 0, 0.7), 50),
        ("costas", (0, 5.2, 1.5), (0, 0, 0.7), 50),
        ("close", (0, -3.0, 1.4), (0, 0.05, 0.95), 55),
    ],
    "agua": [
        ("frente", (0, -17, 1.0), (0, 0, 0.1), 42),
        ("lado", (17, 0, 4.5), (0, 0, 0), 42),
        ("costas", (0, 17, 3.5), (0, 0, 0), 42),
        ("close", (0, -6, 0.8), (0, -1, 0.0), 50),
    ],
}

def mostrar(ativo):
    for o in group_objects:
        o.hide_render = not o.name.startswith(ativo)
    for o in scene.objects:
        if o.type == 'MESH' and o.name in ("F_Corpo", "F_Cabeca", "F_Crista-2", "F_Crista-1", "F_Crista0", "F_Crista1", "F_Crista2") and ativo != "criatura":
            o.hide_render = True

# agrupa os objetos de cada ativo pelo prefixo do nome
def ativo_do(nome):
    if nome.startswith(("F_Corpo", "F_Cabeca", "F_Crista", "F_Esclera", "F_Iris", "F_Pupila", "F_Orbita")): return "criatura"
    if nome.startswith(("F_Tronco", "F_Naufrago", "F_CabecaH")): return "balsa"
    if nome.startswith("F_Agua"): return "agua"
    return None

for ativo in ("criatura", "balsa", "agua"):
    for o in scene.objects:
        if o.type == 'MESH' and ativo_do(o.name) is not None:
            o.hide_render = ativo_do(o.name) != ativo
    piso.hide_render = (ativo == "agua")
    # ajusta piso: criatura em -12.6; balsa em -0.25
    piso.location.z = -0.25 if ativo == "balsa" else -12.6
    for nome, pos, alvo, lens in VISTAS[ativo]:
        cam.location = pos
        cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = lens
        scene.render.filepath = os.path.join(BRUTOS, f"{ativo}_{nome}.png")
        bpy.ops.render.render(write_still=True)
        print("FICHA OK:", ativo, nome)
