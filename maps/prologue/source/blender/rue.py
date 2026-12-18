import bpy
import bmesh
import random
from math import copysign, cos, pi, sin, tau
from mathutils import Matrix, Vector
from atelier import (
    ACIER,
    ARDOISE,
    BEURRE,
    BOIS,
    CREME,
    FONTE,
    LAVANDE,
    OCRE,
    Piece,
    SAUGE,
    TERRE_CUITE,
    ZINC,
    copie_liee,
    mix,
    tone,
    xz,
    yz,
    zone,
)

collection_active = zone("05 • Rue et bouche")


def pavage():
    # Le calepinage porte directement les collisions. Les joints transversaux
    # sont des bandes de la même surface, à la cote exacte du sol.
    hasard = random.Random(968)
    rose = mix(CREME, TERRE_CUITE, 0.17)
    gris = mix(LAVANDE, ARDOISE, 0.16)
    for bas, haut, nombre, altitude in [
        (-18.325, -13.625, 10, -0.14),
        (-13.375, -8.5, 9, 0),
        (-8.5, -7.6, 2, 0),
        (-7.6, -3.5, 7, 0),
    ]:
        nappe = Piece()
        pas = (haut - bas) / nombre
        for rang in range(nombre):
            if rang and rang % 4 == 0:
                nappe.put("Pavage à joints décalés", "coque")
                nappe = Piece()
            debut = bas + rang * pas
            fin = debut + pas
            bandes = [(21, 46)]
            if debut < -7.6 and fin > -13:
                bandes = [(21, 29.3), (31.7, 46)]
            if rang == 0 and bas == -13.375:
                nappe.aplat(29.3, 31.7, -13.375, -13, 0, gris)
            for gauche, droite in bandes:
                nappe.aplat(gauche, droite, debut, debut + 0.024, altitude, gris)
                largeur = (droite - gauche) / round((droite - gauche) / 0.57)
                position = gauche
                while position < droite - 0.001:
                    suivant = min(
                        droite, position + largeur * (0.5 if position == gauche and rang % 2 else 1)
                    )
                    part = (
                        hasard.uniform(0.43, 0.88) if altitude < 0 else hasard.uniform(0.16, 0.58)
                    )
                    couleur = tone(mix(rose, gris, part), hasard.uniform(0.91, 1.08))
                    if altitude == 0 and 24 <= position < 36:
                        nappe.aplat(position, position + 0.024, debut + 0.024, fin, altitude, gris)
                        position += 0.024
                    nappe.grid(
                        position,
                        suivant,
                        debut + 0.024,
                        fin,
                        altitude,
                        1,
                        1,
                        couleur,
                    )
                    position = suivant
        nappe.put("Pavage à joints décalés", "coque")


def raccord():
    # Le calepinage devient plus large après le palier.
    bande = Piece()
    for debut, fin, colonnes in [(46, 51, 4), (51, 58, 3), (58, 68, 2), (68, 80, 2)]:
        largeur = (fin - debut) / colonnes
        for bas, haut, altitude, teinte in [
            (-18.325, -13.625, -0.14, mix(ZINC, CREME, 0.35)),
            (-13.375, -4, 0, mix(BEURRE, LAVANDE, 0.46)),
        ]:
            lignes = max(1, round((haut - bas) / largeur))
            profondeur = (haut - bas) / lignes
            for indice in range(colonnes):
                for rang in range(lignes):
                    gauche = debut + indice * largeur
                    bord = bas + rang * profondeur
                    bande.grid(
                        gauche,
                        gauche + largeur,
                        bord,
                        bord + profondeur,
                        altitude,
                        1,
                        1,
                        teinte,
                        0.096,
                    )
    bande.put("Dalles au-delà du palier", "coque")


