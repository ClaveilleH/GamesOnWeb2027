"""Contrôles du Prologue dans Blender, en mètres et coordonnées monde.

Le build vérifie les passages, les distances et les recouvrements.
Pour contrôler aussi un export après optimisation :
blender -b --factory-startup --python-exit-code 1 -P maps/prologue/source/blender/mesures.py -- public/models/maps/prologue.glb
"""

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def bvh(selection):
    verts = []
    faces = []
    for objet in selection:
        if objet.type != "MESH" or objet.get("collider") != "mesh":
            continue
        nombre = len(verts)
        verts.extend(objet.matrix_world @ direction.co for direction in objet.data.vertices)
        faces.extend(
            [nombre + indice for indice in face_test.vertices] for face_test in objet.data.polygons
        )
    return BVHTree.FromPolygons(verts, faces)


def dist(tree, point, axis, sign=1):
    direction = Vector((0, 0, 0))
    direction[axis] = sign
    return tree.ray_cast(point, direction)[3] or 999


def width(tree, sonde, axis):
    return dist(tree, sonde, axis) + dist(tree, sonde, axis, -1)


def check(label, value, low, high=1000):
    print(f"MESURE {label} : {value:.3f} m")
    assert low - 0.0001 <= value <= high + 0.0001, label


def escalier(world, abscisse, ordonnee, altitude, sign, nombre, vers_rue=False):
    free = []
    heights = []
    for indice in range(nombre):
        xx = abscisse + sign * (indice + 0.5) * 0.30
        for dy in (-0.77, 0, 0.77):
            expect = altitude - 0.2 * (1 + indice)
            sonde = (
                (ordonnee + dy, xx, expect + 0.1) if vers_rue else (xx, ordonnee + dy, expect + 0.1)
            )
            hauteur = sonde[2] - dist(world, sonde, 2, -1)
            assert abs(hauteur - expect) < 0.001, (sonde, hauteur, expect)
            heights.append(hauteur)
            free.append(dist(world, sonde, 2) + 0.1)
    check("Dernière marche", heights[-1], altitude - 0.2 * nombre, altitude - 0.2 * nombre)
    if min(free) > 900:
        print("MESURE à ciel ouvert")
    else:
        check("Hauteur libre minimale", min(free), 2.3)
    print(f"MESURE {nombre} girons sondés à 3 points, pas de 0,30 m et dénivelé de 0,20 m")


def parcours(scene):
    rail = bvh([objet for objet in scene.objects if objet.users_collection[0].name.startswith("01")])
    world = bvh(scene.objects)
    check("Largeur caisse", width(rail, (13.65, -1.7, 8.205), 1), 2.9)
    check(
        "Couloir",
        min(
            width(rail, (abscisse, -1.7, hauteur), 1)
            for abscisse in (12.1, 13.2, 14.4)
            for hauteur in (6.4, 6.449, 6.53, 6.82)
        ),
        1.2,
        1.53,
    )
    check("Plafond allée", dist(rail, (13.65, -1.7, 6.05), 2) + 0.05, 2.45)
    for abscisse in [10.5, 16.8, 23.2, 29.5]:
        check(
            "Porte largeur",
            min(width(rail, (abscisse, -3.212, altitude), 0) for altitude in [6.15, 7.31, 8]),
            1.3,
            1.52,
        )
        check("Porte hauteur", width(rail, (abscisse, -3.212, 7), 2), 2.15, 2.31)
        check("Lacune latérale", width(world, (abscisse, -3.275, 5.85), 1), 0, 0.1)
        check(
            "Seuil",
            abs(dist(world, (abscisse, -3.2, 6.5), 2, -1) - dist(world, (abscisse, -3.34, 6.5), 2, -1)),
            0,
            0.23,
        )


    escalier(world, 40, -5.51, 6, 1, 15)
    escalier(world, 44.5, -7.67, 3, -1, 15)
    escalier(world, -7.6, 30.5, 0, -1, 12, True)
    check("Largeur volée", width(world, (42.25, -5.51, 5.46), 1), 1.6, 2)
    check("Largeur trémie", width(world, (30.5, -11.7, -1.7), 0), 2.39, 2.41)
    check("Profondeur palier devant grille", dist(world, (30.5, -12.5, 0.1), 2, -1) - 0.1, 2.4, 2.4)
    for abscisse in (27.5, 28, 30):
        check("Sous tablier", dist(world, (abscisse, 0, 0.1), 2) + 0.1, 4.5, 4.8)


