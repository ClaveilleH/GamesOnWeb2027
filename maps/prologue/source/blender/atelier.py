"""Géométrie commune, palette et conventions d’export."""

import bpy, bmesh, sys, random
from pathlib import Path
from math import pi, tau, cos, sin
from mathutils import Vector, Matrix

scripts = Path(__file__).resolve().parent
sources = scripts.parent
options = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
dossier_rendus = Path(options.pop(0) if options else ".dream-loop/prologue/tour-5").resolve()
dossier_rendus.mkdir(parents=True, exist_ok=True)
random.seed(72)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.world = bpy.data.worlds.new("Aube")
scene.world.use_nodes = True


def rgb(hexadecimal):
    return tuple(int(hexadecimal[debut : debut + 2], 16) / 255 for debut in (0, 2, 4))


def mix(debut, fin, proportion=0.5):
    return tuple(
        source * (1 - proportion) + cible * proportion for source, cible in zip(debut, fin)
    )


def tone(couleur, facteur):
    return tuple(min(canal * facteur, 1) for canal in couleur)


def lin(couleur):
    return tuple(
        canal / 12.92 if canal < 0.04045 else ((canal + 0.055) / 1.055) ** 2.4 for canal in couleur
    )


CREME, TERRE_CUITE, SAUGE, OCRE, ARDOISE, LAVANDE = map(
    rgb, "F6EFE2 D96B4F 7FA68E E6B35A 37424D 9EA5BF".split()
)
FONTE = mix(SAUGE, LAVANDE, 0.18)
ZINC = mix(ARDOISE, LAVANDE, 0.66)
ACIER = mix(ARDOISE, LAVANDE, 0.54)
BEURRE = mix(CREME, OCRE, 0.24)
BOIS = mix(TERRE_CUITE, ARDOISE, 0.53)
materiaux = {}
for nom_materiau in ("coque", "decor", "vitre", "verriere", "lumiere", "ciel"):
    materiau = materiaux[nom_materiau] = bpy.data.materials.new(nom_materiau)
    materiau.use_nodes = True
    nt = materiau.node_tree
    bs = next(noeud for noeud in nt.nodes if noeud.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 1
    bs.inputs["Specular IOR Level"].default_value = 0
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-550, 200)
    if nom_materiau in ("ciel", "lumiere"):
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(vc.outputs[0], em.inputs[0])
        nt.links.new(
            em.outputs[0],
            next(noeud for noeud in nt.nodes if noeud.type == "OUTPUT_MATERIAL").inputs[0],
        )
        nt.nodes.remove(bs)
    else:
        nt.links.new(vc.outputs[0], bs.inputs["Base Color"])
        if nom_materiau in ("vitre", "verriere"):
            materiau.surface_render_method = "BLENDED"
            bs.inputs["Alpha"].default_value = 0.41 if nom_materiau == "verriere" else 0.15


def zone(name):
    global collection_active
    collection_active = bpy.data.collections.new(name)
    scene.collection.children.link(collection_active)
    return collection_active


def creer_objet(name, data=None, loc=(0, 0, 0), parent=None, coll=True):
    objet = bpy.data.objects.new(name, data)
    collection_active.objects.link(objet)
    objet.parent = parent
    objet.location = loc
    if objet.type == "MESH":
        objet["collider"] = "mesh" if coll else "none"
        if data.materials[0].name in ("ciel", "lumiere", "vitre"):
            objet.visible_shadow = False
    return objet


def copie_liee(objet, delta, angle=0, base=(0, 0, 0), parent=None, scale=(1, 1, 1)):
    position = objet.copy()
    collection_active.objects.link(position)
    if parent:
        position.parent = parent
    position.location = (
        Vector(delta)
        + Vector(base)
        + Matrix.Rotation(angle, 3, "Z") @ ((objet.location - Vector(base)) * Vector(scale))
    )
    position.rotation_euler.z += angle
    position.scale *= Vector(scale)
    return position


def ring(abscisse, ordonnee, rayon, segments=8):
    return [
        (
            abscisse + cos(indice * tau / segments) * rayon,
            ordonnee + sin(indice * tau / segments) * rayon,
        )
        for indice in range(segments)
    ]


def rectangle_arrondi(abscisse, ordonnee, largeur, hauteur, rayon, segments=2):
    return [
        (
            abscisse
            + sx * (largeur / 2 - rayon)
            + cos((indice + rang / segments) * pi / 2) * rayon,
            ordonnee
            + sy * (hauteur / 2 - rayon)
            + sin((indice + rang / segments) * pi / 2) * rayon,
        )
        for indice, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
        for rang in range(segments + 1)
    ]


def xz(path, ordonnee):
    return [(abscisse, ordonnee, altitude) for abscisse, altitude in path]


def yz(path, abscisse):
    return [(abscisse, ordonnee, altitude) for ordonnee, altitude in path]


def xy(path, altitude):
    return [(abscisse, ordonnee, altitude) for abscisse, ordonnee in path]


