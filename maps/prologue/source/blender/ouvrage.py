from math import cos, pi, sin, sqrt
from mathutils import Vector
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
    email,
    plaque,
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
    # Les membrures proches de l'escalier ont leurs têtes de rivet apparentes.
    rivets = Piece()
    for z in (4.76, 5.19, 5.67):
        rivets.rivet((0.105, -3.84, z), (0, -1, 0), 0.069, mix(ACIER, ARDOISE))
    for y in (-2.74, -1.35, 0, 1.35, 2.74):
        rivets.rivet((0, y, 4.51), (0, 0, -1), 0.074, mix(ACIER, BEURRE, 0.32))
    module = rivets.put("Rivets des traverses", coll=False)
    for x in range(5, 61, 5):
        copie_liee(module, (x, 0, 0))
    prototypes = {}
    for abscisse in range(-205, 80, 15):
        key = (abscisse < -40, abscisse < -10 or abscisse >= 50, abscisse == -40)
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
    piece.main_courante((x1, ordonnee, altitude + 1.08), (x2, ordonnee, altitude + 1.08))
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

    # Pierres de rive moulurées et filet ocre continu sur les deux quais.
    dalle.aplat(0, 5, -3.59, -3.52, 6, OCRE)
    for indice in range(10):
        x = indice / 2
        dalle.aplat(x, x + 0.018, -3.52, -3.3, 6, joint)
        dalle.aplat(x + 0.018, x + 0.5, -3.52, -3.3, 6, BEURRE if indice % 2 else CREME)
    dalle.panel(2.5, -7.49, 4.64, 5, 0.91, ACIER)
    dalle.grid(0, 5, -7.57, -7.22, 4.64, 1, 1, LAVANDE)
    for sens in [-1, 1]:
        dalle.path(xz([(0, 5.09 + 0.39 * sens), (5, 5.09 - 0.39 * sens)], -7.625 + 0.045 * sens), 0.195, LAVANDE)
    dalle.panel(0.12, -7.76, 4.65, 0.21, 1.3, LAVANDE)
    repeter_quais(dalle.put("Dalles et poutre de rive", "coque"), 8, 0)
    gousset = Piece()
    for niveau in (4.78, 5.29, 5.82):
        gousset.rivet((0.12, -7.76, niveau), (0, -1, 0), 0.071, ACIER)
    montant = gousset.put("Rivets du longeron", coll=False)
    for indice in range(1, 8):
        copie_liee(montant, (5 * indice, 0, 0))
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
    ferme.pied_fonte(5, -7.16, 6, 0.204)
    # Fût en fonte tourné, astragale de laiton et chapiteau évasé.
    for z1, z2, r1, r2, teinte in [
        (6.24, 6.93, 0.102, 0.122, SAUGE),
        (6.93, 7.03, 0.122, 0.095, OCRE),
        (7.03, 9.04, 0.095, 0.088, FONTE),
        (9.04, 9.19, 0.088, 0.158, SAUGE),
        (9.19, 9.80, 0.158, 0.102, FONTE),
    ]:
        ferme.post(5, -7.16, z1, r1, z2 - z1, teinte, 8, r2, False)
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
    # Pannes du berceau et tirants en éventail. Les carreaux extérieurs
    # légèrement ambrés rythment les deux rives de la verrière.
    for y, z in (arc[1], arc[2], arc[4], arc[5]):
        depart = -5.4 + (y + 5.4) * 0.16
        ferme.path(yz([(depart, 9.56), (y, z - (0.144 if abs(y + 5.4) > 1 else 0.11))], 5), 0.067, mix(FONTE, ARDOISE, 0.24))
    for y in (-7.58, -3.22):
        ferme.beam((5, y, 9.51), (10, y, 9.51), 0.15, FONTE, 0.31)
    ferme.beam((5, -5.4, 10.64), (10, -5.4, 10.64), 0.128, SAUGE)
    for i, teinte in enumerate([OCRE, LAVANDE, BEURRE, BEURRE, LAVANDE, OCRE]):
        bande = arc[i:i + 2]
        vitrage.strip(yz(bande, 5), yz(bande, 10), mix(CREME, teinte, 0.39))
    clous = Piece()
    for y in (-7.33, -5.4, -3.47):
        clous.rivet((4.939, y, 9.54), (-1, 0, 0))
    repeter_quais(clous.put("Rivets des entraits", coll=False), 6, 5)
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
    # Les appuis du second quai reprennent les mêmes consoles.
    copie_liee(structure.put("Colonnes des quais"), (40, 0, 0), pi)
    # Frettes et goussets rivetés des piles métalliques.
    frettes = Piece()
    for z in (0.715, 3.98):
        frettes.box(5, -7.16, z, 0.58, 0.61, 0.16, ACIER, 0.035)
    for sens in (-1, 1):
        for z in (0.99, 1.34, 3.82, 4.26):
            frettes.rivet((5 + 0.20 * sens, -7.16, z), (sens, 0, 0), 0.075, ACIER)
            frettes.rivet((5, -7.16 + 0.215 * sens, z), (0, sens, 0), 0.075, ACIER)
    ref = frettes.put("Frettes et têtes rivetées", coll=False)
    copie_liee(ref, (15, 0, 0))
    copie_liee(ref, (40, 0, 0), pi)
    copie_liee(ref, (25, 0, 0), pi)
    structure = Piece()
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
    structure.put("Treillis du quai sud")
    structure = Piece()
    # Pile en retrait de l'axe visuel entre l'escalier et la bouche.
    structure.box(35.3, -5.35, 0, 1.56, 1.55, 0.65, BEURRE, omit=("-z",))
    for rang in range(6):
        niveau = 0.65 + rang * 3.41 / 6
        ton = mix(CREME, OCRE, (rang % 3) * 0.058)
        structure.box(35.3, -5.35, niveau, 1.16, 1.17, 3.41 / 6 - 0.025, ton, omit=("-z", "+z"))
        structure.box(35.3, -5.35, niveau + 3.41 / 6 - 0.025, 1.16, 1.17, 0.025,
                      mix(BEURRE, ZINC), omit=("-z", "+z"))
    structure.post(35.3, -5.35, 4.06, 0.83, 0.44, BEURRE, 8, 1.16, False)
    structure.box(35.3, -5.35, 4.5, 2.34, 2.35, 0.14, CREME)
    for sens in (-1, 1):
        structure.beam((35.3 + 0.06 * sens, -5.35, 4.64), (35.3 + 1.8 * sens, -5.35, 5.45), 0.23, ACIER)
        structure.beam((35.2, -5.35 + sens * 0.09, 4.66),
                       (35.2, -5.35 + sens * 1.95, 5.56), 0.258, ACIER)
    copie_liee(structure.put("Pile de rive et consoles"), (40, 0, 0), pi)
    structure = Piece()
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
            structure.main_courante((abscisse, sens * 3.35, 7), (abscisse, sens * 7.35, 7))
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
    # Nom de station à hauteur des fenêtres, en retrait des dossiers.
    station = Piece()
    for x in (6.06, 7.94):
        station.beam((x, -7.17, 6), (x, -7.17, 7.335), 0.078, FONTE)
    plaque(station, "PASSY", lambda x, z, d: (7 - x, -7.16 + d, 7.68 + z),
           2.20, 0.69, FONTE, ARDOISE, CREME)
    ref = station.put("Émail Passy", coll=False)
    for x in (17, 27, 33):
        copie_liee(ref, (x - 7, 0, 0))
    for x in (8, 23):
        copie_liee(ref, (x + 7, 0, 0), pi)

    for x, sens, mot in [(5.44, 1, "PASSY"), (34.60, -1, "SORTIE")]:
        support = Piece()
        for y in (-6.17, -4.63):
            support.beam((x, y, 9.11), (x, y, courbe(y) - 0.145), 0.076, FONTE)
        cadre = TERRE_CUITE if sens < 0 else FONTE
        support.put("Suspentes du cartouche", coll=False)
        panneau = Piece()
        plaque(panneau, mot, lambda u, v, d: (x + sens*d, -5.51 + sens*u, 8.72 + v),
               2.64, 0.78, cadre, BEURRE, ARDOISE)
        panneau.put("Cartouche " + mot, "lumiere" if sens < 0 else "decor", False)