def candidats(bas, haut, indices):
    """Sous-boîtes avec recouvrement pour ne perdre aucune paire en bordure."""
    if len(indices) > 160:
        centres = bas[indices] + haut[indices]
        axe = np.ptp(centres, axis=0).argmax()
        milieu = np.median(centres[:, axe]) / 2
        gauche = indices[bas[indices, axe] <= milieu]
        droite = indices[haut[indices, axe] >= milieu]
        if max(len(gauche), len(droite)) < 0.95 * len(indices):
            yield from candidats(bas, haut, gauche)
            yield from candidats(bas, haut, droite)
            return
    a, b = bas[indices].T, haut[indices].T
    masque = (a[0, :, None] <= b[0]) & (a[1, :, None] <= b[1]) & (a[2, :, None] <= b[2])
    i, j = np.triu(masque & masque.T, 1).nonzero()
    yield np.stack((indices[i], indices[j]), axis=1)


def recouvrements(scene):
    """Test sur les triangles Blender, comptage par paire de polygones et par instance."""
    faces, triangles, sources = [], [], []
    for objet in scene.objects:
        if objet.type != "MESH":
            continue
        mesh = objet.data
        points = np.array([v.co[:] for v in mesh.vertices])
        matrice = np.array(objet.matrix_world)
        points = points @ matrice[:3, :3].T + matrice[:3, 3]
        triangles.append(points[[t.vertices[:] for t in mesh.loop_triangles]])
        sources.extend(len(faces) + t.polygon_index for t in mesh.loop_triangles)
        faces.extend((objet, f.index) for f in mesh.polygons)

    pts = np.concatenate(triangles)
    normales = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
    normales /= np.maximum(1e-14, np.linalg.norm(normales, axis=1, keepdims=True))
    seuil = 0.05
    # Marge d'arrondi des coordonnées Blender (float32), en mètres.
    epsilon = 0.00003
    paires = candidats(pts.min(axis=1) - seuil / 2, pts.max(axis=1) + seuil / 2, np.arange(len(pts)))
    i, j = np.unique(np.concatenate(list(paires)), axis=0).T
    # Deux sens de normale, tolérance angulaire de 0,001 radian.
    paralleles = np.abs((normales[i] * normales[j]).sum(axis=1)) > 1 - 5e-7
    i, j = i[paralleles], j[paralleles]
    n = normales[i]
    distance = np.abs(((pts[j, 0] - pts[i, 0]) * n).sum(axis=1))
    proches = distance < seuil - epsilon
    i, j, n = i[proches], j[proches], n[proches]
    # Théorème des axes séparateurs dans le plan normal à n. Les six
    # projections doivent avoir une longueur commune (un bord ne suffit pas).
    a, b = pts[i], pts[j]
    commun = np.ones(len(i), dtype=bool)
    for tri in (a, b):
        for k in range(3):
            axe = np.cross(n, tri[:, k] - tri[:, k - 1])
            u, v = (t @ axe[:, :, None] for t in (a, b))
            largeur = np.minimum(u.max(axis=1), v.max(axis=1)) - np.maximum(u.min(axis=1), v.min(axis=1))
            commun &= largeur[:, 0] > epsilon * np.linalg.norm(axe, axis=1)
    return {
        (faces[sources[x]], faces[sources[y]])
        for x, y in zip(i[commun], j[commun])
        if sources[x] != sources[y]
    }


def verifier_faces(scene):
    conflits = recouvrements(scene)
    print("PAIRES à moins de 5 cm", len(conflits), flush=True)
    if conflits:
        def description(face):
            o, i = face
            pts = [o.matrix_world @ o.data.vertices[v].co for v in o.data.polygons[i].vertices]
            return o.name + "/" + str(i) + " " + " ".join(f"{min(x):.4f}..{max(x):.4f}" for x in zip(*pts))
        for f, g in sorted(conflits, key=lambda p: (p[0][0].name, p[0][1], p[1][0].name, p[1][1])):
            print("PAIR", description(f), "|", description(g))
        raise ValueError(f"{len(conflits)} paires à moins de 5 cm")


def portee(scene):
    # Tout le parcours est inclus dans ce pavé, depuis le fond de la trémie
    # jusqu'au-dessus du quai. Le maximum d'une distance est atteint à un coin.
    from itertools import product

    coins = [Vector(p) for p in product((-40, 80), (-21, 21), (-2.4, 10))]
    station = Vector((20, 0, 7.5))
    for nom, voute in (("Voûte", True), ("Plans lointains", False)):
        points = [o.matrix_world @ v.co for o in scene.objects
                  if o.type == "MESH" and o.users_collection[0].name.startswith("08")
                  and o.name.startswith("Voûte") == voute for v in o.data.vertices]
        rayon = max((p - station).length for p in points)
        distance = max((p - coin).length for p in points for coin in coins)
        print(f"{nom} : rayon station {rayon:.3f} m, parcours {distance:.3f} m")
        assert distance < 450, nom


if __name__ == "__main__":
    import sys
    from pathlib import Path

    fichier = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(fichier))
    bpy.context.view_layer.update()
    verifier_faces(bpy.context.scene)
else:
    from atelier import scene

    bpy.context.view_layer.update()
    parcours(scene)
    verifier_faces(scene)
    portee(scene)
