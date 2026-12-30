# -*- coding: utf-8 -*-
"""Motor de render da cena01 no Blender (Cycles, CPU).
Le cena01/camera.json (o MESMO arquivo de camera do animatic Three.js) e a timeline de cena01/direcao.js.

Uso (chamado por scripts/render_cena.py):
blender -b --factory-startup --python scripts/blender_cena.py -- --modo still --frames 300 --w 960 --h 540 --samples 24 --saida saida/cena01-still.png
"""
import bpy, sys, json, math, os
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ----------------------------- argumentos -----------------------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(nome, padrao=None):
    if nome in argv:
        return argv[argv.index(nome) + 1]
    return padrao
MODO = arg("--modo", "still")
FRAMES = arg("--frames", "300")
SAIDA = arg("--saida", os.path.join(ROOT, "saida", "cena01-still.png"))
W = int(arg("--w", "960")); H = int(arg("--h", "540"))
SAMPLES = int(arg("--samples", "24"))
THREADS = int(arg("--threads", "0"))
BOUNCES = int(arg("--bounces", "4"))
GPU = arg("--gpu", "0") in ("1", "true", "sim")
SALVAR_BLEND = arg("--salvar-blend", "")
PREFIXO = arg("--prefixo", os.path.join(ROOT, "saida", "previa", "f_"))

with open(os.path.join(ROOT, "cena01", "camera.json"), encoding="utf-8") as f:
    CAM = json.load(f)

FPS = CAM["fps"]
DUR = CAM["duracao"]

# ----------------------------- saida da direcao (igual a direcao.js) -----------------------------
def clamp01(x): return max(0.0, min(1.0, x))
def smooth(x):
    k = clamp01(x); return k * k * (3 - 2 * k)
def ease(x):
    k = clamp01(x); return 2 * k * k if k < 0.5 else 1 - (-2 * k + 2) ** 2 / 2
def lerp(a, b, k): return a + (b - a) * k

def elevacao(t):
    return lerp(-13, 0, smooth((t - 4) / 6))
def nivel_agua(t):
    if t < 4: return 0
    if t < 9: return 1.6 * smooth((t - 4) / 5)
    if t < 10: return 1.6
    if t < 13: return 1.6 * (1 - smooth((t - 10) / 3))
    return 0
def cortina(t):
    if t < 10 or t > 13.5: return 0
    return math.sin(math.pi * clamp01((t - 10) / 3.5))
def abertura(t):
    return lerp(0.04, 1, smooth((t - 18) / 3))
def olhar(t):
    if t < 21: return (0, 0)
    if t < 23.2: return (lerp(0, -0.45, smooth((t - 21) / 2.2)), 0.05)
    if t < 25.2: return (lerp(-0.45, 0.45, smooth((t - 23.2) / 2.0)), 0.05)
    if t < 27.4:
        k = smooth((t - 25.2) / 2.2)
        return (lerp(0.45, -0.18, k), lerp(0.05, -0.28, k))
    return (-0.18, lerp(-0.28, -0.32, smooth((t - 27.4) / 1.5)))
def dilatacao(t):
    return lerp(1, 1.25, smooth((t - 26) / 3))

CRIATURA_Y = 21.6   # Three z=-21.6 -> Blender y=+21.6
OLHO_LOCAL_Y = -6.05
OLHO_LOCAL_Z = 11.4

# ----------------------------- cena base -----------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ENGINE = arg("--engine", "cycles").lower()
if ENGINE == "eevee":
    # EEVEE roda na GPU integrada (Iris Xe via OpenGL) e e' ~10x mais rapido que o Cycles no CPU.
    scene.render.engine = 'BLENDER_EEVEE'
    ee = scene.eevee
    if hasattr(ee, "taa_render_samples"): ee.taa_render_samples = max(8, SAMPLES * 4)
    if hasattr(ee, "use_raytracing"): ee.use_raytracing = True
    if hasattr(ee, "use_volumetric_shadows"): ee.use_volumetric_shadows = True
    if hasattr(ee, "volumetric_tile_size"): ee.volumetric_tile_size = '4'
    if hasattr(ee, "volumetric_samples"): ee.volumetric_samples = max(32, SAMPLES * 4)
    if hasattr(ee, "use_gtao"): ee.use_gtao = True
