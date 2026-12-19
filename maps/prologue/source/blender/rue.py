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
    plaque,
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
        (-18.325, -13.625, 10, -0.15),
        (-13.375, -8.5, 9, 0),
        (-8.5, -7.6, 2, 0),
        (-7.6, -3.5, 7, 0),
    ]:
        nappe = Piece()
        pas = (haut - bas) / nombre
        for rang in range(nombre):
            if rang and rang % 3 == 0:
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
                    if altitude == 0 and 24 <= position < 41:
                        nappe.aplat(position, position + 0.024, debut + 0.024, fin, altitude, gris)
                        position += 0.024
                    # Une frise dans le dallage relie le giron bas au parvis.
                    if bas == -7.6 and rang == 0 and 29.3 <= position < 40:
                        couleur = mix(BEURRE, OCRE, 0.41 if position < 32 else 0.22)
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
            (-18.325, -13.625, -0.15, mix(ZINC, CREME, 0.35)),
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
    sol.grid(-40, 15, -13.375, 10.875, 0, 8, 3, couleur, 0.049)
    sol.grid(15, 21, -13.375, 0, 0, 5, 11, couleur, 0.071)
    sol.grid(15, 21, 0, 10.875, 0, 2, 2, couleur, 0.066)
    random.random()  # Garder la séquence des teintes après retrait des sous-couches.
    sol.grid(46, 80, -4, 10.875, 0, 4, 2, couleur, 0.049)
    sol.grid(21, 46, -3.5, 0, 0, 20, 3, couleur, 0.077)
    sol.grid(21, 46, 0, 10.875, 0, 4, 2, couleur, 0.049)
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
            bande.grid(-40, 21, fin + 0.125, bord - 0.125, -0.15, 8, 2, mix(ZINC, CREME, 0.3), 0.084)
            bande.put("Chaussée sud", "coque")
            random.setstate(etat)
        else:
            chaussee.grid(-40, 80, bord + 0.125, fin - 0.125, -0.15, 12, 2, mix(ZINC, CREME, 0.28), 0.08)
        y1, y2 = sorted((fin + copysign(0.125, fin), copysign(21, fin)))
        chaussee.grid(-40, 80, y1, y2, 0, 12, 1, mix(CREME, LAVANDE, 0.31), 0.047)
        # Une seule peau continue depuis le trottoir jusqu'au caniveau.
        for cote, sens in [(bord, copysign(1, bord)), (fin, -copysign(1, fin))]:
            profil = [(cote - 0.125 * sens, 0), (cote + 0.09 * sens, 0),
                      (cote + 0.125 * sens, -0.035), (cote + 0.125 * sens, -0.15)]
            joints = [-40, 0, 10, 15, *range(20, 52), 55, 60, 70, 80]
            if sens > 0:
                profil.reverse()
            if cote > 0:
                joints = range(-40, 81, 10)
            elif cote < -18:
                joints = range(-40, 81, 4)
            for i, (x1, x2) in enumerate(zip(joints, joints[1:])):
                ton = mix(CREME, ZINC, (i * 3 % 5) * 0.066)
                chaussee.strip(yz(profil, x1), yz(profil, x2 - 0.027), ton)
                chaussee.strip(yz(profil, x2 - 0.027), yz(profil, x2), ACIER)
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
    # L'entrée de la galerie reste condamnée par ses doubles portes.
    facade, croisillons, pierre = Piece(), Piece(), Piece()
    fer = mix(ARDOISE, FONTE, 0.33)

    def courbe(r):
        return [(31 + r * cos(i * pi / 20), 4.6 + r * sin(i * pi / 20)) for i in range(21)]

    cintre = courbe(4)
    contour = [(35, 0)] + cintre + [(27, 0)]
    facade.strip(xz(contour, -21), xz(contour, -21.64), BEURRE)
    facade.face(xz(cintre, -21.64), mix(LAVANDE, ARDOISE, 0.48))
    facade.strip(xz(cintre, -21), xz([(x, 10.1) for x, z in cintre], -21), CREME)
    for position in (26, 36):
        facade.panel(position, -21, 0, 2, 10.1, CREME, True)
        for z, h, largeur, relief, ton in [
            (0, 0.67, 1.57, 0.51, BEURRE), (0.67, 3.58, 1.21, 0.34, CREME),
            (4.25, 0.35, 1.58, 0.57, BEURRE),
        ]:
            pierre.box(position, -21 + relief / 2, z, largeur, relief, h, ton,
                       omit=("-z", "-y"))
        for i in range(5):
            pierre.panel(position, -20.57, 1.04 + 0.66 * i, 1.21, 0.073, mix(ZINC, CREME), True)

    # La rue se termine au nu des piédroits. Le sol de la niche prend le relais.
    facade.aplat(27, 35, -21.64, -21, 0, ACIER)
    facade.panel(31, -32, 0, 12, 10.1, CREME)
    facade.strip(yz([(-21, 10.1), (-22.1, 12.22), (-30.9, 12.22), (-32, 10.1)], 25),
                 yz([(-21, 10.1), (-22.1, 12.22), (-30.9, 12.22), (-32, 10.1)], 37), ZINC)
    for x in range(26, 37, 2):
        pierre.beam((x, -20.95, 10.1), (x, -22.08, 12.32), 0.105, ACIER)
    pierre.box(31, -20.73, 9.79, 12, 0.54, 0.39, BEURRE, omit=("-y",))
    pierre.box(31, -20.86, 9.28, 12, 0.28, 0.21, CREME, omit=("-y",))
    for i in range(19):
        pierre.box(25.6 + 0.6 * i, -20.82, 9.49, 0.27, 0.36, 0.30,
                   mix(CREME, OCRE, 0.27), omit=("-y", "-z", "+z"))
    # Voussoirs biseautés et clef de voûte.
    for i in range(20):
        def arc(r, y):
            return xz(courbe(r)[i:i+2], y)

        pierre.strip(arc(4, -21), arc(4.09, -20.61), BEURRE)
        pierre.strip(arc(4.09, -20.61), arc(4.53, -20.61),
                     mix(CREME, OCRE, 0.13 if i % 2 else 0.26))
        pierre.strip(arc(4.53, -20.61), arc(4.66, -21), CREME)
    pierre.solid(xz([(30.72, 8.29), (31.28, 8.29), (31.51, 9.18), (30.49, 9.18)], -20.45),
                 xz([(30.72, 8.29), (31.28, 8.29), (31.51, 9.18), (30.49, 9.18)], -20.81), BEURRE)
    pierre.rivet((31, -20.45, 8.82), (0, 1, 0), 0.23)

    for r in (1.12, 3.39, 3.87):
        croisillons.path(xz(courbe(r), -21.44), 0.123, fer, 0.12)
    for i in range(1, 20):
        axe = [(31 + r * cos(i * pi / 20), 4.6 + r * sin(i * pi / 20)) for r in (1.11, 4)]
        croisillons.path(xz(axe, -21.51), 0.087, FONTE, 0.13)
    croisillons.panel(31, -21.18, 4.47, 8, 0.26, fer, True)
    for i in range(8):
        x = 27.5 + i
        facade.panel(x, -21.64, 0, 1, 4.6, fer, True)
        croisillons.panel(x, -21.53, 0.25, 0.8, 0.94, BOIS, True)
        croisillons.panel(x, -21.53, 1.35, 0.8, 2.98, mix(ZINC, OCRE, 0.27 + 0.1 * (i % 3)), True)
        for z in (2.79, 3.93):
            croisillons.panel(x, -21.45, z, 0.83, 0.086, fer, True)
        if i in (3, 4):
            croisillons.rivet((x + (3.5 - i) * 0.69, -21.53, 1.05), (0, 1, 0), 0.11)
    facade.put("emplacement_passage", "coque")
    pierre.put("Clef, voussoirs et corniche", "coque")
    croisillons.put("Imposte en éventail", coll=False)