cartouche_entree()


def bancs():
    structure = Piece()
    details = Piece()
    for i in range(3):
        teinte = mix(TERRE_CUITE, OCRE, [0.6, 0.33, 0.45][i])
        assise = rectangle_arrondi(0, -6.63 + i * 0.183, 2.43, 0.13, 0.042, 1)
        structure.solid(xy(assise, 6.40), xy(assise, 6.48), teinte)
        dossier = rectangle_arrondi(0, 6.64 + i * 0.175, 2.43, 0.12, 0.042, 1)
        structure.solid(xz(dossier, -6.755), xz(dossier, -6.84), teinte)
    for x in (-0.91, 0.91):
        # Profil découpé des piètements et accoudoir cintré entre les lattes.
        profil = [(-6.98, 6), (-6.77, 6), (-6.69, 6.28), (-6.38, 6.28),
                  (-6.31, 6), (-6.11, 6), (-6.26, 6.4), (-6.80, 6.4),
                  (-6.84, 7.03), (-6.93, 7.03), (-6.90, 6.34)]
        gauche, droite = yz(profil, x - 0.062), yz(profil, x + 0.062)
        structure.face(gauche[::-1], FONTE)
        structure.face(droite, FONTE)
        for i, point in enumerate(gauche):
            if i not in (1, 5, 7):  # Contacts du sol et de l'assise.
                structure.face([gauche[i-1], point, droite[i], droite[i-1]], FONTE)
        points = [(-6.23, 6.48), (-6.23, 6.666), (-6.314, 6.76), (-6.78, 6.76)]
        details.path(yz(points, x - 0.046), 0.082, FONTE, 0.092)
        for z in (6.64, 6.99):
            details.rivet((x, -6.755, z), (0, 1, 0), 0.043, BOIS)
    for modele in (structure.put("Banc de bois"), details.put("Accoudoirs et clous", coll=False)):
        modele.location.x += 7
        for x in (17, 27, 33):
            copie_liee(modele, (x - 7, 0, 0))
        for x in (8, 23):
            copie_liee(modele, (x + 7, 0, 0), pi)


