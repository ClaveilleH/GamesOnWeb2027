from math import cos, pi, sin, sqrt
from mathutils import Vector
from atelier import (
    ACIER,
    ARDOISE,
    BEURRE,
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
    rectangle_arrondi,
    ring,
    tone,
    xy,
    xz,
    yz,
    zone,
)

zone("02 • Viaduc")


# Abscisse curviligne. À l'ouest la tangente tourne sur un rayon de 105 m.
def voie(abscisse, ordonnee=0, altitude=0):
    bord_lateral = max(0, (-115 - abscisse) / 105)
    return Vector(
        (
            max(-115, abscisse) - (105 + ordonnee) * sin(bord_lateral),
            (105 + ordonnee) * cos(bord_lateral) - 105,
            altitude,
        )
    )


def travee(abscisse, nom_piece):
    piece = Piece()

    def line(ordonnee, altitude):
        return [voie(indice, ordonnee, altitude) for indice in [abscisse, abscisse + 15]]

    piece.strip(line(-3.39, 4.76), line(3.39, 4.76), mix(ACIER, LAVANDE, 0.19))
    piece.strip(line(3.39, 4.68), line(-3.39, 4.68), mix(ZINC, BEURRE, 0.32))
    if abscisse >= -40:
        for indice in range(6):
            axe = abscisse + indice * 2.5 + (0.18 if abscisse == -40 and indice == 0 else 0)
            piece.box(axe, 0, 4.51, 0.21, 6, 0.17, ACIER, omit=("+z", "-y", "+y"))
    for sens in [-1, 1]:
        for ordonnee in [1.7 - 0.72, 1.7 + 0.72]:
            piece.strip(
                line(sens * ordonnee - 0.069, 5),
                line(sens * ordonnee + 0.069, 5),
                mix(TERRE_CUITE, ARDOISE, 0.58),
            )
            piece.strip(line(sens * ordonnee, 4.76), line(sens * ordonnee, 4.997), ACIER)
        nombre = 6 if abscisse < -40 else 9
        for indice in range(nombre):
            piece.face(
                [
                    voie(abscisse + indice * 15 / nombre + decalage, sens * ordonnee, 4.85)
                    for decalage, ordonnee in [(0, 0.46), (0.26, 0.46), (0.26, 2.95), (0, 2.95)]
                ],
                mix(ARDOISE, TERRE_CUITE, 0.13),
            )
        ordonnee = sens * 3.39

        def side(path, dy=0):
            return [
                voie(abscisse + indice, ordonnee + sens * dy, altitude) for indice, altitude in path
            ]

        def band(path, hauteur, couleur, dy=0):
            piece.strip(
                side(path, dy),
                side([(indice, altitude + hauteur) for indice, altitude in path], dy),
                couleur,
            )

        # L'âme s'épaissit à l'aplomb des piles, sans empiéter sur le gabarit routier.
        bas = 2.15 if abscisse < -40 else 4.51
        haut = 5.81
        divisions = (0, 0.9, 3.8, 7.5, 11.2, 14.1, 15) if abscisse < -40 else (0, 2, 7.5, 13, 15)
        cintre = [
            (
                position,
                bas
                + ((3.91 if abscisse < -40 else 4.65) - bas)
                * sqrt(max(0, 1 - ((position - 7.5) / 7.5) ** 2)),
            )
            for position in divisions
        ]
        piece.strip(
            side(cintre), side([(position, haut) for position in divisions]), mix(ACIER, ZINC, 0.53)
        )
        band(cintre, 0.19, ZINC, 0.09)
        band([(0, haut - 0.13), (15, haut - 0.13)], 0.16, ZINC, 0.36)
        if abscisse < -40 and sens < 0:
            # Sous-face visible depuis les rues basses.
            piece.strip(side(cintre), side(cintre, -0.28), ACIER)
            band([(0, 4.52), (15, 4.52)], 0.143, ZINC, 0.09)
        # La face extérieure nord du faubourg tourne le dos aux voies.
        for debut in (() if abscisse < -40 and sens > 0 else (0, 5, 10)):
            band([(debut, 4.76), (debut + 5, 5.54)], 0.183, mix(ZINC, LAVANDE, 0.64), 0.18)
            band([(debut, 5.54), (debut + 5, 4.76)], 0.183, mix(ZINC, LAVANDE, 0.64), 0.27)
            band([(debut, 4.66), (debut + 0.21, 4.66)], 1.12, mix(LAVANDE, ZINC, 0.25), 0.45)
        if abscisse >= -40:
            piece.strip(
                line(ordonnee, 4.51), line(ordonnee - sens * 0.39, 4.51), mix(ZINC, LAVANDE, 0.53)
            )
        if abscisse < -10 or abscisse >= 50:
            band([(0, 6.37), (15, 6.37)], 0.085, ZINC)
            for montant in range(8):
                debut = montant * 15 / 8
                band([(debut, 5.81), (debut + 0.09, 5.81)], 0.56, ZINC)
    return piece.put(nom_piece, "coque")