reserve_passage()


def bouche():
    from atelier import LETTRES, email, rectangle_arrondi, ring

    fer = mix(ARDOISE, FONTE, 0.48)
    pierre = mix(CREME, OCRE, 0.34)
    marches, murs, grille = Piece(), Piece(), Piece()
    # Girons en trois dalles, filet d'ardoise à l'aplomb du nez ocre.
    for i in range(12):
        y, z = -7.6 - i * 0.30, -(i + 1) * 0.20
        marches.panel(30.5, y, z, 2.4, 0.14, mix(pierre, TERRE_CUITE, 0.27), True)
        marches.panel(30.5, y, z + 0.14, 2.4, 0.06, BOIS, True)
        for j in range(3):
            x = 29.3 + j * 0.8
            marches.aplat(x, x + 0.8, y - 0.21, y, z, mix(CREME, OCRE, ((j+2*i) % 4) * 0.076))
        marches.aplat(29.3, 31.7, y - 0.24, y - 0.21, z, ACIER)
        marches.aplat(29.3, 31.7, y - 0.3, y - 0.24, z, OCRE)
    marches.grid(29.3, 31.7, -13, -11.2, -2.4, 4, 3, BEURRE)
    marches.put("Descente en pierre de liais", "coque")

    # Murs carrelés, plinthe en grès et couvertine en pente douce.
    for sens in (-1, 1):
        x = 30.5 + sens * 1.2
        for rang in range(12):
            z = -2.4 + rang * 0.2
            for col in range(12):
                y = -13 + col * 0.45
                teinte = mix(CREME, LAVANDE, ((col + rang * 3) % 5) * 0.048)
                if rang in (0, 10):
                    teinte = FONTE if col % 2 else fer
                murs.face(yz([(y, z), (y + 0.45, z), (y + 0.45, z + 0.2), (y, z + 0.2)], x), teinte)
        profil = [(x + d * sens, h) for d, h in (
            (0, 0), (0, 0.18), (0.045, 0.24), (0.195, 0.24), (0.24, 0.18), (0.24, 0),
        )]
        murs.strip(xz(profil, -7.6), xz(profil, -13), pierre)
        murs.face(xz(profil, -7.6), pierre)
        murs.face(xz(profil[::-1], -13), pierre)
    murs.box(30.5, -13.12, 0, 2.88, 0.24, 0.24, pierre, omit=("-z", "+y"))
    murs.panel(30.5, -13, -2.4, 2.4, 2.64, ARDOISE, True)
    murs.put("Faïence et margelles", "coque")

    for i in range(13):
        x = 29.42 + i * 0.18
        grille.post(x, -12.846, -2.4, 0.045, 2.53, FONTE, 8, caps=False)
        for z in (-2.03, -0.44):
            grille.rivet((x, -12.680, z), (0, 1, 0), 0.047)
    for z in (-2.03, -0.44, 0.086):
        grille.beam((29.3, -12.75, z), (31.7, -12.75, z), 0.140, fer, 0.14)
    for i in range(6):
        x = 29.6 + i * 0.36
        grille.path(xz([(x - 0.14, -0.42), (x - 0.12, -0.21), (x, -0.12),
                        (x + 0.12, -0.21), (x + 0.14, -0.42)], -12.6), 0.071, SAUGE, -0.15)
    grille.put("Grille de fermeture")
    rampe = Piece()
    rampe.main_courante((29.52, -7.6, 0.97), (29.52, -11.2, -1.43))
    for i in (0, 3, 6, 9, 12):
        y = -7.6 - i * 0.3
        z = 0.97 - i * 0.2
        if not i:
            rampe.beam((29.19, y, z), (29.52, y, z), 0.084, FONTE)
        else:
            rampe.beam((29.30, y, z - 0.21), (29.52, y, z), 0.087, fer)
        if i in (0, 12):
            rampe.post(29.52, y, z - 0.096, 0.082, 0.192, OCRE, 8)
    copie_liee(rampe.put("Main courante de la trémie"), (61, 0, 0), scale=(-1, 1, 1))

    def tige(piece, chemin, ton, y=-7.6, pans=8):
        centres = [Vector((x, y, z)) for x, z, r in chemin]
        for i, centre in enumerate(centres):
            direction = (centres[min(i + 1, len(centres) - 1)] - centres[max(0, i - 1)]).normalized()
            transversal = Vector((direction.z, 0, -direction.x))
            section = [centre + u * transversal + Vector((0, v, 0))
                       for u, v in ring(0, 0, chemin[i][2], pans)]
            if i:
                piece.strip(precedente, section, ton, True)
            precedente = section

    # Une travée de fonte, reprise dix fois. Les feuilles pliées rejoignent
    # l'arc central et les deux crosses viennent se fondre dans la lisse.
    cadre, feuillage = Piece(), Piece()
    cadre.main_courante((-0.622, 0, 1.16), (0.622, 0, 1.16))
    cadre.beam((-0.608, 0, 0.411), (0.608, 0, 0.411), 0.14, fer, 0.08)
    for s in (-1, 1):
        def feuille(profil):
            return xz([(x * s, z) for x, z in profil], -0.045)

        tige(feuillage, [(s*x, z, 0.046) for x, z in
                        [(0.085, 0.41), (0.102, 0.65), (0.21, 0.85),
                         (0.4, 1.01), (0.61, 1.12)]], FONTE, 0, 7)
        tige(feuillage, [(s*x, z, 0.038) for x, z in
                        [(0.23, 0.42), (0.39, 0.58), (0.50, 0.80),
                         (0.49, 0.93), (0.4, 1.01)]], fer, 0, 7)
        for u, v, h, k, ton in [
            (0.09, 0.36, 0.42, 0.81, OCRE), (0.49, 0.65, 0.42, 0.69, SAUGE),
        ]:
            bord = feuille([(u, h), (u, h+0.14), (v, k), (v-0.02, k-0.13)])
            for i, p in enumerate(bord):
                for profondeur in (-0.086, 0.086):
                    feuillage.face([p, bord[i-1], (s*(u+v)/2, -0.045 + profondeur, (h+k)/2)],
                                   tone(ton, 0.91 if i % 2 else 1))
    feuillage.post(0, 0, 0.42, 0.045, 0.70, FONTE, 7, caps=False)
    for sens in (-1, 1):
        contour = xz([(0, 0.63), (0.117, 0.95), (0, 1.13), (-0.117, 0.95)], sens * 0.052)
        for i, p in enumerate(contour):
            feuillage.face([contour[i-1], p, (0, sens*0.126, 0.94)],
                           TERRE_CUITE if i % 2 else mix(TERRE_CUITE, OCRE, 0.4))
    for modele in (cadre.put("Lisses de la bouche"), feuillage.put("Fonte à palmettes", coll=False)):
        for x in (29.18, 31.82):
            for i in range(4):
                copie_liee(modele, (x, -8.29 - 1.38 * i, 0), pi / 2)
        for x in (29.84, 31.16):
            copie_liee(modele, (x, -13.12, 0), scale=(1.32/1.38, 1, 1))
        bpy.data.objects.remove(modele, do_unlink=True)

    borne = Piece()
    borne.pied_fonte(0, 0, 0.24, 0.185)
    for z, h, r, r2, ton in [
        (0.48, 0.57, 0.0925, 0.068, FONTE), (1.05, 0.12, 0.068, 0.118, fer),
        (1.17, 0.07, 0.118, 0.079, SAUGE), (1.24, 0.085, 0.079, 0.133, OCRE),
        (1.325, 0.12, 0.133, 0.024, TERRE_CUITE),
    ]:
        borne.post(0, 0, z, r, h, ton, 8, r2, False)
    poteau = borne.put("Bornes de fonte")
    for x in (29.18, 31.82):
        for i in (1, 2, 3, 4):
            copie_liee(poteau, (x, -7.6 - i * 1.38, 0))
    poteau.location += Vector((30.5, -13.12, 0))

    # Les deux tiges octogonales s'évasent à leur pied puis ploient
    # sous les opalines. Les contrefiches rejoignent le cartouche.
    hampe, nervures, tulipe, verre = Piece(), Piece(), Piece(), Piece()
    hampe.pied_fonte(31.82, -7.6, 0.24, 0.222)
    for z, h, r, r2, ton in [
        (0.48, 0.45, 0.111, 0.136, FONTE), (0.93, 0.12, 0.136, 0.161, fer),
        (1.05, 0.18, 0.161, 0.104, FONTE), (1.23, 0.086, 0.104, 0.127, OCRE),
        (1.316, 0.23, 0.127, 0.097, SAUGE),
    ]:
        hampe.post(31.82, -7.6, z, r, h, ton, 8, r2, False)

    tige(hampe, [(31.82, 1.546, 0.097), (31.82, 2.08, 0.082), (31.87, 2.61, 0.072),
                 (31.89, 3.18, 0.087), (31.98, 3.62, 0.085), (32.13, 3.83, 0.082),
                 (32.35, 3.91, 0.073), (32.54, 3.84, 0.069), (32.59, 3.70, 0.066),
                 (32.46, 3.59, 0.066), (32.44, 3.49, 0.082)], FONTE)
    tige(nervures, [(31.82, 1.72, 0.059), (31.77, 2.08, 0.056), (31.61, 2.34, 0.054),
                    (31.42, 2.51, 0.06), (31.19, 2.56, 0.068), (31.03, 2.49, 0.053),
                    (31.06, 2.38, 0.048), (31.14, 2.41, 0.039)], fer)
    tige(nervures, [(31.82, 2.00, 0.055), (31.98, 2.38, 0.052), (32.02, 2.74, 0.05),
                    (31.89, 3.21, 0.05)], SAUGE)
    tige(nervures, [(31.85, 2.62, 0.067), (31.72, 3.09, 0.048), (31.53, 3.33, 0.05),
                    (31.21, 3.39, 0.051), (30.91, 3.26, 0.069)], FONTE)

    for z, h, r, r2, ton in [
        (2.79, 0.12, 0.045, 0.124, fer), (2.91, 0.083, 0.124, 0.112, OCRE),
        (3.353, 0.087, 0.284, 0.301, TERRE_CUITE), (3.44, 0.11, 0.301, 0.088, fer),
    ]:
        tulipe.post(32.44, -7.6, z, r, h, ton, 10, r2, False)
    verre.post(32.44, -7.6, 2.993, 0.112, 0.16, BEURRE, 10, 0.241, False)
    verre.post(32.44, -7.6, 3.153, 0.241, 0.20, mix(OCRE, CREME, 0.36), 10, 0.284, False)
    for i in range(5):
        a = i * tau / 5
        def nervure(r, z):
            x, y = 32.44 + r*cos(a), -7.6 + r*sin(a)
            return [(x + u*cos(a) - v*sin(a), y + u*sin(a) + v*cos(a), z)
                    for u, v in ring(0, 0, 0.032, 7)]

        bas = nervure(0.124, 2.96)
        milieu = nervure(0.245, 3.15)
        haut = nervure(0.28, 3.38)
        tulipe.strip(bas, milieu, TERRE_CUITE, True)
        tulipe.strip(milieu, haut, TERRE_CUITE, True)
    for modele in (hampe.put("Hampes de la bouche"), nervures.put("Volutes de fonte", coll=False),
                   tulipe.put("Corolles", coll=False), verre.put("Opalines", "lumiere", False)):
        copie_liee(modele, (61, 0, 0), scale=(-1, 1, 1))

    enseigne = Piece()
    plaque(enseigne, "METRO", lambda u, v, d: (30.5-u, -7.50+d, 2.87+v),
           2.67, 0.73, fer, BEURRE, mix(TERRE_CUITE, ARDOISE, 0.36))
    enseigne.put("Cartouche Métro", coll=False)

    # Médaillon en potence, face aux voyageurs qui quittent le viaduc.
    medaillon = Piece()
    centre, hauteur = -8.48, 2.39
    medaillon.path(yz([(-7.6, 2.75), (-7.92, 3.025), (centre, 3.08),
                       (-8.96, 2.99), (-9.04, 2.85)], 31.77), 0.083, FONTE, 0.115)
    for y in (centre - 0.23, centre + 0.23):
        medaillon.post(31.83, y, 2.77, 0.052, 0.28, fer, 8, caps=False)
    bord = ring(centre, hauteur, 0.49, 24)
    champ = ring(centre, hauteur, 0.404, 24)
    medaillon.strip(yz(bord, 31.76), yz(bord, 31.90), fer, True)
    medaillon.face(yz(bord, 31.76), FONTE)
    medaillon.strip(yz(bord, 31.90), yz(champ, 31.98), OCRE, True)
    lettre = [(centre + (u - 2.5) * 0.083, hauteur + (v - 3.5) * 0.076)
              for u, v in LETTRES["M"][0]]
    email(medaillon, lambda y, z: (31.98, y, z), champ, [lettre], CREME, TERRE_CUITE)
    medaillon.put("Médaillon du métro", coll=False)

    # Plan sur pied à gauche des lanternes, tourné vers l'arrivée du viaduc.
    # Les rues et les îlots partagent la même peau d'émail.
    socle, tableau = Piece(), Piece()
    socle.pied_fonte(0, 0, 0, 0.308)
    socle.post(0, 0, 0.24, 0.154, 0.47, fer, 8, 0.09, False)
    socle.post(0, 0, 0.71, 0.09, 0.09, OCRE, 8, 0.12, False)
    socle.post(0, 0, 0.80, 0.12, 0.14, FONTE, 8, 0.18, False)
    for sens in (-1, 1):
        tige(socle, [(0, 0.56, 0.069), (sens*0.18, 0.76, 0.053),
                     (sens*0.39, 0.83, 0.052), (sens*0.54, 0.95, 0.061)], FONTE, 0)
    exterieur = rectangle_arrondi(0, 1.5, 1.48, 1.12, 0.16)
    champ = rectangle_arrondi(0, 1.5, 1.29, 0.94, 0.094)
    socle.strip(xz(exterieur, -0.092), xz(exterieur, 0.06), fer, True)
    socle.face(xz(exterieur, -0.092), FONTE)
    socle.strip(xz(exterieur, 0.06), xz(champ, 0.127), FONTE, True)
    plaque(tableau, "PASSY", lambda u, v, d: (-u, d, 2.31 + v), 1.04, 0.39,
           fer, ARDOISE, CREME)
    for x in (-0.37, 0.37):
        socle.post(x, 0, 2.06, 0.067, 0.061, OCRE, 8, caps=False)
    for x in (-0.62, 0.62):
        tableau.rivet((x, 0.09, 2.00), (0, 1, 0), 0.055)

    # Sur la carte le milieu du boulevard est réservé à la ligne aérienne.
    def sur_plan(x, z):
        return (x, 0.127, z)

    # Les traverses convergent vers le boulevard. Un square et un jardin
    # distinguent les deux rives parmi les parcelles de pierre.
    tous = []
    for haut in (-1, 1):
        ilots = []
        for i in range(5):
            x = -0.596 + 0.245 * i
            biais = 0.093 * (2-i)
            for bas, sommet in [(0.113, 0.249), (0.288, 0.418)]:
                ilots.append([(x + biais * h + largeur, 1.5 + haut * h)
                              for h, largeur in [(bas, 0), (bas, 0.206),
                                                (sommet, 0.186), (sommet, 0.02)]])
        a, b, c, d = ilots[5]
        ilots[5] = [a, b, c]
        ilots.append([(a[0], a[1] + haut * 0.044), (c[0] - 0.044, c[1]), d])
        tous.extend(ilots)
    papier = Piece()
    email(papier, sur_plan, champ, tous, CREME, OCRE)
    for face, teinte in zip(papier.faces, papier.teintes):
        points = [papier.sommets[i] for i in face]
        if teinte == OCRE:
            x, _, z = sum(map(Vector, points), Vector()) / len(points)
            parc = (-0.36 < x < -0.12 and 1.6 < z < 1.75) or (0.12 < x < 0.36 and z < 1.23)
            teinte = SAUGE if parc else mix(OCRE, LAVANDE, 0.54 if z > 1.5 else 0.32)
        tableau.face(points, teinte)
    tableau.box(0, 0.16, 1.47, 1.22, 0.066, 0.06, TERRE_CUITE, omit=("-y",))
    for i in range(-2, 3):
        tableau.rivet((i * 0.245, 0.193, 1.5), (0, 1, 0),
                      0.091 if not i else 0.048, ARDOISE if i else TERRE_CUITE)
    for modele in (socle.put("Porte-plan en fonte"), tableau.put("Plan de Passy", coll=False)):
        modele.location = Vector((28.03, -7.52, 0)) + Matrix.Rotation(-0.45, 3, "Z") @ modele.location
        modele.rotation_euler.z = -0.45