bancs()


def distributeur():
    # Automate de fonte à manivelle, à l'écart de la zone d'embarquement.
    machine = Piece()
    carter = mix(TERRE_CUITE, BOIS, 0.23)
    machine.box(0, -6.72, 6, 1.02, 0.76, 0.18, ARDOISE, omit=("-z", "+z"))
    machine.box(0, -6.72, 6.15, 0.91, 0.65, 1.68, carter, 0.07)
    machine.box(0, -6.72, 7.77, 1.055, 0.81, 0.158, BOIS, 0.046)
    machine.put("Automate de tickets").location.x += 22.56

    accessoires = Piece()
    plaque(accessoires, "TICKETS", lambda x, z, d: (-x, -6.39 + d, 7.55 + z),
           0.886, 0.325, ARDOISE, BEURRE, ARDOISE)
    # Fente à monnaie, boutons, volet articulé et ticket de carton.
    accessoires.box(-0.15, -6.345, 7.15, 0.41, 0.10, 0.17, ARDOISE, omit=("-y", "+y"))
    email(accessoires, lambda x, z: (-0.15 - x, -6.295, 7.235 + z),
          [(-0.205,-0.085),(0.205,-0.085),(0.205,0.085),(-0.205,0.085)],
          [rectangle_arrondi(0, 0, 0.27, 0.05, 0.02, 1)], OCRE, ARDOISE)
    accessoires.box(0, -6.329, 6.762, 0.695, 0.132, 0.174, ARDOISE, omit=("-y", "-z"))
    accessoires.box(0, -6.25, 6.68, 0.74, 0.29, 0.082, OCRE, omit=("-y",))
    accessoires.face([(-0.13, -6.27, 6.88), (0.08, -6.27, 6.88),
                       (0.076, -6.15, 6.77), (-0.134, -6.15, 6.77)], CREME)
    for x in (-0.26, -0.07):
        accessoires.rivet((x, -6.395, 7.046), (0, 1, 0), 0.072, OCRE)
    cercle = ring(0.23, 7.19, 0.14, 12)
    accessoires.strip(xz(cercle, -6.395), xz(cercle, -6.319), BOIS, True)
    accessoires.strip(xz(cercle, -6.319), xz(ring(0.23, 7.19, 0.072, 12), -6.34), OCRE, True)
    accessoires.face(xz(ring(0.23, 7.19, 0.072, 12)[::-1], -6.34), BOIS)
    accessoires.beam((0.23, -6.29, 7.19), (0.11, -6.225, 7.005),
                      0.1, ARDOISE, 0.07, True)
    poignee = ring(0.11, 7.005, 0.062)
    accessoires.strip(xz(poignee, -6.21), xz(poignee, -6.121), BOIS, True)
    accessoires.face(xz(poignee[::-1], -6.121), OCRE)
    accessoires.put("Monnayeur et manivelle", coll=False).location.x += 22.56


distributeur()