def boulevard():
    sol = Piece()
    # Le trottoir s'arrête aux chants des bordures. La trémie est
    # ménagée directement dans le pavage, entre x = 29,3 et 31,7.
    couleur = mix(BEURRE, LAVANDE, 0.45)
    sol.grid(-40, 21, -13.375, 10.875, 0, 8, 3, couleur, 0.049)
    random.random()  # Garder la séquence des teintes après retrait des sous-couches.
    sol.grid(46, 80, -4, 10.875, 0, 4, 2, couleur, 0.049)
    sol.grid(21, 46, -3.5, 10.875, 0, 4, 2, couleur, 0.049)
    for _ in range(4):
        random.random()
    pavage()
    raccord()
    sol.put("Trottoir central", "coque")
    for bord, fin in [(-13.5, -18.45), (11, 18)]:
        chaussee = Piece()
        # Resserrer la grille de couleur dans la portion vue du palier.
        if bord < 0:
            etat = random.getstate()
            bande = Piece()
            bande.grid(-40, 21, bord, fin, -0.14, 8, 2, mix(ZINC, CREME, 0.3), 0.084)
            bande.put("Chaussée sud", "coque")
            random.setstate(etat)
        else:
            chaussee.grid(-40, 80, bord, fin, -0.14, 12, 2, mix(ZINC, CREME, 0.28), 0.08)
        chaussee.grid(-40, 80, fin + copysign(0.125, fin), copysign(21, fin), 0, 12, 1, mix(CREME, LAVANDE, 0.31), 0.047)
        for cote in [bord, fin]:
            chaussee.box(20.09, cote, -0.14, 119.82, 0.25, 0.155, CREME, omit=("-z", "-x", "+x"))
        chaussee.put("Pavés et bordures", "coque")
    mur = Piece()
    mur.box(-40.25, 0, -12, 0.5, 152, 12, BEURRE, omit=("-z", "+z"))
    # Parement à lits décalés et couvertine en saillie côté faubourg.
    for niveau in range(13):
        bas = -12 + niveau * 0.92
        teinte = mix(CREME, OCRE, (niveau * 3 % 5) * 0.06)
        mur.face(yz([(-76, bas), (76, bas), (76, bas + 0.88), (-76, bas + 0.88)], -40.6), teinte)
    mur.box(-40.25, 0, -0.23, 0.86, 152, 0.32, CREME, omit=("-y", "+y", "-z"))
    mur.box(-40.31, 0, 0.09, 0.45, 42, 0.34, BEURRE, omit=("-z",))
    mur.beam((-40.45, -21, 0.57), (-40.45, 21, 0.57), 0.12, FONTE)
    mur.beam((-40.45, -21, 1.22), (-40.45, 21, 1.22), 0.13, FONTE)
    for position in range(-20, 21, 2):
        mur.face(
            yz(
                [
                    (position, 0.4),
                    (position + 0.098, 0.4),
                    (position + 0.098, 1.22),
                    (position, 1.22),
                ],
                -40.45,
            ),
            FONTE,
        )
    mur.put("Soutènement", "coque")


boulevard()


def reserve_passage():
    facade = Piece()
    centre = 31
    cintre = [
        (centre + 4 * cos(indice * pi / 16), 4.6 + 4 * sin(indice * pi / 16))
        for indice in range(17)
    ]
    contour = [(35, 0)] + cintre + [(27, 0)]
    facade.strip(xz(contour, -21), xz(contour, -21.3), BEURRE)
    facade.face(xz(contour, -21.3), mix(CREME, LAVANDE, 0.23))
    facade.strip(xz(cintre, -21), xz([(largeur, 10.1) for largeur, hauteur in cintre], -21), CREME)
    for position in (26, 36):
        facade.panel(position, -21, 0, 2, 10.1, CREME, True)
        facade.box(position, -26.1, 0, 1.82, 10, 10.09, CREME, omit=("+z",))
    facade.grid(25, 37, -31, -21, 10.1, 1, 1, CREME)
    facade.panel(31, -31, 0, 12, 10.1, CREME)
    facade.path(xz(contour, -20.91), 0.245, BEURRE, 0.09)
    facade.put("emplacement_passage", "coque")


reserve_passage()