bouche()


def platane(teinte):
    bois = Piece()
    feuilles = Piece()
    bois.post(0, 0, 0, 0.132, 2.77, BOIS, 5, 0.078, False)
    for direction in [-1, 1]:
        bois.beam((0.05 * direction, 0.02 * direction, 1.63), (0.68 * direction, 0.27 * direction, 3.02), 0.113, BOIS)
    # Grille en fonte à rayons, indépendante de la collision du tronc.
    grille = Piece()
    grille.post(0, 0, 0, 0.635, 0.07, ACIER, 12, 0.56, False)

    def bord(angle, r):
        a = angle * tau / 12
        return (r * cos(a), r * sin(a), 0.07)

    for i in range(12):
        a, b = bord(i, 0.225), bord(i + 1, 0.225)
        c, d = bord(i, 0.56), bord(i + 1, 0.56)
        joint = Vector(c).lerp(Vector(d), 0.65)
        grille.face([(0, 0, 0.07), a, b], BOIS)
        grille.face([a, c, joint, b], FONTE)
        grille.face([b, joint, d], ARDOISE)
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
    return (bois.put("Platane"), grille.put("Grille rayonnante", coll=False),
            feuilles.put("Bouquets de feuilles", "decor", False))


arbres = [platane(SAUGE), platane(mix(OCRE, TERRE_CUITE, 0.21))]


