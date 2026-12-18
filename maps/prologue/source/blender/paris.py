from mathutils import Vector
import bpy
import random
from math import atan2, cos, exp, pi, sin, tau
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
    TERRE_CUITE,
    ZINC,
    copie_liee,
    mix,
    ring,
    tone,
    xy,
    xz,
    yz,
    zone,
)
from ouvrage import voie
from rue import allee, arbres


# Les modules regardent vers -Y. Les façades partagent leurs murs mitoyens.
def balcon(pierre, largeur, altitude, faubourg):
    pierre.strip(
        [(-largeur / 2, 0, altitude), (largeur / 2, 0, altitude)],
        [(-largeur / 2, -0.63, altitude), (largeur / 2, -0.63, altitude)],
        BEURRE,
    )
    pierre.panel(0, -0.63, altitude - 0.12, largeur, 0.14, CREME)
    for niveau in (0.13, 0.78):
        pierre.panel(0, -0.64, altitude + niveau, largeur, 0.082, ACIER)
    for barreau in range(0, 10, 3 if faubourg else 1):
        pierre.panel((barreau / 9 - 0.5) * (largeur - 0.1), -0.73, altitude, 0.067, 0.83, ACIER)


def lucarne(pierre, axe, base, toiture):
    contour = [
        (axe - 0.74, base),
        (axe + 0.74, base),
        (axe + 0.74, base + 1.6),
        (axe, base + 2),
        (axe - 0.74, base + 1.6),
    ]
    pierre.face(xz(contour, -0.09), CREME)
    pierre.strip(xz(contour[2:], -0.12), xz(contour[2:], 0.96), toiture)
    pierre.panel(axe, -0.18, base + 0.14, 1.02, 1.27, mix(LAVANDE, ARDOISE, 0.2))
    pierre.panel(axe, -0.27, base + 0.14, 0.087, 1.27, BEURRE)
    pierre.path(xz(contour[2:], -0.19), 0.138, toiture)


def lucarne_arriere(pierre, axe, base, toiture):
    fronton = [
        (axe - 0.74, base),
        (axe + 0.74, base),
        (axe + 0.74, base + 1.6),
        (axe, base + 2),
        (axe - 0.74, base + 1.6),
    ]
    pierre.face(xz(fronton, 11.10), BEURRE)
    pierre.strip(xz(fronton[1:] + fronton[:1], 11.06), xz(fronton[1:] + fronton[:1], 9.18), toiture)
    pierre.panel(axe, 11.19, base + 0.14, 1.04, 1.31, mix(OCRE, BEURRE, 0.5), True)
    pierre.panel(axe, 11.28, base + 0.14, 0.079, 1.33, CREME, True)
    pierre.path(xz(fronton[2:], 11.20), 0.136, toiture)


def souche(poterie, axe, base, recul=0):
    poterie.box(axe, recul + 3, base + 2.28, 2.1, 1.15, 2.25, BEURRE)
    poterie.panel(axe, recul + 2.33, base + 4.38, 2.31, 0.154, CREME)
    for numero in range(4):
        milieu = axe + (numero - 1.5) * 0.49
        poterie.panel(milieu, recul + 2.78, base + 4.53, 0.32, 0.71, mix(TERRE_CUITE, BEURRE, 0.18))
        poterie.face(
            yz(
                [
                    (recul + 2.61, base + 4.53),
                    (recul + 2.95, base + 4.53),
                    (recul + 2.95, base + 5.23),
                    (recul + 2.61, base + 5.23),
                ],
                milieu,
            ),
            mix(TERRE_CUITE, ARDOISE, 0.27),
        )