def bouche():
    avant = set(collection_active.objects)
    ferronnerie = Piece()
    pierre = mix(CREME, OCRE, 0.48)
    for indice in range(12):
        abscisse = 34 - indice * 0.3
        altitude = -indice * 0.2
        ferronnerie.strip(
            [(abscisse, ordonnee, altitude) for ordonnee in [-8, -5.6]],
            [(abscisse, ordonnee, altitude - 0.2) for ordonnee in [-8, -5.6]],
            mix(pierre, TERRE_CUITE, 0.23),
        )
        ferronnerie.grid(abscisse - 0.234, abscisse, -8, -5.6, altitude - 0.2, 1, 1, BEURRE)
        ferronnerie.grid(abscisse - 0.3, abscisse - 0.234, -8, -5.6,
                         altitude - 0.2, 1, 1, mix(BOIS, OCRE, 0.28))
    ferronnerie.grid(28.6, 30.4, -8, -5.6, -2.4, 1, 1, BEURRE)
    for ordonnee in [-8.11, -5.49]:
        ferronnerie.box(31.3, ordonnee, -2.4, 5.4, 0.22, 2.64, pierre, omit=("-x",))
        axe = ordonnee + (0.24 if ordonnee < -6 else -0.24)
        ferronnerie.beam((34, axe, 1.01), (30.4, axe, -1.39), 0.072, FONTE)
    ferronnerie.box(28.48, -6.8, -2.4, 0.24, 2.84, 2.65, CREME, omit=("+x",))
    ferronnerie.face(yz([(-8, -2.4), (-5.6, -2.4), (-5.6, 0), (-8, 0)], 28.72), ARDOISE)
    for indice in range(12):
        ferronnerie.beam(
            (28.83, -7.88 + 0.196 * indice, -2.4), (28.83, -7.88 + 0.196 * indice, 0.05), 0.06, FONTE
        )
    ferronnerie.beam((28.97, -8, -1.44), (28.97, -5.6, -1.44), 0.07, SAUGE)
    ferronnerie.put("Accès souterrain et grille", "coque")
    ferronnerie = Piece()
    ornements = Piece()
    lampions = Piece()

    # Feuilles en éventail sur les trois côtés
    def floral(abscisse, ordonnee, dx, dy, nombre):
        def pt(indice, hauteur):
            return (abscisse + indice * dx / nombre, ordonnee + indice * dy / nombre, hauteur)

        for altitude in [0.445, 1.09]:
            ferronnerie.beam(pt(0.06, altitude), pt(nombre - 0.06, altitude), 0.13, FONTE, 0.075)
        for indice in range(nombre):
            if indice % 2:
                ferronnerie.face([pt(indice + delta, h) for delta, h in
                                  [(-0.025, 0.25), (0.025, 0.25), (0.025, 1.09), (-0.025, 1.09)]], FONTE)
            for orientation in [-1, 1]:

                def leaf(horizontal, sommet):
                    return pt(indice + 0.5 + orientation * horizontal, sommet)

                ornements.path(
                    [leaf(0.03, 0.29), leaf(0.065, 0.69), leaf(0.225, 0.89), leaf(0.44, 1.04)],
                    0.071,
                    FONTE,
                )
                ornements.face(
                    [leaf(0.1, 0.41), leaf(0.23, 0.72), leaf(0.36, 0.79), leaf(0.31, 0.59)], OCRE
                )
            ornements.face(
                [
                    pt(indice + 0.5, 0.67),
                    pt(indice + 0.39, 0.95),
                    pt(indice + 0.5, 1.08),
                    pt(indice + 0.61, 0.95),
                ],
                TERRE_CUITE,
            )

    floral(28.6, -8.11, 0, 2.62, 2)
    for sens in [-1, 1]:
        ordonnee = -6.8 + sens * 1.31
        floral(28.6, ordonnee, 5.4, 0, 4)
        for abscisse in [28.6, 31.3, 34]:
            ferronnerie.box(abscisse, ordonnee, 0, 0.34, 0.34, 0.34, BEURRE, omit=("-z",))
            ferronnerie.post(abscisse, ordonnee, 0.34, 0.128, 0.86, FONTE, 6, 0.067, False)
            if abscisse != 34:
                ornements.post(abscisse, ordonnee, 1.2, 0.094, 0.1, OCRE, 6, 0.03, False)
        ferronnerie.post(34, ordonnee, 0.34, 0.168, 1.23, FONTE, 8, 0.068, False)

        def vine(profil, x=33.93):
            return yz(
                [(-6.8 + sens * horizontal, altitude) for horizontal, altitude in profil], x
            )

        ferronnerie.path(
            vine(
                [
                    (1.31, 0.88),
                    (1.3, 2.02),
                    (1.32, 2.97),
                    (1.38, 3.54),
                    (1.53, 3.8),
                    (1.76, 3.91),
                    (1.94, 3.86),
                    (2.03, 3.68),
                    (1.94, 3.53),
                ]
            ),
            0.096,
            FONTE,
            0.14,
        )
        ornements.path(
            vine([(1.31, 1.79), (1.23, 2.28), (1, 2.53), (0.71, 2.62), (0.53, 2.57)], 33.86),
            0.072,
            SAUGE,
        )
        ornements.path(vine([(1.3, 2.55), (1.46, 2.94), (1.72, 3.08)], 33.79), 0.072, FONTE)
        ornements.face(
            vine([(0.58, 2.61), (0.89, 2.85), (1.15, 2.81), (1.3, 2.52), (1, 2.61)], 34.14), TERRE_CUITE
        )
        centre_lampe = -6.8 + sens * 1.94
        ornements.post(34, centre_lampe, 3.38, 0.29, 0.145, TERRE_CUITE, 8, 0.093, False)
        ornements.post(34, centre_lampe, 3.36, 0.322, 0.064, OCRE, 8, caps=False)
        ornements.post(34, centre_lampe, 2.88, 0.059, 0.111, BOIS, 8, 0.155)
        lampions.post(34, centre_lampe, 2.99, 0.138, 0.37, mix(CREME, OCRE, 0.66), 8, 0.247, False)
        for orientation in range(4):
            horizontal = cos(orientation * pi / 2)
            sommet = sin(orientation * pi / 2)
            ornements.beam(
                (34 + 0.14 * horizontal, centre_lampe + 0.14 * sommet, 2.99),
                (34 + 0.25 * horizontal, centre_lampe + 0.25 * sommet, 3.36),
                0.075,
                BOIS,
            )

    def arc(altitude, destination, x=34):
        return yz(
            [
                (-6.8 + 1.3 * indice / 6, altitude - destination * (indice / 6) ** 2)
                for indice in range(-6, 7)
            ],
            x,
        )

    # Les arcs se rejoignent aux pointes. Un triangle ferme chaque extrémité.
    haut, milieu, bas = arc(3.21, 0.69), arc(3.11, 0.59), arc(2.77, 0.25)
    for dessus, dessous, couleur in [(haut, milieu, TERRE_CUITE), (milieu, bas, BEURRE)]:
        ornements.face([dessus[0], dessus[1], dessous[1]], couleur)
        ornements.strip(dessus[1:-1], dessous[1:-1], couleur)
        ornements.face([dessus[-2], dessus[-1], dessous[-2]], couleur)
    for altitude, destination in [(3.21, 0.69), (2.77, 0.25)]:
        ornements.path(arc(altitude, destination, 34.21 if altitude > 3 else 34.28), 0.082, FONTE)
    for sens in [-1, 1]:
        ornements.path(
            yz(
                [
                    (-6.8 + sens * ordonnee, altitude)
                    for ordonnee, altitude in [(0.65, 2.7), (0.72, 2.94), (0.85, 3.05)]
                ],
                34.08,
            ),
            0.064,
            TERRE_CUITE,
        )
    ferronnerie.put("Édicule • hampes et balustrades")
    ornements.put("Édicule • palmettes et cartouche", "decor", False)
    lampions.put("Édicule • lanternes", "lumiere", False)

    # Le dessin local descend vers -X. Le quart de tour oriente les marches vers la rue.
    rotation = Matrix.Rotation(pi / 2, 3, "Z")
    for piece in set(collection_active.objects) - avant:
        piece.location = Vector((30.5, -7.6, 0)) + rotation @ (
            piece.location - Vector((34, -6.8, 0))
        )
        piece.rotation_euler.z = pi / 2