def assembler_viaduc():
    prototypes = {}
    for abscisse in range(-205, 80, 15):
        key = (abscisse < -40, abscisse < -10 or abscisse >= 50)
        if abscisse >= -115 and key in prototypes:
            ref, debut_modele = prototypes[key]
            copie_liee(ref, (abscisse - debut_modele, 0, 0))
        else:
            objet = travee(abscisse, "Travée à croisillons")
            if abscisse >= -115:
                prototypes[key] = objet, abscisse
        if abscisse == -40:
            continue
        for sens in [-1, 1]:
            tall = abscisse < -40
            if tall not in prototypes:
                structure = Piece()
                pied = -12 if tall else 0
                sommet = 1.86 if tall else 3.78

                def section(dim, altitude):
                    return xy(
                        [
                            (largeur * dim, profondeur * dim * 0.9)
                            for largeur, profondeur in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                        ],
                        altitude,
                    )

                structure.strip(section(1.19, pied), section(1.09, pied + 0.87), BEURRE, True)
                structure.strip(section(1.09, pied + 0.87), section(0.96, pied + 0.98), CREME, True)
                assises = 1 if tall else 2
                for niveau in range(assises):

                    def assise(indice):
                        return section(
                            0.96 - indice * 0.17 / assises,
                            pied + 0.98 + (sommet - pied - 0.98) * indice / assises,
                        )

                    structure.strip(
                        assise(niveau),
                        assise(niveau + 1),
                        tone(CREME, [0.96, 1, 0.94, 0.995][niveau]),
                        True,
                    )
                structure.strip(section(0.79, sommet), section(1.27, sommet + 0.4), BEURRE, True)
                structure.strip(
                    section(1.27, sommet + 0.4), section(1.27, sommet + 0.62), CREME, True
                )
                structure.strip(section(0.99, sommet + 0.62), section(1.37, 4.64), ZINC, True)
                objet = structure.put("Pile de calcaire", "coque")
                prototypes[tall] = objet
            else:
                objet = copie_liee(prototypes[tall], (0, 0, 0))
            objet.location = voie(abscisse, 2.47 * sens, -12 if tall else 0)
            objet.rotation_euler.z = max(0, (-115 - abscisse) / 105)


assembler_viaduc()
zone("03 • Station")


def balustrade(piece, x1, x2, ordonnee, altitude, nombre):
    piece.beam((x1, ordonnee, altitude + 1.08), (x2, ordonnee, altitude + 1.08), 0.12, FONTE)
    piece.beam((x1, ordonnee, altitude + 0.14), (x2, ordonnee, altitude + 0.14), 0.12, FONTE, 0.07)
    largeur = (x2 - x1) / nombre
    for indice in range(nombre):
        abscisse = x1 + indice * largeur
        piece.panel(abscisse, ordonnee, altitude, 0.064, 1.08, FONTE)
        # L'arc s'arrête sur le chant du montant, dans le même plan.
        profil = [
            (abscisse + 0.032, 0.72),
            (abscisse + largeur * 0.21, 0.92),
            (abscisse + largeur * 0.5, 0.99),
            (abscisse + largeur * 0.79, 0.92),
            (abscisse + largeur - 0.032, 0.72),
        ]
        piece.strip(
            xz([(x, altitude + z - 0.027) for x, z in profil], ordonnee),
            xz([(x, altitude + z + 0.027) for x, z in profil], ordonnee),
            FONTE,
        )


def repeter_quais(module, nombre, debut):
    for indice in range(nombre):
        if indice:
            copie_liee(module, (5 * indice, 0, 0))
        copie_liee(module, (2 * debut + 5 * indice + 5, 0, 0), pi)