def allee(positions, collision):
    for indice, point in enumerate(positions):
        angle = random.random() * tau
        echelle = random.uniform(0.9, 1.11)
        tronc, grille, feuilles = arbres[indice % 2]
        modeles = (tronc, grille, feuilles) if collision else (tronc, feuilles)
        for original in modeles:
            copie = copie_liee(original, point, angle, scale=(echelle, echelle, echelle))
            if not collision:
                copie["collider"] = "none"


allee(
    [(position, -19.43, 0) for position in (-22, 0, 12, 21, 48, 63, 71)]
    + [(position, 19.2, 0) for position in (-20, 11, 36, 64)]
    + [(position, -12.2, 0) for position in (-13, 5, 22, 42, 51, 65)],
    True,
)


# Les originaux des deux variantes n'ont pas de place sur l'axe du viaduc.
for modele in arbres:
    for piece in modele:
        collection_active.objects.unlink(piece)


def aligner(modeles, emplacements):
    for modele in modeles:
        for x, y, angle in emplacements:
            copie_liee(modele, (x, y, 0), angle)
        bpy.data.objects.remove(modele, do_unlink=True)


def reverberes():
    fut = Piece()
    lanterne = Piece()
    verre = Piece()
    fut.pied_fonte(0, 0, 0, 0.245)
    fut.post(0, 0, 0.24, 0.1225, 0.46, ARDOISE, 8, 0.111, False)
    fut.post(0, 0, 0.7, 0.111, 0.11, FONTE, 8, 0.075, False)
    fut.post(0, 0, 0.81, 0.075, 2.44, ARDOISE, 8, 0.055, False)
    lanterne.post(0, 0, 3.25, 0.055, 0.135, OCRE, 8, 0.116, False)
    lanterne.post(0, 0, 3.385, 0.116, 0.125, ARDOISE, 8, 0.20, False)
    verre.post(0, 0, 3.51, 0.20, 0.54, BEURRE, 8, 0.295, False)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        lanterne.beam((dx * 0.2, dy * 0.2, 3.51), (dx * 0.295, dy * 0.295, 4.05),
                      0.06, ARDOISE)
    lanterne.post(0, 0, 4.05, 0.295, 0.072, ARDOISE, 8, 0.375, False)
    lanterne.post(0, 0, 4.122, 0.375, 0.225, FONTE, 8, 0.078, False)
    lanterne.post(0, 0, 4.347, 0.078, 0.135, OCRE, 8, 0.014)
    aligner(
        [fut.put("Fût de candélabre"), lanterne.put("Lanterne en fonte", coll=False),
         verre.put("Opaline", "lumiere", False)],
        [(x, -12.56, 0) for x in (-20, 2, 16, 27.5, 33.65, 38, 47, 62)]
        + [(x, 10.36, 0) for x in (-20, 2, 20, 35, 47, 63)],
    )