bouche()


def platane(teinte):
    bois = Piece()
    feuilles = Piece()
    bois.post(0, 0, 0, 0.132, 2.77, BOIS, 5, 0.078, False)
    for direction in [-1, 1]:
        bois.beam((0.05 * direction, 0.02 * direction, 1.63), (0.68 * direction, 0.27 * direction, 3.02), 0.113, BOIS)
    # Grille en relief, avec les cinq fentes prises dans la surface.
    bas = -0.48
    for ligne in range(5):
        bord = -0.42 + ligne * 0.19
        bois.aplat(-0.48, 0.48, bas, bord, 0.095, ACIER)
        bois.grid(-0.48, 0.48, bord, bord + 0.07, 0.095, 1, 1, ZINC)
        bas = bord + 0.07
    bois.grid(-0.48, 0.48, bas, 0.48, 0.095, 1, 1, ACIER)
    for centre, rayon in [
        ((-0.67, 0.22, 3.21), 1.02),
        ((0.69, 0.13, 3.35), 1.12),
        ((0.05, -0.55, 3.29), 0.91),
        ((-0.13, 0.06, 4.24), 1.16),
    ]:
        volume = bmesh.new()
        bmesh.ops.create_icosphere(volume, subdivisions=1, radius=rayon)
        for sommet in volume.verts:
            sommet.co = Vector(centre) + sommet.co * random.uniform(0.9, 1.12)
        for face in volume.faces:
            feuilles.face(
                [tuple(sommet.co) for sommet in face.verts],
                tone(teinte, random.uniform(0.89, 1.07)),
            )
        volume.free()
    return bois.put("Platane et grille"), feuilles.put("Bouquets de feuilles", "decor", False)