def quai():
    dalle = Piece()
    # Joints longitudinaux continus et joints transversaux entre deux
    # rangées. Le carrelage s’arrête au pied de la bande de rive.
    joint = mix(ZINC, TERRE_CUITE, 0.35)
    for colonne in range(5):
        dalle.aplat(colonne, colonne + 0.02, -7.5, -3.59, 6, joint)
        for rangee in range(4):
            bas = -7.5 + rangee * 1.05
            dalle.aplat(colonne + 0.02, colonne + 1, bas, bas + 0.02, 6, joint)
            dalle.grid(colonne + 0.02, colonne + 1, bas + 0.02, min(bas + 1.05, -3.59),
                       6, 1, 1, mix(BEURRE, TERRE_CUITE, 0.255), 0.055)
    dalle.grid(0, 5, -7.5, -3.3, 5.55, 1, 1, mix(ZINC, BEURRE, 0.31))
    dalle.panel(2.5, -3.3, 5.55, 5, 0.45, BEURRE, True)
    dalle.panel(2.5, -7.5, 5.55, 5, 0.45, ZINC)
    for abscisse in (0.50, 3.00):
        dalle.box(abscisse, -5.36, 5.21, 0.21, 4.12, 0.34, ACIER, omit=("+z", "-y", "+y"))

    dalle.grid(0, 5, -3.59, -3.3, 6.005, 3, 1, mix(BEURRE, TERRE_CUITE, 0.28))
    dalle.panel(2.5, -7.49, 4.64, 5, 0.91, ACIER)
    dalle.grid(0, 5, -7.57, -7.22, 4.64, 1, 1, LAVANDE)
    for sens in [-1, 1]:
        dalle.path(xz([(0, 5.09 + 0.39 * sens), (5, 5.09 - 0.39 * sens)], -7.625 + 0.045 * sens), 0.195, LAVANDE)
    dalle.panel(0.12, -7.76, 4.65, 0.21, 1.3, LAVANDE)
    repeter_quais(dalle.put("Dalles et poutre de rive", "coque"), 8, 0)
    balustres = Piece()
    balustrade(balustres, 0, 5, -7.425, 6, 7)
    sud = balustres.put("Balustres")
    for indice in range(1, 8):
        copie_liee(sud, (5 * indice, 0, 0))
    nord = Piece()
    balustrade(nord, 0, 5, -7.425, 6, 4)
    modele = nord.put("Balustres du quai nord")
    modele.rotation_euler.z = pi
    modele.location.y *= -1
    for indice in range(1, 8):
        copie_liee(modele, (5 * indice, 0, 0))


quai()


def courbe(ordonnee):
    return 10.64 - 1.11 * ((ordonnee + 5.4) / 2.17) ** 2


def marquise():
    ferme = Piece()
    vitrage = Piece()
    arc = [
        (largeur, courbe(largeur)) for largeur in [-7.58, -6.91, -6.17, -5.4, -4.63, -3.89, -3.22]
    ]
    for hauteur, rayon, longueur, teinte in [
        (6, 0.175, 0.42, FONTE),
        (6.42, 0.125, 0.51, SAUGE),
        (6.93, 0.155, 0.1, FONTE),
        (7.03, 0.095, 2.01, FONTE),
        (9.04, 0.158, 0.15, SAUGE),
        (9.19, 0.114, 0.61, FONTE),
    ]:
        ferme.post(5, -7.16, hauteur, rayon, longueur, teinte, 4, caps=False)
    ferme.path(xz([(5, 8.64), (5.27, 9.12), (5.65, 9.40), (6.26, 9.55)], -7.16), 0.095, FONTE)
    ferme.strip(xz(ring(5.31, 9.32, 0.196, 6), -7.23), xz(ring(5.31, 9.32, 0.129, 6), -7.23), FONTE, True)
    ferme.path(yz([(-7.16, 8.64), (-6.93, 9.07), (-6.62, 9.38), (-6, 9.55)], 5.13), 0.107, FONTE)
    for largeur, rayon in [(-6.84, 0.186), (-6.49, 0.103)]:
        ferme.strip(
            yz(ring(largeur, 9.33, rayon, 6), 5.20),
            yz(ring(largeur, 9.33, rayon - 0.049, 6), 5.20),
            FONTE,
            True,
        )
    ferme.path(yz(arc, 5), 0.18, FONTE)
    ferme.path(yz(arc, 7.5), 0.115, SAUGE)
    for position in (6.25, 8.75):
        ferme.path(yz(arc, position), 0.095, FONTE)
    ferme.strip(
        yz(ring(-6.096, 9.708, 0.137, 6), 5.20), yz(ring(-6.096, 9.708, 0.082, 6), 5.20), FONTE, True
    )
    ferme.beam((5, -7.58, 9.54), (5, -3.22, 9.54), 0.122, FONTE)
    for largeur, hauteur in arc:
        ferme.strip(
            [(5, largeur, hauteur), (10, largeur, hauteur)],
            [(5, largeur, hauteur - 0.145), (10, largeur, hauteur - 0.145)],
            FONTE,
        )
    vitrage.strip(yz(arc, 5), yz(arc, 10), mix(CREME, TERRE_CUITE, 0.139))
    repeter_quais(ferme.put("Console à anneaux et arbalétrier"), 6, 5)
    repeter_quais(vitrage.put("Verrière bombée", "verriere", False), 6, 5)
    for bout, sens in ((5, -1), (35, 1)):
        bois = Piece()
        verre = Piece()
        # Le tympan est en retrait derrière le meneau et le cintre.
        verre.face(yz(arc, bout + sens * 0.12), mix(CREME, TERRE_CUITE, 0.139))
        bois.path(yz(arc, bout + sens * 0.29), 0.156, FONTE)
        for largeur, hauteur in arc[1:-1]:
            axe = bout + sens * 0.205
            bois.beam((axe, largeur, 9.54), (axe, largeur, hauteur), 0.061, SAUGE)
        if bout == 35:
            bois.post(35, -7.16, 6, 0.118, 3.81, FONTE, caps=False)
            bois.beam((35, -7.58, 9.54), (35, -3.22, 9.54), 0.122, FONTE)
        for element in (bois.put("Pignon cintré"), verre.put("Tympan de verre", "verriere", False)):
            copie_liee(element, (40, 0, 0), pi)


