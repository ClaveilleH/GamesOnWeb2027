import bpy
from mathutils import Matrix, Vector
from atelier import (
    LAVANDE,
    creer_objet,
    dossier_rendus,
    lin,
    materiaux,
    mix,
    options,
    rgb,
    scene,
    sources,
    zone,
)
from ouvrage import voie
from rame import arriere, avant, rame

# Cuisson Cycles en un passage. Les copies participent aux ombres,
# seul le premier exemplaire de chaque module fournit la couleur commune.
quick = "rapide" in options


def cuisson():
    bpy.context.view_layer.update()
    offsets = {}
    verts = []
    faces = []
    for objet in list(scene.objects):
        if objet.type != "MESH":
            continue
        objet.hide_render = True
        maillage = objet.data
        if maillage.materials[0].name not in ("coque", "decor"):
            continue
        offsets.setdefault(maillage, len(verts))
        start = len(verts)
        verts.extend(objet.matrix_world @ sommet.co for sommet in maillage.vertices)
        for face_source in maillage.polygons:
            faces.append([start + indice for indice in face_source.vertices])
    maillage = bpy.data.meshes.new("Cuisson")
    maillage.from_pydata(verts, [], faces)
    maillage.materials.append(materiaux["coque"])
    ao = maillage.color_attributes.new(name="AO", type="FLOAT_COLOR", domain="CORNER")
    objet = creer_objet("Gabarit", maillage)
    objet.select_set(True)
    bpy.context.view_layer.objects.active = objet
    scene.render.bake.target = "VERTEX_COLORS"
    scene.cycles.samples = 6 if quick else 32
    scene.world.light_settings.distance = 1.35
    bpy.ops.object.bake(type="AO")
    print("AO", sum(echantillon.color[0] for echantillon in ao.data) / len(ao.data), flush=True)
    for mesh, offset in offsets.items():
        attr = mesh.color_attributes["Col"]
        for rang, donnee in enumerate(attr.data):
            oc = max(0, min(1, ao.data[offset + rang].color[0]))
            donnee.color = (*(sommet * (0.65 + 0.35 * oc) for sommet in donnee.color[:3]), 1)
    bpy.data.objects.remove(objet, do_unlink=True)
    bpy.data.meshes.remove(maillage)
    for objet in scene.objects:
        objet.hide_render = False


cuisson()
zone("09 • Points de vue")


def cam(nom_vue, pos, target, lens):
    donnee = bpy.data.cameras.new(nom_vue)
    donnee.lens = lens
    donnee.clip_end = 1250
    donnee.clip_start = 0.028
    objet = creer_objet("cam_" + nom_vue, donnee, pos)
    objet.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return objet


cam("p1", (-122, -46, 11.9), (-103, 0, 3.9), 22)
cam("p2", (-103.58, -1.825, 7.34), (-95, -1.175, 7.22), 24)
cam("p5", (8.17, -1.19, 7.41), (14, -2.32, 7.03), 18)
cam("p6", (-6.43, -13.61, 8.38), (10, -3.96, 7.51), 30)
cam("p7", (25.93, -4.06, 7.36), (36, -7.53, 7.91), 20)
cam("p8", (37.88, -6.86, 9.67), (45, -6.66, 4.43), 17)
rue = cam("p9", (26.76, -4.46, 3.27), (35.2, -13, 3.27), 14.55)
rue.data.shift_x = 0.216
rue.data.shift_y = -0.096
cam("bas", (39.82, -7.67, 1.7), (31, -8.97, 2.03), 20)
cam("bouche", (30.5, -3.76, 1.7), (30.5, -7.6, 1.98), 15)
top = cam("plan", (-65, -8, 120), (-65, -8, 0), 35)
top.data.type = "ORTHO"
top.data.ortho_scale = 347
travel = {
    "p6": (16.74, -1.7, 6),
    "p1": (-115, -1.7, 6),
    "p2": (-92, -1.7, 6),
    "p4": voie(-192, -1.7, 6),
}
angle = 77 / 105