def corbeilles():
    panier = Piece()
    panier.post(0, -6.71, 6, 0.255, 0.13, ARDOISE, 10, 0.206, False)
    panier.post(0, -6.71, 6.13, 0.206, 0.619, FONTE, 10, 0.288, False)
    panier.post(0, -6.71, 6.749, 0.288, 0.113, OCRE, 10, 0.301, False)
    interieur = ring(0, -6.71, 0.226, 10)
    panier.strip(xy(ring(0, -6.71, 0.301, 10), 6.862), xy(interieur, 6.862), SAUGE, True)
    panier.strip(xy(interieur, 6.862), xy(interieur, 6.52), BOIS, True)
    panier.face(xy(interieur, 6.52), ARDOISE)
    ref = panier.put("Corbeille à papiers")
    ref.location.x += 13
    for x in (19.15, 28.97, 36.49):
        copie_liee(ref, (x - 13, 0, 0))
    copie_liee(ref, (30, 0, 0), pi)


corbeilles()


def horloges():
    structure = Piece()
    y, z = -6.31, 8.69
    structure.beam((24.68, y, z + 0.5), (24.68, y, courbe(y)), 0.118, FONTE)
    structure.strip(yz(ring(y, z, 0.53, 24), 24.79), yz(ring(y, z, 0.53, 24), 24.57), FONTE, True)
    graduations = []
    for h in range(12):
        angle = pi * h / 6
        longueur = 0.106 if h % 3 == 0 else 0.064
        graduations.append([
            (r * sin(angle) + w * cos(angle), r * cos(angle) - w * sin(angle))
            for r, w in [(0.427, 0.022), (0.427, -0.022),
                         (0.427 - longueur, -0.022), (0.427 - longueur, 0.022)]
        ])
    # Les deux cadrans indiquent sept heures dix.
    for sens in (-1, 1):
        def cadran(u, v, d=0.16):
            return (24.68 + sens * d, y + sens * u, z + v)

        contour = ring(0, 0, 0.46, 24)
        structure.strip([cadran(u, v, 0.11) for u, v in ring(0, 0, 0.53, 24)],
                        [cadran(*p) for p in contour], OCRE, True)
        email(structure, cadran, contour, graduations, CREME, ARDOISE)
        for angle, longueur, d, teinte in [
            (pi / 3, 0.353, 0.22, TERRE_CUITE), (pi * 43 / 36, 0.261, 0.28, ARDOISE)
        ]:
            structure.face([
                cadran(r * sin(angle) + w * cos(angle), r * cos(angle) - w * sin(angle), d)
                for r, w in [(0, -0.041), (longueur, 0), (0, 0.041), (-0.08, 0)]
            ], teinte)
        moyeu = ring(0, 0, 0.05, 8)
        structure.strip([cadran(*p) for p in moyeu], [cadran(*p, 0.34) for p in moyeu], OCRE, True)
        structure.face([cadran(*p, 0.34) for p in moyeu], OCRE)
    ref = structure.put("Horloge à double cadran", coll=False)
    copie_liee(ref, (40, 0, 0), pi)


horloges()
zone("04 • Escalier")