def bancs_publics():
    assise = Piece()
    ferrures = Piece()
    bois = mix(FONTE, ARDOISE, 0.33)
    for x in (-0.74, 0.74):
        # Joues monobloc, profil en lyre sous le banc, montant incliné du dossier.
        joue = [(-0.253, 0), (-0.167, 0), (-0.051, 0.30), (0.051, 0.30),
                (0.167, 0), (0.253, 0), (0.17, 0.30), (0.249, 0.33),
                (0.355, 0.938), (0.268, 0.938), (0.177, 0.442), (-0.247, 0.419),
                (-0.247, 0.322), (-0.17, 0.30)]
        assise.face(yz(joue[::-1], x - 0.052), ARDOISE)
        assise.face(yz(joue, x + 0.052), ARDOISE)
        assise.strip(yz(joue[1:5], x - 0.052), yz(joue[1:5], x + 0.052), ARDOISE)
        assise.strip(yz(joue[5:] + joue[:1], x - 0.052), yz(joue[5:] + joue[:1], x + 0.052), ARDOISE)
        # Accoudoir en console, chant découpé.
        ferrures.path(yz([(-0.175, 0.46), (-0.22, 0.598), (-0.17, 0.64),
                          (0.158, 0.64)], x * 0.8 - 0.032), 0.068, FONTE, 0.064)
    for i, y in enumerate([-0.195, 0, 0.195]):
        assise.box(0, y, 0.42, 2.03, 0.139, 0.067, bois if i % 2 else FONTE, 0.015)
    for i, (y, z) in enumerate([(0.194, 0.54), (0.24, 0.762)]):
        assise.box(0, y, z, 2.03, 0.084, 0.16, FONTE if i else bois, 0.018)
        for x in (-0.74, 0.74):
            ferrures.rivet((x, y - 0.042, z + 0.08), (0, -1, 0), 0.041)
    aligner([assise.put("Banc à lattes"), ferrures.put("Accoudoirs et clous", coll=False)],
            [(35.5, -12, pi), (25, -4.4, 0), (11, -11.9, pi), (30.4, 9.84, 0)])