def window(abscisse, ordonnee, altitude):
    return travel["p4"] + Matrix.Rotation(angle, 3, "Z") @ Vector((abscisse, ordonnee, altitude))


# Le décentrement garde le cadre de la baie et la rue dans le même champ.
fenetre = cam("p4", window(-6.39, -1.13, 1.47), window(-6.38, -2.13, 1.47), 5.8)
fenetre.data.shift_x = -0.494
fenetre.data.shift_y = -0.015
scene.camera = scene.objects["cam_p7"]


def exporter():
    for nom_materiau in ("ciel", "lumiere"):
        graphe = materiaux[nom_materiau].node_tree
        unlit = graphe.nodes.new("ShaderNodeBackground")
        graphe.links.new(
            next(noeud for noeud in graphe.nodes if noeud.type == "VERTEX_COLOR").outputs[0],
            unlit.inputs[0],
        )
        graphe.links.new(
            unlit.outputs[0],
            next(noeud for noeud in graphe.nodes if noeud.type == "OUTPUT_MATERIAL").inputs[0],
        )
    bpy.ops.export_scene.gltf(
        filepath=str(sources / "prologue.glb"),
        export_format="GLB",
        export_vertex_color="ACTIVE",
        export_extras=True,
        export_yup=True,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
        export_draco_mesh_compression_enable=False,
        export_apply=True,
    )


if not quick:
    exporter()


def eclairage():
    # Prévisualisation
    sun = bpy.data.lights.new("Matin", type="SUN")
    sun.energy = 10.4
    sun.color = lin(rgb("FFD596"))
    sun.angle = 0.019
    creer_objet("Soleil", sun, (0, 0, 22)).rotation_euler = (
        Vector((1, 0.232, 0.262)).to_track_quat("Z", "Y").to_euler()
    )
    # Renvoi du soleil sur les façades opposées.
    rebond = bpy.data.lights.new("Réflexion des façades", type="SUN")
    rebond.energy = 1.84
    rebond.color = lin(rgb("FFDCB2"))
    rebond.angle = 0.081
    creer_objet("Lumière réfléchie", rebond, (0, -18, 18)).rotation_euler = (
        Vector((0.45, -1, 0.61)).to_track_quat("Z", "Y").to_euler()
    )
    # Rebond du trottoir vers les entretoises.
    retour = bpy.data.lights.new("Rebond du trottoir", type="AREA")
    retour.shape = "RECTANGLE"
    retour.size = 16
    retour.size_y = 7
    retour.color = lin(rgb("FFDCBD"))
    retour.energy = 1360
    creer_objet("Rebond sous tablier", retour, (32, -6, 0.43)).rotation_euler.x = 3.141593
    lampe = bpy.data.lights.new("Éclairage de la voûte", type="POINT")
    lampe.color = lin(rgb("FFB85E"))
    lampe.energy = 780
    lampe.shadow_soft_size = 1.8
    creer_objet("Reflet ocre sous voûte", lampe, (81.3, 0, 7.7))
    reflet = bpy.data.lights.new("Reflet des marches", type="AREA")
    reflet.energy = 95
    reflet.color = lin(rgb("FFBE68"))
    reflet.size = 2.2
    creer_objet("Rebond de la trémie", reflet, (30.5, -9.7, 1.6))
    # Rebond chaud sous les berceaux. Les sources suivent la rame en prévisualisation.
    for voiture in (avant, arriere):
        for position in [-3.6, 0, 3.6]:
            lanterne = bpy.data.lights.new("Rebond miel", type="AREA")
            lanterne.energy = 40
            lanterne.color = lin(rgb("FFC787"))
            lanterne.size = 2.1
            creer_objet("Rebond intérieur", lanterne, (position, 0, 2.54), voiture)
    bg = next(noeud for noeud in scene.world.node_tree.nodes if noeud.type == "BACKGROUND")
    bg.inputs[0].default_value = (*lin(mix(LAVANDE, (0.61, 0.425, 0.89), 0.31)), 1)
    bg.inputs[1].default_value = 1.41
    for nom_materiau in ["coque", "decor", "verriere"]:
        graphe = materiaux[nom_materiau].node_tree
        surface = next(noeud for noeud in graphe.nodes if noeud.type == "BSDF_PRINCIPLED")
        graphe.links.new(
            next(noeud for noeud in graphe.nodes if noeud.type == "VERTEX_COLOR").outputs[0],
            surface.inputs["Emission Color"],
        )
        surface.inputs["Emission Strength"].default_value = (
            0.76 if nom_materiau == "verriere" else 0.213
        )
    for nom_materiau in ("ciel", "lumiere"):
        graphe = materiaux[nom_materiau].node_tree
        emission = next(noeud for noeud in graphe.nodes if noeud.type == "EMISSION")
        emission.inputs[1].default_value = 1.35 if nom_materiau == "ciel" else 1.62
        graphe.links.new(
            emission.outputs[0],
            next(noeud for noeud in graphe.nodes if noeud.type == "OUTPUT_MATERIAL").inputs[0],
        )
        for node in list(graphe.nodes):
            if node.type == "BACKGROUND":
                graphe.nodes.remove(node)
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    for ob in scene.objects:
        if ob.type == "MESH" and ob.users_collection[0].name[:2] in ("06", "07", "08"):
            ob.visible_shadow = False
            if ob.data.materials[0].name == "ciel":
                ob.visible_diffuse = False
                ob.visible_glossy = False
    scene.view_settings.exposure = -0.14