marquise()


def appuis():
    structure = Piece()
    for abscisse in [5, 20]:
        structure.box(abscisse, -5.35, 5.28, 0.6, 3.94, 0.32, FONTE, omit=("+y",))
        axe_lateral = -7.16
        structure.box(abscisse, axe_lateral, 0, 0.4, 0.43, 5.42, FONTE, omit=("-z", "+z"))
        structure.box(abscisse, axe_lateral, 0, 0.66, 0.68, 0.65, BEURRE, omit=("-z",))
        structure.beam((abscisse, axe_lateral, 4.53), (abscisse, -5.26, 5.35), 0.24, FONTE)
    # Face intérieure du treillis visible depuis la bouche. Deux croix par travée.
    for indice in range(8):
        debut = 20 + indice * 2.5
        for sens in (-1, 1):
            points = [(debut, 5.09 + 0.39 * sens), (debut + 2.5, 5.09 - 0.39 * sens)]
            structure.path(xz(points, -7.28 + 0.04 * sens), 0.14, LAVANDE)
        structure.panel(debut + 0.09, -7.075, 4.65, 0.18, 0.91, LAVANDE, True)
    # Contreventement horizontal sur les deux travées de la bouche.
    for debut in (20, 25, 30, 35):
        for sens in (-1, 1):
            structure.beam(
                (debut + 0.04, -5.54 + sens * 1.6, 4.94 + sens * 0.09),
                (debut + 4.96, -5.54 - sens * 1.6, 4.94 + sens * 0.09),
                0.14,
                mix(LAVANDE, ZINC, 0.24),
                0.108,
            )
    # Pile de rive et évasement de la console, visibles depuis la bouche.
    structure.box(35.3, -7.03, 0, 1.56, 1.55, 0.65, BEURRE, omit=("-z",))
    structure.box(35.3, -7.03, 0.65, 1.16, 1.17, 3.41, CREME, omit=("-z",))
    for rang in range(1, 6):
        niveau = 0.65 + rang * 3.41 / 6
        structure.panel(35.3, -6.355, niveau, 1.16, 0.022, mix(BEURRE, ZINC))
        structure.face(yz([(-7.615, niveau), (-6.445, niveau), (-6.445, niveau + 0.022),
                           (-7.615, niveau + 0.022)], 34.63), mix(BEURRE, ZINC))
    structure.post(35.3, -7.03, 4.06, 0.83, 0.44, BEURRE, 8, 1.16, False)
    structure.box(35.3, -7.03, 4.5, 1.93, 1.87, 0.14, CREME, omit=("+z",))
    for sens in (-1, 1):
        structure.beam((35.3 + 0.06 * sens, -7.03, 4.64), (35.3 + 1.8 * sens, -7.03, 5.45), 0.23, ACIER)
    for abscisse in [0, 40]:
        for cote in (-1, 1):
            structure.face(
                yz(
                    [(cote * 3.3, 5.55), (cote * 7.5, 5.55), (cote * 7.5, 6), (cote * 3.3, 6)],
                    abscisse,
                ),
                BEURRE,
            )
        for sens in [-1, 1]:
            if abscisse == 40 and sens < 0:
                continue
            structure.beam((abscisse, sens * 3.35, 7), (abscisse, sens * 7.35, 7), 0.12, FONTE)
            for indice in range(10):
                milieu = sens * (3.46 + 0.41 * indice)
                structure.face(
                    yz(
                        [
                            (milieu - 0.037, 6),
                            (milieu + 0.037, 6),
                            (milieu + 0.037, 7),
                            (milieu - 0.037, 7),
                        ],
                        abscisse,
                    ),
                    SAUGE,
                )
    structure.put("Appuis et retours")