class Piece:
    def __init__(self):
        self.sommets = []
        self.faces = []
        self.teintes = []

    def face(self, points, teinte):
        points = list(points)
        self.faces.append(tuple(range(len(self.sommets), len(self.sommets) + len(points))))
        self.sommets.extend(points)
        self.teintes.append(teinte)

    def strip(self, debut, fin, teinte, loop=False):
        for indice in range(0 if loop else 1, len(debut)):
            self.face([debut[indice - 1], debut[indice], fin[indice], fin[indice - 1]], teinte)

    def solid(self, debut, fin, teinte, caps=True):
        self.strip(debut, fin, teinte, True)
        if caps:
            self.face(debut[::-1], teinte)
            self.face(fin, teinte)

    def box(self, abscisse, ordonnee, altitude, largeur, profondeur, hauteur, teinte, bev=0, *, omit=()):
        debut = [
            (abscisse + indice * largeur / 2, ordonnee + rang * profondeur / 2)
            for indice, rang in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        if not bev:
            bas, haut = xy(debut, altitude), xy(debut, altitude + hauteur)
            for i, cote in enumerate(("-x", "-y", "+x", "+y")):
                if cote not in omit:
                    self.face([bas[i - 1], bas[i], haut[i], haut[i - 1]], teinte)
            if "-z" not in omit:
                self.face(bas[::-1], teinte)
            if "+z" not in omit:
                self.face(haut, teinte)
            return
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for vecteur in bm.verts:
            vecteur.co = Vector((abscisse, ordonnee, altitude + hauteur / 2)) + vecteur.co * Vector(
                (largeur, profondeur, hauteur)
            )
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, affect="EDGES")
        for face_locale in bm.faces:
            self.face([tuple(vecteur.co) for vecteur in face_locale.verts], teinte)
        bm.free()

    def post(
        self, abscisse, ordonnee, altitude, rayon, hauteur, teinte, segments=6, r2=None, caps=True
    ):
        self.solid(
            xy(ring(abscisse, ordonnee, rayon, segments), altitude),
            xy(ring(abscisse, ordonnee, rayon if r2 is None else r2, segments), altitude + hauteur),
            teinte,
            caps,
        )

    def beam(self, debut, fin, largeur, teinte, profondeur=None, caps=False):
        vecteur = (Vector(fin) - Vector(debut)).normalized()
        perpendiculaire = vecteur.cross(
            Vector((0, 0, 1)) if abs(vecteur.z) < 0.99 else Vector((1, 0, 0))
        ).normalized()
        normale = vecteur.cross(perpendiculaire)

        def end(position):
            return [
                Vector(position)
                + perpendiculaire * indice * largeur / 2
                + normale * rang * (profondeur or largeur) / 2
                for indice, rang in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]

        self.solid(end(debut), end(fin), teinte, caps)

    def panel(self, abscisse, ordonnee, altitude, largeur, hauteur, teinte, flip=False):
        debut = xz(
            [
                (abscisse - largeur / 2, altitude),
                (abscisse + largeur / 2, altitude),
                (abscisse + largeur / 2, altitude + hauteur),
                (abscisse - largeur / 2, altitude + hauteur),
            ],
            ordonnee,
        )
        self.face(debut[::-1] if flip else debut, teinte)

    def path(self, points, largeur, teinte, depth=0):
        # ruban plat, ou silhouette extrudée dans le plan des points
        points = list(map(Vector, points))
        vecteur = (
            Vector((0, 1, 0))
            if points[0].y == points[-1].y and all(position.y == points[0].y for position in points)
            else Vector((1, 0, 0))
        )
        offs = [
            (points[min(indice + 1, len(points) - 1)] - points[max(indice - 1, 0)])
            .cross(vecteur)
            .normalized()
            * largeur
            / 2
            for indice in range(len(points))
        ]
        debut = [position - perpendiculaire for position, perpendiculaire in zip(points, offs)]
        fin = [position + perpendiculaire for position, perpendiculaire in zip(points, offs)]
        self.strip(debut, fin, teinte)
        if depth:
            aa = [position + vecteur * depth for position in debut]
            bb = [position + vecteur * depth for position in fin]
            self.strip(bb, aa, teinte)
            self.strip(aa, debut, teinte)
            self.strip(fin, bb, teinte)

    def aplat(self, x1, x2, y1, y2, z, couleur):
        self.face([(x1, y1, z), (x2, y1, z), (x2, y2, z), (x1, y2, z)], couleur)

    def grid(self, x1, x2, y1, y2, altitude, colonnes, lignes, teinte, var=0):
        for indice in range(colonnes):
            for rang in range(lignes):
                self.face(
                    [
                        (
                            x1 + (x2 - x1) * (indice + debut) / colonnes,
                            y1 + (y2 - y1) * (rang + fin) / lignes,
                            altitude,
                        )
                        for debut, fin in [(0, 0), (1, 0), (1, 1), (0, 1)]
                    ],
                    tone(teinte, 1 + random.uniform(-var, var)),
                )

    def put(self, name, mat="decor", coll=True, parent=None):
        low, hi = [
            Vector([extreme(debut) for debut in zip(*self.sommets)]) for extreme in (min, max)
        ]
        centre = (low + hi) / 2
        centre.z = low.z
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(position) - centre for position in self.sommets], [], self.faces)
        mesh.materials.append(materiaux[mat])
        attr = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
        for face_locale, teinte in zip(mesh.polygons, self.teintes):
            for rang, indice in enumerate(face_locale.loop_indices):
                position = mesh.vertices[mesh.loops[indice].vertex_index].co
                color = teinte[rang] if isinstance(teinte, list) else teinte
                degrade = (
                    1
                    if mat in ("lumiere", "ciel", "vitre")
                    else 0.91 + 0.09 * position.z / max(0.01, hi.z - low.z)
                )
                attr.data[indice].color = (*lin(tone(color, degrade)), 1)
        mesh.update()
        return creer_objet(name, mesh, centre, parent, coll)