def escalier_viaduc():
    # Les chants de quai et de palier forment la première contremarche.
    structure = Piece()
    nez = mix(BEURRE, OCRE, 0.57)
    for sens, y, z in [(1, -5.51, 6), (-1, -7.67, 3)]:
        x0 = 42.25 - 2.25 * sens
        for i in range(15):
            x = x0 + sens * i * 0.30
            h = z - i * 0.20
            if i:
                for bas, haut, couleur in [
                    (-0.20, -0.07, mix(ACIER, LAVANDE)),
                    (-0.07, 0, ARDOISE),
                ]:
                    structure.face(yz([
                        (y - sens, h + bas), (y + sens, h + bas),
                        (y + sens, h + haut), (y - sens, h + haut),
                    ], x), couleur)
            # La dernière marche basse fait déjà partie du pavage de la rue.
            if h > 0.201:
                pierre = mix(ZINC, CREME, 0.52 if i % 2 else 0.42)
                for debut, fin, teinte in [
                    (0, 0.21, pierre), (0.21, 0.24, ACIER), (0.24, 0.30, nez),
                ]:
                    a, b = sorted((x + debut * sens, x + fin * sens))
                    structure.aplat(a, b, y - 1, y + 1, h - 0.2, teinte)
        structure.strip(
            [(x0, y + sens, z - 0.34), (x0 + 4.5 * sens, y + sens, z - 3.34)],
            [(x0, y - sens, z - 0.34), (x0 + 4.5 * sens, y - sens, z - 3.34)],
            ACIER,
        )

    # Deux rampes par volée. Chaque arcade suit la pente du limon.
    rampe = Piece()
    ferrures = Piece()
    rampe.beam((40, 0, 5.85), (44.5, 0, 2.85), 0.15, ACIER, 0.447, True)
    rampe.beam((40, 0, 6.25), (44.5, 0, 3.25), 0.12, FONTE, 0.075, True)
    rampe.main_courante((40, 0, 7.015), (44.5, 0, 4.015))
    for i in range(15):
        x = 40 + i * 0.30
        h = 6 - i * 0.20
        if i:
            rampe.post(x, 0, h + 0.01, 0.044, 1.00, FONTE, 5, caps=False)
        for cote in (-1, 1):
            ferrures.rivet((x + 0.15, cote * 0.075, h - 0.26), (0, cote, 0), 0.048, LAVANDE)
        profil = [(x + dx, h - 0.06 - dx * 2 / 3 + dz)
                  for dx, dz in [(0.025, 0.74), (0.08, 0.9), (0.15, 0.97),
                                 (0.22, 0.9), (0.275, 0.74)]]
        ferrures.strip(xz(profil, 0), xz([(xx, zz + 0.06) for xx, zz in profil], 0), FONTE)
        if i % 3 == 1:
            ferrures.face(xz([(x + 0.15, h + 0.64), (x + 0.06, h + 0.47),
                              (x + 0.15, h + 0.27), (x + 0.24, h + 0.47)], 0), OCRE)
            ferrures.face(xz([profil[2], (x + 0.13, h + 0.64), (x + 0.17, h + 0.64)], 0), FONTE)
    for modele in (rampe.put("Limon et rampe"), ferrures.put("Arcades et rivets", coll=False)):
        modele.location.y -= 4.54
        copie_liee(modele, (0, -1.94, 0))
        for y in (-6.70, -8.64):
            copie_liee(modele, (84.5, y - 4.54, -3), pi)

    structure.box(45.54, -6.59, 2.7, 2.08, 4.4, 0.3, ZINC)
    rampes = Piece()
    for y in [-4.54, -8.64]:
        balustrade(rampes, 44.64, 46.45, y, 3, 5)
        structure.pied_fonte(46.19, y, 0, 0.29)
        structure.post(46.19, y, 0.24, 0.145, 2.17, FONTE, 8, 0.109, False)
        structure.post(46.19, y, 2.41, 0.109, 0.29, FONTE, 8, 0.31, False)
        structure.beam((46.19, y, 1.94), (45.28, y, 2.7), 0.123, FONTE)
        for x in [44.5, 46.54]:
            rampes.post(x, y, 3, 0.13, 1.17, FONTE, 7, 0.11, False)
            rampes.rivet((x, y, 4.17), (0, 0, 1), 0.129)
    rampes.post(44.5, -6.59, 2.9, 0.176, 1.28, FONTE, 8, 0.2, False)
    rampes.rivet((44.5, -6.59, 4.18), (0, 0, 1), 0.21)
    for y1, y2 in [(-4.51, -3.31), (-7.33, -6.51)]:
        rampes.main_courante((40, y1, 7.08), (40, y2, 7.08))
        for i in range(4):
            axe = y1 + 0.21 + i * (y2 - y1 - 0.42) / 3
            rampes.beam((40, axe, 6), (40, axe, 7.02), 0.062, SAUGE)
    rampes.main_courante((46.54, -8.64, 4.08), (46.54, -4.54, 4.08))
    for i in range(1, 14):
        axe = -8.64 + i * 4.1 / 14
        rampes.beam((46.54, axe, 3), (46.54, axe, 4.02), 0.058, SAUGE)
    structure.put("Deux volées et palier", "coque")
    rampes.put("Rampes de fonte")
    borne = Piece()
    borne.pied_fonte(40, -4.54, 6, 0.21)
    borne.post(40, -4.54, 6.24, 0.105, 0.925, FONTE, 8, 0.123, False)
    borne.post(40, -4.54, 7.165, 0.123, 0.10, OCRE, 8, 0.166, False)
    borne.post(40, -4.54, 7.265, 0.166, 0.12, nez, 8, 0.045, False)
    borne.rivet((40, -4.54, 7.385), (0, 0, 1), 0.048)
    modele = borne.put("Boules de départ")
    for dy, dz in [(-1.94, 0), (-2.16, -6), (-4.10, -6)]:
        copie_liee(modele, (0, dy, dz))


escalier_viaduc()