appuis()


def cartouche_entree():
    structure = Piece()
    for ordonnee in [-5.64, -4.04]:
        structure.beam(
            (0.32, ordonnee, 9.08), (0.32, ordonnee, courbe(ordonnee - 0.69)), 0.076, FONTE
        )
    structure.solid(
        yz(rectangle_arrondi(-4.84, 8.71, 2.4, 0.74, 0.15, 1), 0.26),
        yz(rectangle_arrondi(-4.84, 8.71, 2.4, 0.74, 0.15, 1), 0.38),
        FONTE,
    )
    for abscisse in [0.19, 0.45]:
        structure.face(yz(rectangle_arrondi(-4.84, 8.71, 2.23, 0.59, 0.14, 1), abscisse), BEURRE)
    structure.put("Cartouche de tête", "decor", False).location += Vector((5.12, -0.69, 0))


cartouche_entree()


def bancs():
    structure = Piece()
    # Les lattes reposent sur les pieds, leur dessous est invisible.
    for indice in range(3):
        bord = -6.635 + 0.18 * indice
        structure.grid(-1.215, 1.215, bord, bord + 0.17, 6.522, 1, 1, OCRE)
        structure.panel(0, bord + 0.17, 6.434, 2.43, 0.088, OCRE, True)
        structure.box(
            0, -6.758, 6.58 + indice * 0.175, 2.43, 0.085, 0.152, mix(TERRE_CUITE, OCRE, 0.52), omit=("-z",) if indice else ()
        )
    for abscisse in [-0.91, 0.91]:
        structure.box(abscisse, -6.385, 6, 0.12, 0.43, 0.45, FONTE, omit=("-z",))
        structure.box(abscisse, -6.93, 6.4, 0.09, 0.08, 0.68, FONTE)
    bench = structure.put("Banc de bois")
    bench.location.x += 7
    for abscisse in (16, 26, 34):
        copie_liee(bench, (abscisse - 7, 0, 0))
    for abscisse in (9, 25):
        copie_liee(bench, (abscisse + 7, 0, 0), pi)


bancs()


def horloges():
    structure = Piece()
    for ordonnee in [-5.64, -4.04]:
        structure.beam((35, ordonnee, 9.01), (35, ordonnee, courbe(ordonnee)), 0.076, FONTE)
    structure.solid(
        yz(rectangle_arrondi(-4.84, 8.62, 2.21, 0.78, 0.13, 1), 34.94),
        yz(rectangle_arrondi(-4.84, 8.62, 2.21, 0.78, 0.13, 1), 35.06),
        FONTE,
    )
    for sens in [-1, 1]:
        structure.face(
            yz(rectangle_arrondi(-4.84, 8.62, 2.07, 0.64, 0.12, 1), 35 + sens * 0.13), BEURRE
        )
    structure.beam((30, -5.71, 9.18), (30, -5.71, courbe(-5.71)), 0.095, FONTE)
    structure.solid(
        yz(ring(-5.71, 8.65, 0.53, 16), 29.9), yz(ring(-5.71, 8.65, 0.53, 16), 30.1), FONTE
    )
    for sens in [-1, 1]:
        structure.face(yz(ring(-5.71, 8.65, 0.45, 16), 30 + sens * 0.17), CREME)
    ref = structure.put("Horloge et cartouche", "decor", False)
    ref.location.x -= 0.34
    copie_liee(ref, (-20, 0, 0))