arbres = [platane(SAUGE), platane(mix(OCRE, TERRE_CUITE, 0.21))]


def allee(positions, collision):
    for indice, point in enumerate(positions):
        angle = random.random() * tau
        echelle = random.uniform(0.9, 1.11)
        for original in arbres[indice % 2]:
            copie = copie_liee(original, point, angle, scale=(echelle, echelle, echelle))
            if not collision:
                copie["collider"] = "none"


allee(
    [(position, -19.43, 0) for position in (-22, -4, 12, 21, 48, 57, 71)]
    + [(position, 17, 0) for position in (-20, 11, 36, 60)]
    + [(position, -12.4, 0) for position in (-13, 5, 51, 65)],
    True,
)


def mobilier():
    lamp = Piece()
    lampions = Piece()
    lamp.post(0, 0, 0, 0.194, 0.61, ARDOISE, 6, 0.123, False)
    lamp.post(0, 0, 0.61, 0.081, 2.76, ARDOISE, 6, 0.055, False)
    lamp.post(0, 0, 3.37, 0.103, 0.167, ARDOISE, 6, 0.22, False)
    lampions.post(0, 0, 3.537, 0.163, 0.49, BEURRE, 6, 0.261, False)
    lamp.post(0, 0, 4.027, 0.357, 0.235, ACIER, 6, 0.042, False)
    for objet in [lamp.put("Réverbère"), lampions.put("Opaline", "lumiere", False)]:
        for ordonnee in [-12.74, 10.4]:
            for abscisse in [-20, 2, 20, 47, 63]:
                copie_liee(objet, (abscisse, ordonnee, 0))
    for objet in [collection_active.objects["Réverbère"], collection_active.objects["Opaline"]]:
        bpy.data.objects.remove(objet, do_unlink=True)
    ferronnerie = Piece()
    for ordonnee in [-13.16, 10.72]:
        for abscisse in range(-36, 80, 8):
            ferronnerie.beam(
                (abscisse, ordonnee, 0), (abscisse, ordonnee, 0.84), 0.094, ARDOISE
            )
    ferronnerie.put("Potelets")


mobilier()