else:
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = BOUNCES
    scene.cycles.diffuse_bounces = max(1, BOUNCES - 2)
    scene.cycles.glossy_bounces = max(1, BOUNCES - 2)
    scene.cycles.transmission_bounces = max(1, BOUNCES - 2)
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 6
    if GPU:
        # Colab/Kaggle (T4) ou qualquer NVIDIA: CUDA primeiro, OptiX como reserva.
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for tipo in ('CUDA', 'OPTIX'):
            try:
                prefs.compute_device_type = tipo
                prefs.get_devices()
                placas = [d for d in prefs.devices if d.type == tipo]
                if not placas: continue
                for d in prefs.devices: d.use = (d.type == tipo)
                scene.cycles.device = 'GPU'
                print("GPU:", tipo, [d.name for d in placas])
                break
            except Exception as e:
                print("GPU falhou", tipo, e)
        if scene.cycles.device != 'GPU':
            print("GPU: nenhuma placa encontrada, usando CPU")
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.threads_mode = 'FIXED' if THREADS > 0 else 'AUTO'
if THREADS > 0:
    scene.render.threads = THREADS

# ----------------------------- helpers -----------------------------
def mat_novo(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, bsdf

def col(bsdf, r, g, b, a=1.0):
    bsdf.inputs['Base Color'].default_value = (r, g, b, a)

def bump_ruido(nt, bsdf, escala, detalhe, forca, distancia, distortion=0.0, entrada=None):
    ruido = nt.nodes.new('ShaderNodeTexNoise')
    ruido.inputs['Scale'].default_value = escala
    ruido.inputs['Detail'].default_value = detalhe
    ruido.inputs['Roughness'].default_value = 0.55
    ruido.inputs['Distortion'].default_value = distortion
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = forca
    bump.inputs['Distance'].default_value = distancia
    nt.links.new(ruido.outputs['Fac'], bump.inputs['Height'])
    if entrada is not None:
        nt.links.new(entrada.outputs['Normal'], bump.inputs['Normal'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return bump

def criar_esfera(nome, raio, loc, escala=(1, 1, 1), seg=48, anel=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=anel, radius=raio, location=loc)
    o = bpy.context.object; o.name = nome
    o.data.transform(Matrix.Diagonal((escala[0], escala[1], escala[2], 1.0)))
    for p in o.data.polygons: p.use_smooth = True
    return o

def criar_cilindro(nome, raio, prof, loc, rot=(0, 0, 0), vert=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vert, radius=raio, depth=prof, location=loc, rotation=rot)
    o = bpy.context.object; o.name = nome
    for p in o.data.polygons: p.use_smooth = True
    return o

def kf(obj, caminho, frame):
    obj.keyframe_insert(data_path=caminho, frame=frame)

# ----------------------------- mundo: ceu frio + neblina -----------------------------
world = bpy.data.worlds.new("Mundo")
scene.world = world
world.use_nodes = True
wn = world.node_tree
for n in list(wn.nodes): wn.nodes.remove(n)
wout = wn.nodes.new('ShaderNodeOutputWorld')
bg = wn.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.50, 0.61, 0.71, 1.0)   # ceu frio (estilo.md)
bg.inputs['Strength'].default_value = 1.15
wn.links.new(bg.outputs['Background'], wout.inputs['Surface'])
vol = wn.nodes.new('ShaderNodeVolumeScatter')
vol.inputs['Color'].default_value = (0.72, 0.80, 0.86, 1.0)
vol.inputs['Density'].default_value = 0.0075                   # neblina
vol.inputs['Anisotropy'].default_value = 0.25
wn.links.new(vol.outputs['Volume'], wout.inputs['Volume'])

# ----------------------------- luz -----------------------------
def luz_sol(nome, energia, cor, angle_deg, pos, alvo):
    ld = bpy.data.lights.new(nome, 'SUN'); ld.energy = energia; ld.color = cor; ld.angle = math.radians(angle_deg)
    o = bpy.data.objects.new(nome, ld); scene.collection.objects.link(o)
    o.location = pos
    d = Vector(alvo) - Vector(pos)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

luz_sol("Sol_difuso", 3.0, (0.86, 0.92, 1.0), 18, (-28, -18, 38), (0, 10, 4))
area = bpy.data.lights.new("Luz_rim", 'AREA'); area.energy = 90000; area.size = 35; area.color = (0.72, 0.84, 0.95)
oa = bpy.data.objects.new("Luz_rim", area); scene.collection.objects.link(oa)
oa.location = (14, 40, 18)
oa.rotation_euler = (Vector((0, 21.6, 8)) - oa.location).to_track_quat('-Z', 'Y').to_euler()

# ----------------------------- oceano (Ocean modifier) -----------------------------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 10, 0))
agua = bpy.context.object; agua.name = "Oceano"
om = agua.modifiers.new("Ocean", 'OCEAN')
om.geometry_mode = 'GENERATE'
om.resolution = 10
om.viewport_resolution = 10
om.size = 1.0
om.spatial_size = 80
om.repeat_x = 3; om.repeat_y = 3
om.wave_scale = 0.42
om.wave_scale_min = 0.02
om.choppiness = 0.55
om.wind_velocity = 6.0
om.wave_alignment = 0.35
om.wave_direction = math.radians(35)
om.damping = 0.6
om.depth = 80
OCEANO_X, OCEANO_Y = -80.0, -70.0  # centraliza a malha gerada em torno de (0, 10)
om.random_seed = 7
om.use_normals = True

m_agua, nt, bsdf = mat_novo("Agua")
col(bsdf, 0.035, 0.075, 0.105)
bsdf.inputs['Roughness'].default_value = 0.13
bsdf.inputs['IOR'].default_value = 1.333
bsdf.inputs['Transmission Weight'].default_value = 0.18
bsdf.inputs['Coat Weight'].default_value = 0.45
bsdf.inputs['Coat Roughness'].default_value = 0.08
bump_ruido(nt, bsdf, 1.2, 4.0, 0.22, 0.06)
agua.data.materials.append(m_agua)

# ----------------------------- materiais da criatura -----------------------------
def mat_pele(nome, escuro=0.0, aspereza=0.5, subsurf=0.08):
    m, nt, b = mat_novo(nome)
    # manchas / partes mais molhadas (imperfeicao) via ruido grande
    ruido_cor = nt.nodes.new('ShaderNodeTexNoise')
    ruido_cor.inputs['Scale'].default_value = 0.35
    ruido_cor.inputs['Detail'].default_value = 3.0
    rampa = nt.nodes.new('ShaderNodeValToRGB')
    rampa.color_ramp.elements[0].position = 0.42
    rampa.color_ramp.elements[0].color = (0.34, 0.37, 0.37, 1.0)
    rampa.color_ramp.elements[1].position = 0.62
    rampa.color_ramp.elements[1].color = (0.48, 0.52, 0.51, 1.0)
    nt.links.new(ruido_cor.outputs['Fac'], rampa.inputs['Fac'])
    nt.links.new(rampa.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = aspereza
    b.inputs['Subsurface Weight'].default_value = subsurf
    b.inputs['Subsurface Radius'].default_value = (0.25, 0.12, 0.08)
    b.inputs['Subsurface Scale'].default_value = 0.6
    b.inputs['Coat Weight'].default_value = 0.28
    b.inputs['Coat Roughness'].default_value = 0.15
    # tres escalas de textura: dobra grande, ruga media, poro pequeno
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.16; n1.inputs['Detail'].default_value = 3.0; n1.inputs['Distortion'].default_value = 1.2
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.6; n2.inputs['Detail'].default_value = 5.0; n2.inputs['Roughness'].default_value = 0.6
    n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 11.0; n3.inputs['Detail'].default_value = 2.0
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = 0.55; b1.inputs['Distance'].default_value = 0.65
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = 0.32; b2.inputs['Distance'].default_value = 0.12
    b3 = nt.nodes.new('ShaderNodeBump'); b3.inputs['Strength'].default_value = 0.18; b3.inputs['Distance'].default_value = 0.02
    nt.links.new(n1.outputs['Fac'], b1.inputs['Height'])
    nt.links.new(n2.outputs['Fac'], b2.inputs['Height'])
    nt.links.new(n3.outputs['Fac'], b3.inputs['Height'])
    nt.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    nt.links.new(b2.outputs['Normal'], b3.inputs['Normal'])
    nt.links.new(b3.outputs['Normal'], b.inputs['Normal'])
    return m

m_pele = mat_pele("Pele_criatura")
m_pele_escura = mat_pele("Pele_criatura_escura", escuro=1.0, aspereza=0.55)

# ----------------------------- criatura -----------------------------
criatura = bpy.data.objects.new("Criatura", None)
scene.collection.objects.link(criatura)
criatura.location = (0, CRIATURA_Y, -13)

def parte_criatura(o, material, displace=1.0, escala_tex=2.5):
    o.parent = criatura
    o.data.materials.append(material)
    if displace > 0:
        sub = o.modifiers.new("Sub", 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
        tex = bpy.data.textures.new(o.name + "_tex", 'CLOUDS')
        tex.noise_scale = escala_tex; tex.noise_depth = 2
        d = o.modifiers.new("Disp", 'DISPLACE'); d.texture = tex; d.strength = displace; d.mid_level = 0.5

corpo = criar_esfera("Corpo", 1.0, (0, 0, 0), (20, 8, 12.5))
parte_criatura(corpo, m_pele, 1.4, 3.2)
cabeca = criar_esfera("Cabeca", 1.0, (0, -1.6, 6.8), (9.5, 6.2, 6.8))
parte_criatura(cabeca, m_pele, 0.8, 2.2)
for i in range(-2, 3):
    crista = criar_esfera(f"Crista{i}", 1.0, (i * 6.2, 3.6, 7.6 - abs(i) * 0.5), (1.9, 1.3, 6.4 - abs(i) * 0.7), 24, 16)
    parte_criatura(crista, m_pele_escura, 0.5, 1.5)

# olho
olho_grupo = bpy.data.objects.new("OlhoGrupo", None)
scene.collection.objects.link(olho_grupo)
olho_grupo.parent = criatura
olho_grupo.location = (0, OLHO_LOCAL_Y, OLHO_LOCAL_Z)

m_esclera, nt, b = mat_novo("Esclera"); col(b, 0.62, 0.55, 0.38); b.inputs['Roughness'].default_value = 0.16; b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Subsurface Weight'].default_value = 0.04
m_iris, nt, b = mat_novo("Iris"); col(b, 0.30, 0.16, 0.035); b.inputs['Roughness'].default_value = 0.2
m_pupila, nt, b = mat_novo("Pupila"); col(b, 0.004, 0.004, 0.004); b.inputs['Roughness'].default_value = 0.1
m_orbita, nt, b = mat_novo("Orbita"); col(b, 0.06, 0.085, 0.105); b.inputs['Roughness'].default_value = 0.8; bump_ruido(nt, b, 0.4, 3.0, 0.4, 0.4)

esclera = criar_esfera("Esclera", 1.6, (0, 0, 0))
esclera.parent = olho_grupo; esclera.data.materials.append(m_esclera)
iris = criar_esfera("Iris", 0.74, (0, -1.45, 0), (1, 0.22, 1), 32, 16)
iris.parent = olho_grupo; iris.data.materials.append(m_iris)
pupila = criar_esfera("Pupila", 0.33, (0, -1.84, 0), (1, 0.16, 1), 24, 12)
pupila.parent = olho_grupo; pupila.data.materials.append(m_pupila)
# anel da orbita atras do olho (escuro)
bpy.ops.mesh.primitive_torus_add(major_radius=1.72, minor_radius=0.3, major_segments=40, minor_segments=12, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
orbita = bpy.context.object; orbita.name = "Orbita"
orbita.parent = olho_grupo; orbita.location = (0, 0.1, 0); orbita.data.materials.append(m_orbita)
for p in orbita.data.polygons: p.use_smooth = True

# ----------------------------- balsa + naufrago -----------------------------
m_madeira, nt, b = mat_novo("Madeira"); col(b, 0.13, 0.075, 0.04); b.inputs['Roughness'].default_value = 0.88; bump_ruido(nt, b, 3.0, 4.0, 0.5, 0.05)
m_roupa, nt, b = mat_novo("Roupa"); col(b, 0.33, 0.10, 0.045); b.inputs['Roughness'].default_value = 0.85
m_pele_h, nt, b = mat_novo("Pele_humana"); col(b, 0.55, 0.36, 0.24); b.inputs['Roughness'].default_value = 0.6

balsa = bpy.data.objects.new("Balsa", None); scene.collection.objects.link(balsa)
balsa.location = (0, 0, 0.12)
for i in (-1, 0, 1):
    tr = criar_cilindro(f"Tronco{i}", 0.17, 2.5, (i * 0.36, 0, 0), (math.radians(90), 0, 0), 16)
    tr.parent = balsa; tr.data.materials.append(m_madeira)
torso = criar_cilindro("Naufrago", 0.15, 0.62, (0, 0.1, 0.62), (0, 0, 0), 16)
torso.parent = balsa; torso.data.materials.append(m_roupa)
cab = criar_esfera("CabecaHumana", 0.16, (0, 0.1, 1.1), (1, 1, 1), 20, 12)
cab.parent = balsa; cab.data.materials.append(m_pele_h)

# ----------------------------- cortina de agua -----------------------------
cortina_e = bpy.data.objects.new("Cortina", None); scene.collection.objects.link(cortina_e)
cortina_e.location = (0, CRIATURA_Y - 1.0, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=14, depth=26, end_fill_type='NOTHING', location=(0, 0, 0))
cort = bpy.context.object; cort.name = "CortinaMalha"; cort.parent = cortina_e
for p in cort.data.polygons: p.use_smooth = True
m_cort, nt, b = mat_novo("Agua_cortina")
col(b, 0.55, 0.70, 0.80); b.inputs['Roughness'].default_value = 0.18; b.inputs['Transmission Weight'].default_value = 0.35
b.inputs['Alpha'].default_value = 0.0
bump_ruido(nt, b, 0.8, 3.0, 0.25, 0.3, distortion=1.5)
cort.data.materials.append(m_cort)
cortina_alpha = b.inputs['Alpha']

# ----------------------------- camera (arquivo compartilhado) -----------------------------
cam_data = bpy.data.cameras.new("CameraCena")
cam = bpy.data.objects.new("CameraCena", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_fit = 'HORIZONTAL'
cam_data.clip_end = 1000

def three_para_blender(p):
    return Vector((p[0], -p[2], p[1]))

for fr in CAM["frames"]:
    f = fr["frame"] + 1
    pos = three_para_blender(fr["pos"]); alvo = three_para_blender(fr["target"])
    cam.location = pos
    cam.rotation_euler = (alvo - pos).to_track_quat('-Z', 'Y').to_euler()
    hfov = 2 * math.atan(math.tan(math.radians(fr["fov"]) / 2) * (W / H))
    cam_data.lens = cam_data.sensor_width / (2 * math.tan(hfov / 2))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam_data.keyframe_insert("lens", frame=f)
    bpy.context.view_layer.update()

# ----------------------------- animacao por quadro -----------------------------
cache_olhar = None
for fr in CAM["frames"]:
    f = fr["frame"] + 1; t = fr["t"]
    # criatura sobe 13 m (4 a 10 s)
    criatura.location = (0, CRIATURA_Y, elevacao(t))
    criatura.keyframe_insert("location", frame=f)
    # agua: nivel + tempo das ondas
    agua.location = (OCEANO_X, OCEANO_Y, nivel_agua(t))
    agua.keyframe_insert("location", frame=f)
    om.time = t
    om.keyframe_insert("time", frame=f)
    # olho: abre, procura, acha a balsa
    a = max(0.03, abertura(t))
    olho_grupo.scale = (1, 1, a)
    olho_grupo.keyframe_insert("scale", frame=f)
    ox, oy = olhar(t)
    bx, bz = ox * 0.85, oy * 0.85
    by = -math.sqrt(max(0.05, 1.6 * 1.6 - bx * bx - bz * bz))
    iris.location = (bx, by - 0.06, bz)
    iris.keyframe_insert("location", frame=f)
    pupila.location = (bx, by - 0.24, bz)
    pupila.keyframe_insert("location", frame=f)
    d = dilatacao(t)
    pupila.scale = (d, 1, d)
    pupila.keyframe_insert("scale", frame=f)
    # balsa balanca
    bob = nivel_agua(t) * 0.55 + 0.12 * math.sin(2.2 * t) + 0.05 * math.sin(3.1 * t + 1)
    balsa.location = (0, 0, 0.12 + bob)
    balsa.rotation_euler = (0.04 * math.sin(1.4 * t + 0.5), 0.06 * math.sin(1.9 * t), 0)
    balsa.keyframe_insert("location", frame=f)
    balsa.keyframe_insert("rotation_euler", frame=f)
    # cortina
    cu = cortina(t)
    cortina_e.scale = (1, 1, 0.25 + 0.9 * cu)
    cortina_e.location = (0, CRIATURA_Y - 1.0, 10 - 16 * cu)
    cortina_e.keyframe_insert("scale", frame=f)
    cortina_e.keyframe_insert("location", frame=f)
    cortina_alpha.default_value = 0.42 * cu
    cortina_alpha.keyframe_insert("default_value", frame=f)
    if not (10 <= t <= 13.5):
        cort.hide_render = True
    else:
        cort.hide_render = False

# ----------------------------- salvar .blend (opcional: SheepIt, backup) -----------------------------
if SALVAR_BLEND:
    scene.frame_start = 1; scene.frame_end = max(1, len(CAM["frames"]))
    os.makedirs(os.path.dirname(os.path.abspath(SALVAR_BLEND)) or ".", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SALVAR_BLEND))
    print("BLEND OK:", SALVAR_BLEND)

# ----------------------------- render -----------------------------
if MODO == "blend":
    print("MODO BLEND: so salvou o .blend, sem renderizar")
elif MODO == "still":
    frames = [int(x) for x in FRAMES.split(",")]
    for fr in frames:
        scene.frame_set(fr)
        base, ext = os.path.splitext(SAIDA)
        scene.render.filepath = SAIDA if len(frames) == 1 else f"{base}_f{fr}{ext or '.png'}"
        bpy.ops.render.render(write_still=True)
        print("STILL OK:", scene.render.filepath)
else:
    a, b = [int(x) for x in FRAMES.split("-")]
    os.makedirs(os.path.dirname(PREFIXO), exist_ok=True)
    scene.frame_start = a
    scene.frame_end = b
    scene.render.filepath = PREFIXO
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    bpy.ops.render.render(animation=True)
    print("ANIMACAO OK:", a, "a", b)