eclairage()
scene.cycles.samples = 3 if quick else 32
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.09
scene.cycles.adaptive_min_samples = 2 if quick else 4
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 50 if quick else 100
scene.render.image_settings.file_format = "PNG"
scene.view_layers[0].use_pass_mist = True
mist = scene.world.mist_settings
mist.start = 60
mist.depth = 203
mist.falloff = "LINEAR"
graphe = scene.compositing_node_group = bpy.data.node_groups.new("Brume", "CompositorNodeTree")
graphe.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
result = graphe.nodes.new("NodeGroupOutput")
layers = graphe.nodes.new("CompositorNodeRLayers")
blend = graphe.nodes.new("ShaderNodeMix")
blend.data_type = "RGBA"
blend.inputs[7].default_value = (0.46, 0.395, 0.76, 1)
fade = graphe.nodes.new("ShaderNodeMath")
fade.operation = "MULTIPLY"
fade.inputs[1].default_value = 0.163
graphe.links.new(layers.outputs["Mist"], fade.inputs[0])
graphe.links.new(fade.outputs[0], blend.inputs[0])
graphe.links.new(layers.outputs["Image"], blend.inputs[6])
graphe.links.new(blend.outputs[2], result.inputs[0])
layers.location = (-600, 0)
fade.location = (-350, -160)
blend.location = (-150, 0)
result.location = (100, 0)
if not quick:
    scene.render.filepath = str(dossier_rendus / "cam_p7.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(sources / "prologue.blend"))


def rendre_vues():
    for name in ["p1", "p2", "p4", "p5", "p6", "p7", "p8", "p9", "bas", "bouche", "plan"]:
        if set(options) - {"rapide"} and name not in options:
            continue
        print("VUE", name, flush=True)
        rame.location = travel.get(name, (20, -1.7, 6))
        rame.rotation_euler.z = angle if name == "p4" else 0
        scene.camera = scene.objects["cam_" + name]
        fade.inputs[1].default_value = 0 if name == "plan" else 0.163
        scene.render.filepath = str(dossier_rendus / ("cam_" + name + ".png"))
        bpy.ops.render.render(write_still=True)


rendre_vues()
rame.location = (20, -1.7, 6)
rame.rotation_euler.z = 0