def immeuble(etages, modele, faubourg):
    largeur = 14
    egout = 3.67 + etages * 3.1
    pierre = Piece()
    poterie = Piece()
    vitres = Piece()
    mur = [mix(CREME, OCRE, 0.14), mix(CREME, TERRE_CUITE, 0.148), mix(CREME, LAVANDE, 0.19)][
        modele
    ]
    toiture = [ZINC, mix(ZINC, LAVANDE, 0.51), mix(ZINC, ARDOISE, 0.14)][modele]
    pierre.panel(0, 0, 0, largeur, egout, mur)
    if faubourg and etages == 3:
        pierre.panel(0, 11, 0, largeur, egout, mur, True)
        pierre.panel(0, 11.20, egout - 0.2, largeur, 0.26, CREME, True)
        for axe in [-4.6, 0, 4.6]:
            lucarne_arriere(pierre, axe, egout, toiture)
            for niveau in range(2):
                seuil = egout - 3 - niveau * 3.1
                pierre.panel(axe, 11.09, seuil, 1.56, 2.52, CREME, True)
                pierre.panel(axe, 11.18, seuil + 0.12, 1.23, 2.29, LAVANDE, True)
                pierre.panel(axe, 11.27, seuil, 0.09, 2.5, BEURRE, True)

    for hauteur in (3.4, egout - 0.2):
        pierre.panel(0, -0.23, hauteur, largeur, 0.25, CREME)
        pierre.strip(
            [(-7, 0, hauteur), (7, 0, hauteur)], [(-7, -0.23, hauteur), (7, -0.23, hauteur)], BEURRE
        )
    # Pignons visibles au-dessus des voisins plus bas
    for bord in [-6.9, 6.9]:
        pierre.face(
            yz(
                [
                    (0, egout - 3.3),
                    (11, egout - 3.3),
                    (11, egout),
                    (8, egout + 3.46),
                    (3, egout + 3.46),
                    (0.91, egout + 2.79),
                    (0, egout),
                ],
                bord,
            ),
            mur,
        )
    profil = [(0, egout), (0.91, egout + 2.79), (3, egout + 3.46), (8, egout + 3.46), (11, egout)]
    for indice, teinte in enumerate([toiture, mix(toiture, LAVANDE, 0.68), toiture, toiture]):
        troncon = profil[indice : indice + 2]
        pierre.strip(yz(troncon, -7), yz(troncon, 7), teinte)
    for joint in (-6.7, -2.36, 2.36, 6.7):
        pierre.strip(
            yz([(-0.1, egout), (0.81, egout + 2.79)], joint),
            yz([(-0.1, egout), (0.81, egout + 2.79)], joint + 0.058),
            mix(ARDOISE, toiture, 0.57),
        )
    for baie, axe in enumerate((-4.64, 0, 4.64)):
        for niveau in range(etages):
            seuil = 4 + niveau * 3.1
            eclaire = (baie + niveau + modele) % 3 == 0
            cible = vitres if eclaire else pierre
            pierre.panel(axe, -0.09, seuil - 0.12, 1.61, 2.59, CREME)
            cible.panel(
                axe,
                -0.18,
                seuil,
                1.27,
                2.32,
                mix(OCRE, BEURRE, 0.24) if eclaire else mix(LAVANDE, ARDOISE, 0.123),
            )
            if not faubourg or niveau >= etages - 2:
                pierre.panel(axe, -0.27, seuil, 0.088, 2.32, BEURRE)
            if not faubourg or niveau >= etages - 2:
                for bord in [] if faubourg or niveau > 0 else [-0.71, 0.71]:
                    pierre.strip(
                        [(axe + bord, -0.09, seuil), (axe + bord, -0.09, seuil + 2.32)],
                        [(axe + bord, -0.27, seuil), (axe + bord, -0.27, seuil + 2.32)],
                        BEURRE,
                    )
                pierre.panel(axe, -0.36, seuil + 1.57, 1.28, 0.092, CREME)
                pierre.panel(axe, -0.36, seuil - 0.159, 1.84, 0.132, BEURRE)
        if baie != 1 or modele != 1:
            lucarne(pierre, axe, egout + 0.061, toiture)
        if not faubourg or etages == 3:
            devanture = [FONTE, TERRE_CUITE, BOIS][modele]
            pierre.panel(axe, -0.09, 0, 4.16, 3.35, devanture)
            pierre.panel(axe, -0.18, 0.39, 3.66, 2.57, mix(LAVANDE, BOIS, 0.48))
            pierre.panel(axe, -0.27, 0.39, 0.113, 2.57, devanture)
            pierre.panel(axe, -0.36, 2.27, 3.69, 0.105, devanture)
            pierre.panel(axe, -0.94, 2.58, 4.17, 0.16, devanture)
            pierre.strip(
                [(axe + bord, -0.08, 3.25) for bord in (-2.09, 2.09)],
                [(axe + bord, -0.92, 2.74) for bord in (-2.09, 2.09)],
                devanture,
            )
    for etage in [2, 5] if etages != 4 else [2, 4]:
        if etage <= etages:
            balcon(pierre, largeur, 3.78 + 3.1 * (etage - 1), faubourg)
    souche(poterie, 5.74, egout)
    if faubourg and etages == 3:
        souche(poterie, -4.18, egout + 0.24, 5.3)
    return [
        pierre.put("Îlot " + "ABC"[modele], "coque", not faubourg),
        poterie.put("Souches et mitrons", "coque", False),
        vitres.put("Fenêtres du matin", "lumiere", False),
    ]