def colonne_morris():
    socle = Piece()
    dome = Piece()
    encre = mix(FONTE, ARDOISE, 0.67)
    socle.post(0, 0, 0, 0.73, 0.138, encre, 12, 0.69, False)
    socle.post(0, 0, 0.138, 0.69, 0.205, FONTE, 12, 0.578, False)
    # Chaque affiche occupe un pan. Le dessin est découpé directement
    # dans le papier, les couleurs des filets et du ciel alternent.
    papier = Piece()
    for i in range(12):
        def feuille(u, z):
            a, b = i * tau / 12, (i + 1) * tau / 12
            return (0.578 * ((1 - u) * cos(a) + u * cos(b)),
                    0.578 * ((1 - u) * sin(a) + u * sin(b)), z)

        def bande(z1, z2, teinte):
            papier.face([feuille(0, z1), feuille(1, z1), feuille(1, z2), feuille(0, z2)], teinte)

        couleur = [TERRE_CUITE, ZINC, OCRE, SAUGE][(i // 2) % 4]
        bande(0.343, 0.54, encre)
        bande(0.54, 0.69, couleur)
        bande(0.69, 0.98, BEURRE)
        bande(0.98, 1.07, ARDOISE)
        bande(1.07, 1.16, CREME)
        # Une étoile sur fond coloré.
        contour = [(0, 1.16), (0.5, 1.16), (1, 1.16), (1, 1.61), (1, 2.06),
                   (0.5, 2.06), (0, 2.06), (0, 1.61)]
        etoile = [feuille(0.5 + (u - 0.5) * (0.22 if j % 2 == 0 else 0.85),
                          1.61 + (z - 1.61) * (0.14 if j % 2 == 0 else 0.69))
                  for j, (u, z) in enumerate(contour)]
        papier.strip([feuille(u, z) for u, z in contour], etoile, couleur, True)
        papier.face(etoile, CREME)
        bande(2.06, 2.19, couleur)
        bande(2.19, 2.31, BEURRE)
        bande(2.31, 2.39, encre)
    dome.post(0, 0, 2.39, 0.578, 0.16, FONTE, 12, 0.7, False)
    dome.post(0, 0, 2.55, 0.7, 0.23, encre, 12, caps=False)
    dome.post(0, 0, 2.78, 0.7, 0.11, OCRE, 12, 0.829, False)
    dome.post(0, 0, 2.89, 0.829, 0.27, FONTE, 12, 0.538, False)
    dome.post(0, 0, 3.16, 0.538, 0.14, encre, 12, 0.15, False)
    dome.post(0, 0, 3.3, 0.15, 0.225, OCRE, 12, 0.032)
    aligner([socle.put("Pied de la colonne Morris"), papier.put("Affiches du cirque"),
             dome.put("Dôme de la colonne Morris", coll=False)],
            [(39.6, -11.91, 0), (15.8, 9.755, 0.37)])


def kiosque():
    # Pavillon à pans coupés. La devanture regarde le débouché du viaduc.
    bati = Piece()
    toiture = Piece()
    journaux = Piece()
    encre = mix(FONTE, ARDOISE, 0.62)

    def pan(r, z):
        return [(x * r, y * r * 0.875, z)
                for x, y in [(-0.76, -1), (0.76, -1), (1, -0.76), (1, 0.76),
                             (0.76, 1), (-0.76, 1), (-1, 0.76), (-1, -0.76)]]

    for z1, z2, r1, r2, ton in [
        (0, 0.15, 1.09, 1.07, encre),
        (0.15, 0.22, 1.07, 1, FONTE),
        (0.22, 0.95, 1, 1, encre),
        (0.95, 1.02, 1, 1.085, OCRE),
        (1.02, 1.10, 1.085, 1, FONTE),
        (1.10, 2.19, 1, 1, ARDOISE),
        (2.19, 2.31, 1, 1.09, FONTE),
    ]:
        bati.strip(pan(r1, z1), pan(r2, z2), ton, True)
    for x, y, _ in pan(1, 0):
        bati.post(x, y, 0.16, 0.081, 2.10, FONTE, 5, caps=False)
        toiture.post(x, y, 2.13, 0.093, 0.18, OCRE, 5, 0.154, False)

    # La console basse porte les quotidiens sur un lutrin.
    bati.box(0, -1.083, 0.91, 1.27, 0.57, 0.093, encre, 0.024)
    for x in (-0.505, 0.505):
        bati.beam((x, -0.875, 0.49), (x, -1.211, 0.922), 0.064, FONTE)
    for rang in range(3):
        niveau = 1.0 + rang * 0.383
        bord = -1.278 + rang * 0.098
        if rang:
            bati.box(0, (bord - 0.812) / 2, niveau - 0.05, 1.27, -0.75 - bord, 0.066, FONTE, 0.012)
        for col in range(4):
            x = -0.475 + col * 0.317
            papier = [CREME, BEURRE, mix(SAUGE, CREME), CREME][(col + rang) % 4]
            titre = [TERRE_CUITE, ARDOISE, OCRE][(col + 2 * rang) % 3]

            def article(debut, fin, bas, haut, couleur):
                journaux.face([(x + dx, bord + h * 0.255, niveau + h)
                               for dx, h in [(debut, bas), (fin, bas), (fin, haut), (debut, haut)]],
                              couleur)

            article(-0.146, 0.146, 0, 0.073, papier)
            article(-0.146, -0.12, 0.073, 0.213, papier)
            article(-0.12, 0.023, 0.073, 0.213, mix(titre, ZINC, 0.55))
            for ligne in range(7):
                article(0.023, 0.146, 0.073 + ligne * 0.02, 0.093 + ligne * 0.02,
                        papier if ligne % 2 == 0 else ZINC)
            article(-0.146, 0.146, 0.213, 0.251, papier)
            article(-0.146, 0.146, 0.251, 0.32, titre)
            article(-0.146, 0.146, 0.32, 0.364 - 0.012 * ((col + rang) % 2), papier)

    # Enroulement du toit en zinc et frise festonnée.
    for z1, z2, r1, r2, ton in [
        (2.31, 2.36, 1.09, 1.42, encre),
        (2.36, 2.46, 1.42, 1.45, FONTE),
        (2.46, 2.54, 1.45, 1.30, OCRE),
        (2.54, 2.695, 1.30, 0.73, encre),
        (2.695, 2.95, 0.73, 0.46, FONTE),
        (2.95, 3.08, 0.46, 0.40, encre),
        (3.08, 3.24, 0.40, 0.078, FONTE),
    ]:
        toiture.strip(pan(r1, z1), pan(r2, z2), ton, True)
    toiture.post(0, 0, 3.24, 0.085, 0.145, OCRE, 8, 0.145, False)
    toiture.post(0, 0, 3.385, 0.145, 0.156, BEURRE, 8, 0.02)
    bord = list(map(Vector, pan(1.42, 2.36)))
    for i, fin in enumerate(bord):
        debut = bord[i - 1]
        if i == 1:
            continue
        n = 7 if i % 2 else 2
        for j in range(n):
            def point(u, h):
                return debut.lerp(fin, (j + u) / n) - Vector((0, 0, h))

            toiture.face([point(0, 0), point(0, 0.11), point(0.5, 0.165),
                          point(1, 0.11), point(1, 0)], FONTE if j % 2 else encre)

    plaque(toiture, "PRESSE", lambda x, z, d: (x, -1.279 - d, z + 2.317),
           1.94, 0.437, encre, encre, BEURRE)
    for objet in [bati.put("Kiosque à journaux"), toiture.put("Toiture du kiosque", coll=False),
                  journaux.put("Les unes du matin", coll=False)]:
        objet.location = Matrix.Rotation(2.07, 3, "Z") @ objet.location + Vector((24.7, -10.65, 0))
        objet.rotation_euler.z = 2.07


def mobilier():
    reverberes()
    bancs_publics()
    colonne_morris()
    kiosque()
    borne = Piece()
    borne.post(0, 0, 0, 0.09, 0.73, ARDOISE, 5, 0.053, False)
    borne.post(0, 0, 0.73, 0.053, 0.074, FONTE, 5, 0.091, False)
    borne.post(0, 0, 0.804, 0.091, 0.093, OCRE, 5, 0.028)
    aligner([borne.put("Potelet à pommeau")],
            [(x, -13.13, 0) for x in (-36, -28, -20, -12, 4, 12, 20, 24, 26, 28,
                                      33, 35, 37, 39, 41, 43, 45, 50, 64, 72)]
            + [(x, 10.72, 0) for x in (-36, -28, -20, -12, 4, 12, 20, 28, 36, 44, 52, 64, 72)])


mobilier()