horloges()
zone("04 • Escalier")


def escalier_viaduc():
    structure = Piece()
    rampes = Piece()
    for sens, ordonnee, altitude in [(1, -5.51, 6), (-1, -7.67, 3)]:
        abscisse = 42.25 - 2.25 * sens
        for indice in range(15):
            horizontal = abscisse + sens * indice * 0.3
            hauteur = altitude - indice * 0.2
            teinte = mix(ZINC, CREME, 0.38 if indice % 2 else 0.21)
            if indice or sens < 0:
                structure.strip(
                    yz([(ordonnee - 1, hauteur), (ordonnee - 1, hauteur - 0.2)], horizontal),
                    yz([(ordonnee + 1, hauteur), (ordonnee + 1, hauteur - 0.2)], horizontal),
                    teinte,
                )
            gauche = min(horizontal, horizontal + 0.3 * sens)
            # La dernière marche basse fait déjà partie du pavage de la rue.
            if hauteur > 0.201:
                structure.aplat(gauche, gauche + 0.065, ordonnee - 1, ordonnee + 1, hauteur - 0.2, ARDOISE)
                structure.aplat(gauche + 0.065, gauche + 0.3, ordonnee - 1, ordonnee + 1, hauteur - 0.2, teinte)
        for bord_lateral in [-1, 1]:
            axe_lateral = ordonnee + bord_lateral * 0.9785
            for dz, largeur, couleur in [
                (-0.149, 0.15, ACIER),
                (0.96, 0.12, FONTE),
                (0.23, 0.12, FONTE),
            ]:
                rampes.beam(
                    (abscisse, axe_lateral, altitude + dz),
                    (abscisse + 4.5 * sens, axe_lateral, altitude - 3 + dz),
                    largeur,
                    couleur,
                    0.447 if dz < 0 else (0.055 if dz < 0.5 else 0.103),
                    True,
                )
            for indice in range(16):
                horizontal = abscisse + sens * indice * 0.3
                hauteur = altitude - indice * 0.2
                rampes.panel(horizontal, axe_lateral, hauteur - 0.23, 0.056, 1.22, FONTE)
        structure.strip(
            [
                (abscisse, ordonnee - 1, altitude - 0.34),
                (abscisse + 4.5 * sens, ordonnee - 1, altitude - 3.34),
            ],
            [
                (abscisse, ordonnee + 1, altitude - 0.34),
                (abscisse + 4.5 * sens, ordonnee + 1, altitude - 3.34),
            ],
            ACIER,
        )
        rampes.put("Lisses et rampes " + ("hautes" if sens > 0 else "basses"))
        rampes = Piece()
    structure.box(45.54, -6.59, 2.7, 2.08, 4.4, 0.3, ZINC, omit=("-x",))
    for ordonnee in [-4.54, -8.64]:
        balustrade(rampes, 44.64, 46.45, ordonnee, 3, 5)
        structure.box(46.19, ordonnee, 0, 0.26, 0.26, 2.7, FONTE, omit=("-z", "+z"))
        if ordonnee < -6:
            rampes.post(40, ordonnee, 0, 0.145, 1.08, FONTE, 7, caps=False)
    for bord in [-4.54, -6.48]:
        rampes.post(40, bord, 6, 0.15, 1.09, SAUGE, 7, caps=False)
        rampes.post(40, bord, 7.09, 0.075, 0.138, OCRE, 7, 0.166, False)
        rampes.post(40, bord, 7.228, 0.166, 0.14, OCRE, 7, 0.052, False)
    for y1, y2 in [(-4.51, -3.31), (-7.33, -6.51)]:
        rampes.beam((40, y1, 7), (40, y2, 7), 0.13, FONTE)
        for indice in range(4):
            axe = y1 + 0.21 + indice * (y2 - y1 - 0.42) / 3
            rampes.beam((40, axe, 6), (40, axe, 6.935), 0.062, SAUGE)
    rampes.beam((46.54, -8.64, 4), (46.54, -4.54, 4), 0.13, FONTE)
    for indice in range(14):
        rampes.beam(
            (46.54, -8.64 + indice * 0.31, 3), (46.54, -8.64 + indice * 0.31, 3.935), 0.058, SAUGE
        )
    structure.put("Deux volées et palier", "coque")
    rampes.put("Rampes de fonte")


escalier_viaduc()