def implanter(liste, faubourg):
    references = {}
    for indice, (position, angle, largeur, etages) in enumerate(liste):
        modele = (indice + indice // 4) % 3
        cle = etages, modele
        if cle not in references:
            references[cle] = immeuble(etages, modele, faubourg)
        for original in references[cle]:
            copie_liee(
                original,
                position,
                angle,
                scale=((-1 if indice % 4 == 1 else 1) * largeur / 14, 1, 1),
            )
    for serie in references.values():
        for original in serie:
            bpy.data.objects.remove(original, do_unlink=True)


def alignement_bas():
    for cote, feuillage in [(-1, FONTE), (1, OCRE)]:
        arbre = Piece()
        arbre.post(0, 0, 0, 0.165, 3.8, BOIS, 3, 0.105, False)
        for abscisse, hauteur, rayon in [(-0.59, 3.8, 1.34), (0.57, 4.36, 1.53)]:
            equateur = [
                (longueur, largeur, hauteur + 0.3 * sin(5 * longueur + largeur))
                for longueur, largeur in ring(abscisse, 0, rayon, 5)
            ]
            for rang, position in enumerate(equateur):
                voisin = equateur[rang - 1]
                for sens in [-1, 1]:
                    arbre.face(
                        [
                            position,
                            voisin,
                            (
                                abscisse + 0.19 * sens,
                                0.14,
                                hauteur + sens * rayon * (1.03 + 0.23 * sin(abscisse)),
                            ),
                        ],
                        tone(feuillage, 0.91 + 0.11 * sens + 0.04 * (rang % 3)),
                    )
        original = arbre.put("Alignement de la rue basse", "decor", False)
        for indice, position in enumerate(range(-186, -43, 10)):
            if cote < 0 and -147 <= position <= -116:
                continue
            taille = 1 + 0.12 * sin(indice * 7)
            copie_liee(
                original,
                voie(position, cote * 7.7, -12),
                indice * 2.7,
                scale=(taille, taille, taille),
            )
        bpy.data.objects.remove(original, do_unlink=True)


def quartier_bas():
    sol = Piece()
    sol.grid(-260, -40, -120, 105, -12, 6, 6, mix(BEURRE, LAVANDE), 0.038)
    modules = []
    for sens in [-1, 1]:
        # La rive extérieure de la courbe demande deux façades supplémentaires.
        nombre_courbe = 7 if sens > 0 else 5
        limites = [-200 + 85 * indice / nombre_courbe for indice in range(nombre_courbe)]
        limites += list(range(-115, -39, 15))
        for debut, fin in zip(limites, limites[1:]):
            gauche = voie(debut, sens * 14, -12)
            droite = voie(fin, sens * 14, -12)
            direction = droite - gauche
            angle = atan2(direction.y, direction.x) + (pi if sens < 0 else 0)
            etages = 4 if (debut // 15) % 3 else 5
            if sens < 0 and -145 <= debut <= -70:
                etages = 3
                decalage = 2.85 if debut % 2 else 3.78
                gauche.z -= decalage
                droite.z -= decalage
            centre = (gauche + droite) / 2
            # Décaler en hauteur les balcons qui se croisent dans le virage.
            if debut < -115 and len(modules) % 2 == 0:
                centre.z += 0.14
            modules.append((centre, angle, min(15, direction.length), etages))
            sol.strip(
                [voie(debut, sens * 3, -11.90), voie(fin, sens * 3, -11.90)],
                [voie(debut, sens * 10, -11.90), voie(fin, sens * 10, -11.90)],
                mix(LAVANDE, ARDOISE),
            )
    implanter(modules, True)
    sol.put("Rue basse", "coque", False)
    # Dans la courbe, deux files de silhouettes facettées bordent la chaussée.
    alignement_bas()
    allee([voie(position, -7.7, -11.9) for position in (-146, -136, -126, -116)], False)
    for serie in arbres:
        for original in serie:
            bpy.data.objects.remove(original, do_unlink=True)


def facades_ouest():
    # Habiller les deux retours et les pignons au-dessus de la rue basse.
    pierre = Piece()
    for sens in (-1, 1):
        centre = 11.5 * sens
        dos = Piece()
        dos.panel(0, 0, -12, 15, 24.97, mix(CREME, OCRE, 0.13))
        for niveau in range(13):
            dos.panel(0, -0.1, -12 + niveau * 0.92, 15, 0.88, CREME if niveau % 2 else BEURRE)
        for hauteur in (0, 3.42, 6.84, 12.76):
            dos.panel(0, -0.42, hauteur, 15, 0.24, CREME)
        for indice, axe in enumerate((-5.46, -1.82, 1.82, 5.46)):
            lucarne(dos, axe, 13, ZINC)
            for etage in range(4):
                haut = 0.43 + etage * 3.1
                dos.panel(axe, -0.1, haut, 1.84, 2.59, CREME)
                teinte = mix(OCRE, CREME, 0.21) if (indice + etage) % 3 == 1 else ZINC
                dos.panel(axe, -0.21, haut + 0.12, 1.46, 2.31, teinte)
                dos.panel(axe, -0.31, haut, 0.098, 2.43, CREME)
        balcon(dos, 15, 6.87, True)
        modele = dos.put("Retour sur la rue basse", "coque", False)
        modele.location = (-51 + modele.location.y, centre - modele.location.x, -12)
        modele.rotation_euler.z = -pi / 2
        for cote in (-1, 1):
            bord = centre + 7.5 * cote
            pierre.panel(-45.5, bord, -12, 11, 21.67, BEURRE)
            for hauteur in (3.4, 6.82, 12.76):
                pierre.panel(-45.5, bord + 0.21 * cote, hauteur, 11, 0.22, CREME)
            for axe in (-49.1, -45.5, -41.9):
                for niveau in range(4):
                    pierre.panel(axe, bord + 0.1 * cote, 0.47 + niveau * 3.1, 1.32, 2.34, ACIER)
        pignon = Piece()
        pignon.panel(0, 0, 0, 11, 9.67, BEURRE)
        for niveau in range(4):
            pignon.panel(0, -0.21, 3.46 + niveau * 3.1, 11, 0.21, CREME)
            for axe in (-3.55, 0, 3.55):
                pignon.panel(axe, -0.1, 0.47 + niveau * 3.1, 1.38, 2.34, ZINC)
        modele = pignon.put("Pignon du boulevard", "coque", False)
        modele.location = (-38 + modele.location.y, 26.5 * sens, 0)
        modele.rotation_euler.z = -pi / 2
    pierre.put("Baies des pignons sur les voies", "coque", False)


def portail_est():
    pierre = Piece()
    voute = Piece()
    # Arc elliptique surbaissé, claveaux alternés et clef saillante.
    def cintre(epaisseur):
        return [
            ((4 + epaisseur) * cos(indice * pi / 12),
             7.84 + (2.14 + epaisseur) * sin(indice * pi / 12))
            for indice in range(13)
        ]

    intrados = cintre(0)
    extrados = cintre(0.74)
    pierre.strip(yz(extrados, 79.49), yz([(axe, 11.36) for axe, haut in extrados], 79.49), BEURRE)
    for indice in range(12):
        bord = 79.12 if indice in (5, 6) else 79.25
        bloc = intrados[indice:indice + 2] + extrados[indice:indice + 2][::-1]
        pierre.face(yz(bloc, bord), CREME if indice % 2 else mix(BEURRE, OCRE, 0.21))
        pierre.strip(yz(bloc[1:3], bord), yz(bloc[1:3], 79.5), ZINC)
        pierre.strip(yz(bloc[2:], bord), yz(bloc[2:], 79.5), BEURRE)
    for cote in (-1, 1):
        for niveau in range(5):
            # Le fond des bossages s'adosse aux retours du boulevard.
            pied = 4.51 + niveau * 0.666
            contour = [(79.98, 4.84 * cote), (79.2, 4.84 * cote),
                       (79.2, 4 * cote), (79.98, 4 * cote)]
            pierre.strip(xy(contour, pied), xy(contour, pied + 0.64),
                         CREME if niveau % 2 else BEURRE)
        pierre.box(79.47, 4.36 * cote, 7.61, 1.23, 1.19, 0.29, CREME)
        pierre.beam((79.65, 3.3 * cote, 6.41), (79.65, 4.14 * cote, 6.41), 0.12, ACIER)
        pierre.box(79.65, 3.3 * cote, 5.81, 0.25, 0.32, 0.54, ZINC, omit=("+z",))
    pierre.box(79.52, 0, 11.09, 1.44, 10.36, 0.36, CREME)
    pierre.box(79.57, 0, 11.45, 1.76, 10.85, 0.16, BEURRE, omit=("-z",))
    pierre.put("Portail à bossages et corniche", "coque")
    profil = [(4, 4.51)] + intrados + [(-4, 4.51)]

    def section(position):
        retrait = min(1, max(0, (position - 79.12) / 5))
        return yz(
            [(axe * (1 - 0.145 * retrait), haut - max(0, haut - 7) * 0.23 * retrait)
             for axe, haut in profil],
            position,
        )

    for debut, fin, teinte in [(79.12, 81, BEURRE), (81, 84, OCRE), (84, 90, tone(BOIS, 0.53))]:
        voute.strip(section(debut), section(fin), teinte)
    voute.grid(80, 90, -4, 4, 4.73, 1, 1, ARDOISE)
    voute.face(yz(profil, 90), tone(ARDOISE, 0.27))
    for cote in (-1, 1):
        for rail in (0.98, 2.42):
            voute.grid(80, 90, cote * rail - 0.07, cote * rail + 0.07, 5, 1, 1, ACIER)
    voute.put("Voûte ocre et fond du tunnel", "coque")


def boulevard_haut():
    modules = []
    for sens in (-1, 1):
        limites = [-38, -25, -12, 0, 13, 25, 37, 50, 64, 78]
        for debut, fin in zip(limites, limites[1:]):
            if debut == 25 and sens < 0:
                continue
            modules.append(
                (
                    ((debut + fin) / 2, 21 * sens, 0),
                    pi if sens < 0 else 0,
                    fin - debut,
                    2 if 0 <= debut < 40 else 3,
                )
            )
    retours = Piece()
    for sens, extremite in [(-1, -40), (1, 80)]:
        for cote in (-1, 1):
            modules.append(((extremite, 11.5 * cote, 0), -sens * pi / 2, 15, 3))
            coin = [(extremite, 19 * cote), (extremite - 2 * sens, 21 * cote)]
            retours.strip(xy(coin, 0), xy(coin, 13), BEURRE)
            retours.face(xy(coin + [(extremite, 21 * cote)], 13), ZINC)
        retours.box(extremite + sens, 0, 0, 2, 8, 4.51, BEURRE, omit=("-y", "+y"))
        if sens > 0:
            continue
        retours.box(extremite + sens, 0, 9.82, 2, 8, 2.79, BEURRE, omit=("-y", "+y"))
        for barreau in range(-3, 4):
            retours.face(
                yz(
                    [
                        (barreau - 0.064, 4.51),
                        (barreau + 0.064, 4.51),
                        (barreau + 0.064, 9.82),
                        (barreau - 0.064, 9.82),
                    ],
                    extremite,
                ),
                ACIER,
            )
    portail_est()
    facades_ouest()
    cours = Piece()
    for bas, haut in [(-110, -21), (21, 110)]:
        cours.grid(-40, 120, bas, haut, -0.21, 1, 1, mix(LAVANDE, BEURRE, 0.46))
    cours.grid(80, 120, -21, 21, -0.21, 1, 1, ZINC)
    cours.put("Sols des cours", "coque", False)
    retours.put("Pans coupés et retours", "coque")
    implanter(modules, False)


zone("06 • Toits du faubourg A")
quartier_bas()
zone("07 • Boulevard B")
boulevard_haut()
zone("08 • Horizon")


def mansarde(largeur, nombre, zinc):
    combles = Piece()
    demi = largeur / 2
    mur = mix(BEURRE, LAVANDE, 0.28)
    combles.panel(0, 0, -18, largeur, 18, mur)
    profil = [(0, 0), (0.86, 2.64), (5, 3.47), (9, 3.12), (10.4, 0)]
    for indice, teinte in enumerate([zinc, mix(zinc, LAVANDE, 0.72), zinc, zinc]):
        versant = profil[indice : indice + 2]
        combles.strip(yz(versant, -demi), yz(versant, demi), teinte)
    for bord in (-demi + 0.1, demi - 0.1):
        combles.face(yz([(0, -3)] + profil[1:-1] + [(10.4, -3)], bord), mur)
    for cote in (-1, 1):
        combles.panel(cote * largeur * 0.27, -0.1, -2.72, 1.33, 2.24, LAVANDE)
    for rang in range(nombre):
        axe = (rang - (nombre - 1) / 2) * 4.3
        fronton = [(axe - 0.82, 0), (axe + 0.82, 0), (axe + 0.82, 1.72),
                   (axe, 2.19), (axe - 0.82, 1.72)]
        combles.face(xz(fronton, -0.06), CREME)
        combles.panel(axe, -0.17, 0.19, 1.15, 1.35, BEURRE if rang else ACIER)
    return combles.put("Mansarde %d m" % largeur, "coque", False)


def cheminee_lointaine(nombre):
    souche = Piece()
    largeur = 0.53 * nombre + 0.31
    souche.panel(0, 0, 1.92, largeur, 2.81, BEURRE)
    souche.panel(0, -0.1, 4.5, largeur + 0.27, 0.27, CREME)
    for indice in range(nombre):
        axe = (indice - (nombre - 1) / 2) * 0.53
        souche.panel(axe, 0, 4.73, 0.37, 0.83, TERRE_CUITE)
    return souche.put("Mitrons lointains", "coque", False)


def arriere_plan():
    toits = {10: mansarde(10, 1, ZINC), 13: mansarde(13, 2, mix(ZINC, LAVANDE)),
             15: mansarde(15, 2, mix(ZINC, ARDOISE, 0.16))}
    souches = [cheminee_lointaine(nombre) for nombre in (3, 4)]
    hasard = random.Random(286)

    def rangee(debut, ordonnee, nombre, egout, retour=False):
        sens = 1 if ordonnee > 0 else -1
        position = debut
        for rang in range(nombre):
            largeur = hasard.choice([10, 13, 15, 15])
            altitude = egout + hasard.uniform(-1.5, 1.5)
            miroir = hasard.choice([-1, 1])
            # Décrochements de deux à quatre mètres et ruelles entre îlots.
            groupe = min(rang // 4, (nombre - 2) // 4)
            if rang and rang % 4 == 0 and rang + 1 < nombre:
                position += 4.2
            recul = ordonnee + (0, 2.8, -1.9, 1.2)[groupe]
            milieu = position + largeur / 2
            if retour:
                # Passage transversal à l'ouest, faîtes nord-sud.
                copie_liee(toits[largeur], (recul, milieu, altitude), pi / 2,
                           scale=(miroir, 1, 1))
                copie_liee(souches[rang % 2], (recul - 2.4, position + 0.57, altitude), pi / 2)
            else:
                copie_liee(toits[largeur], (milieu, recul, altitude),
                           0 if sens > 0 else pi, scale=(miroir, 1, 1))
                # Garder la souche côté ouest quel que soit le miroir de la mansarde.
                copie_liee(souches[rang % 2], (position + 0.57, recul + sens * 2.4, altitude))
            position += largeur

    # Les rangées étagées suivent la courbe en redents. Laisser libre le travelling sud.
    for ilot in [
        (-180, 30, 10, 5.85), (-219, 47, 14, 8.52), (-229, 65, 14, 11.84),
        (-215, 15, 4, 5.53), (-236, 1, 3, 5.85), (-31, -222, 2, 4.81, True),
        (-224, -65, 5, 5.1), (-209, -83, 4, 7.87), (-161, -48, 3, 3.1),
        (-38, 37, 9, 8.3), (-45, -37, 10, 7.8), (-64, -55, 11, 10.1),
    ]:
        rangee(*ilot)
    rangee(-147, -67, 3, 5.5)
    for original in [*toits.values(), *souches]:
        bpy.data.objects.remove(original, do_unlink=True)


arriere_plan()


def rapprocher(piece, facteur):
    # Homothétie de centre le milieu de la station, à hauteur des yeux.
    centre = Vector((20, 0, 7.5))
    piece.sommets = [centre + facteur * (Vector(p) - centre) for p in piece.sommets]


def lointains():
    sky = Piece()
    haze = mix(CREME, TERRE_CUITE, 0.24)
    for rayon, altitude, nuance, quantite in [
        (157, 9, mix(LAVANDE, CREME, 0.21), 20),
        (208, 16, mix(LAVANDE, haze, 0.49), 23),
    ]:
        for indice in range(quantite):

            def bp(rang, hauteur):
                return (
                    -64 + rayon * cos(tau * rang / quantite),
                    rayon * sin(tau * rang / quantite),
                    hauteur,
                )

            hauteur = random.uniform(-3, 6) + altitude + min(0, cos(tau * indice / quantite) * 9)
            sky.face(
                [
                    bp(indice, -24),
                    bp(indice + 1, -24),
                    bp(indice + 1, hauteur),
                    bp(indice + 0.84, hauteur + 3),
                    bp(indice + 0.2, hauteur + 3),
                    bp(indice, hauteur),
                ],
                tone(nuance, random.uniform(0.94, 1.025)),
            )
        sky.put("Silhouettes de papier", "ciel", False)
        sky = Piece()

    # Profil distant, perpendiculaire au regard depuis le faubourg.
    def crete(position, hauteur):
        return (414 - 0.61 * position, 306 + 0.79 * position, hauteur)

    sky.face(
        [
            crete(position, 16 + 49 * exp(-((position / 93) ** 2)))
            for position in range(-260, 261, 20)
        ]
        + [crete(260, -20), crete(-260, -20)],
        mix(LAVANDE, CREME, 0.235),
    )
    for position, hauteur, rayon in [(0, 75, 5.5), (-8, 69, 2.5), (8, 69, 2.5)]:
        abscisse, ordonnee, base = crete(position, 64)
        sky.post(
            abscisse,
            ordonnee,
            base,
            rayon,
            hauteur - base,
            mix(CREME, LAVANDE, 0.48),
            7,
            caps=False,
        )
        sky.post(
            abscisse,
            ordonnee,
            hauteur,
            rayon,
            3.3,
            mix(CREME, LAVANDE, 0.3),
            7,
            rayon * 0.74,
            False,
        )
        sky.post(abscisse, ordonnee, hauteur + 3.3, rayon * 0.74, 3.3, CREME, 7, 0.54, False)
        sky.post(abscisse, ordonnee, hauteur + 6.6, 0.54, 3, BEURRE, 4, 0.09, False)
    rapprocher(sky, 0.51)
    sky.put("Plans découpés • butte et basilique", "ciel", False)


lointains()


def ciel_du_matin():
    sky = Piece()
    for indice in range(22):

        def sph(indice, hauteur):
            return (
                -60 + 800 * cos(tau * indice / 22) * cos(hauteur),
                800 * sin(tau * indice / 22) * cos(hauteur),
                800 * sin(hauteur),
            )

        levels = [-0.3, 0, 0.074, 0.164, 0.34, 1.19]

        def grad(indice):
            proximite_soleil = max(0, cos(tau * indice / 22 - 0.43)) ** 4
            rose = mix(LAVANDE, mix(TERRE_CUITE, CREME, 0.42), 0.34)
            return [
                LAVANDE,
                mix(mix(CREME, TERRE_CUITE, 0.58), mix(OCRE, CREME, 0.23), proximite_soleil),
                mix(mix(CREME, TERRE_CUITE, 0.44), mix(OCRE, BEURRE, 0.24), proximite_soleil),
                mix(rose, mix(TERRE_CUITE, CREME, 0.51), 0.32 + 0.54 * proximite_soleil),
                rose,
                mix(LAVANDE, TERRE_CUITE, 0.18),
            ]

        for rang, (bas, haut) in enumerate(zip(levels, levels[1:])):
            sky.face(
                [sph(indice, bas), sph(indice, haut), sph(indice + 1, haut), sph(indice + 1, bas)],
                [
                    grad(indice)[rang],
                    grad(indice)[rang + 1],
                    grad(indice + 1)[rang + 1],
                    grad(indice + 1)[rang],
                ],
            )
        sky.face([sph(indice, 1.19), (-60, 0, 800), sph(indice + 1, 1.19)], tone(LAVANDE, 0.78))
    rapprocher(sky, 0.426)
    for indice in range(15):
        azimut = indice * 2.4 + 0.275
        hauteur = random.uniform(44, 75)
        largeur = random.uniform(12, 31)
        sky.face(
            [
                (
                    -60 + 270 * cos(azimut) - largeur * abscisse * sin(azimut),
                    270 * sin(azimut) + largeur * abscisse * cos(azimut),
                    hauteur + largeur * altitude,
                )
                for abscisse, altitude in [
                    (-1, 0),
                    (-0.52, 0.045),
                    (-0.32, 0.161),
                    (-0.08, 0.14),
                    (0.11, 0.29),
                    (0.34, 0.26),
                    (0.54, 0.054),
                    (1, 0),
                ]
            ],
            mix(CREME, TERRE_CUITE, 0.217),
        )
    sky.face(
        [(97 - 0.82 * bas, 271 + 0.565 * bas, altitude) for bas, altitude in ring(0, 37, 15, 24)],
        tone(mix(CREME, OCRE, 0.32), 1.16),
    )
    sky.put("Voûte • nuages et soleil", "ciel", False)


ciel_du_matin()
