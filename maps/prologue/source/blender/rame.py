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
    creer_objet,
    mix,
    rectangle_arrondi,
    ring,
    xy,
    xz,
    yz,
    zone,
)

zone("01 • Rame")
rame = creer_objet("rame", loc=(20, -1.7, 6))
rame["animated"] = True
arriere = creer_objet("Voiture arrière", loc=(-6.35, 0, 0), parent=rame)
avant = creer_objet("Voiture avant", loc=(6.35, 0, 0), parent=rame)
spawn = creer_objet("spawn", loc=(16.8, -1.7, 6))
spawn["spawn"] = True


def fixer_voiture(element, label, mat="decor", coll=True):
    return element.put(label, mat, coll, arriere)


vitres = Piece()
poignees = Piece()
phares = Piece()
voute = [
    (-1.55, 2.41),
    (-1.46, 2.59),
    (-1.16, 2.75),
    (-0.78, 2.8),
    (0.78, 2.8),
    (1.16, 2.75),
    (1.46, 2.59),
    (1.55, 2.41),
]


toiture = [
    (-1.55, 2.41),
    (-1.51, 2.62),
    (-1.37, 2.81),
    (-1.14, 2.94),
    (-0.74, 3.015),
    (0, 3.04),
    (0.74, 3.015),
    (1.14, 2.94),
    (1.37, 2.81),
    (1.51, 2.62),
    (1.55, 2.41),
]


def plancher_et_pavillon():
    structure = Piece()
    structure.box(0, 0, -0.23, 11.6, 3.1, 0.23, FONTE, omit=("+z",))
    # Les filets et les seuils font partie du calepinage du plancher.
    sol = mix(mix(TERRE_CUITE, CREME, 0.14), LAVANDE, 0.22)
    structure.grid(-5.8, 5.8, -0.77, 0.77, 0, 10, 1, sol, 0.026)
    structure.grid(-5.8, 5.8, 0.79, 1.55, 0, 10, 1, sol, 0.026)
    structure.grid(-5.8, 5.8, -1.37, -0.79, 0, 10, 1, sol, 0.026)
    for x1, x2 in [(-5.8, -3.89), (-2.41, 2.41), (3.89, 5.8)]:
        structure.aplat(x1, x2, -1.55, -1.37, 0, sol)
    for cote_caisse in [-1, 1]:
        structure.aplat(-5.8, 5.8, cote_caisse * 0.77, cote_caisse * 0.79, 0, BOIS)
        structure.box(0, cote_caisse * 1.51, 2.25, 11.6, 0.08, 0.19, CREME, omit=("+z",))
        structure.box(0, cote_caisse * 1.51, 2.44, 11.6, 0.13, 0.06, BEURRE)
        for abscisse in [-3.15, 3.15]:
            if cote_caisse == 1:
                for indice in [-1, 1]:
                    centre_baie = abscisse + indice * 0.37
                    structure.panel(centre_baie, 1.47, 0, 0.74, 0.89, mix(CREME, TERRE_CUITE, 0.23))
                    structure.panel(centre_baie, 1.55, 0, 0.74, 0.89, SAUGE, True)
                    path = rectangle_arrondi(centre_baie, 1.51, 0.49, 1.24, 0.15)
                    frame = rectangle_arrondi(centre_baie, 1.57, 0.733, 1.36, 0.002)
                    structure.strip(
                        xz(frame, 1.55), xz(path, 1.48), mix(CREME, TERRE_CUITE, 0.22), True
                    )
                    vitres.face(xz(path, 1.48), mix(BEURRE, OCRE, 0.5))
            else:
                structure.aplat(abscisse - 0.74, abscisse + 0.74, -1.55, -1.37, 0.024, OCRE)
                structure.panel(abscisse, -1.37, 0, 1.48, 0.024, OCRE, True)
                structure.panel(abscisse, -1.55, 0, 1.48, 0.024, OCRE)
    # Le bandeau central monte dans la voûte, au-dessus des nervures.
    plafond = voute[:4] + [(-0.29, 2.8), (-0.255, 2.836), (0.255, 2.836), (0.29, 2.8)] + voute[4:]
    structure.strip(yz(plafond, 5.8), yz(plafond, -5.8), CREME)
    structure.strip(yz(toiture, -5.8), yz(toiture, 5.8), mix(SAUGE, ZINC))
    for abscisse in range(-5, 6, 2):
        structure.strip(
            yz(
                [(ordonnee * 0.99, altitude - 0.065) for ordonnee, altitude in voute],
                abscisse + 0.055,
            ),
            yz(
                [(ordonnee * 0.99, altitude - 0.065) for ordonnee, altitude in voute],
                abscisse - 0.055,
            ),
            mix(BEURRE, ARDOISE, 0.18),
        )
    fixer_voiture(structure, "Pavillon, seuils et plancher")


plancher_et_pavillon()


def flanc_et_sieges(cote_caisse):
    structure = Piece()
    seat = Piece()
    for abscisse, largeur, nombre_baies in [(-4.845, 1.91, 1), (0, 4.82, 2), (4.845, 1.91, 1)]:
        structure.box(abscisse, cote_caisse * 1.51, 0, largeur, 0.08, 0.883, SAUGE, omit=("-z", "+z"))
        structure.box(abscisse, cote_caisse * 1.51, 0.883, largeur, 0.08, 0.054, TERRE_CUITE, omit=("-z", "+z"))
        for bord in [-1, 1]:
            # Chant du trumeau, les deux parements sont déjà portés par la baie.
            structure.face(
                yz(
                    [
                        (cote_caisse * 1.47, 0.937),
                        (cote_caisse * 1.55, 0.937),
                        (cote_caisse * 1.55, 2.25),
                        (cote_caisse * 1.47, 2.25),
                    ],
                    abscisse + bord * largeur / 2,
                ),
                BEURRE,
            )
        for indice in range(nombre_baies):
            centre_baie = abscisse + (indice - (nombre_baies - 1) / 2) * largeur / nombre_baies
            # baie traversante, feuillure biseautée
            segments = 4 if cote_caisse < 0 and not abscisse else 2
            points_coin = segments + 1
            cut = rectangle_arrondi(
                centre_baie, 1.505, largeur / nombre_baies - 0.55, 1.073, 0.303, segments
            )
            for face_mur in [1, -1]:
                ordonnee = cote_caisse * 1.51 + face_mur * 0.04
                rect = [
                    (centre_baie + horizontal * largeur / nombre_baies / 2, 1.5935 + sommet * 0.6565)
                    for horizontal, sommet in [(1, 1), (-1, 1), (-1, -1), (1, -1)]
                ]
                outer = rectangle_arrondi(
                    centre_baie, 1.505, largeur / nombre_baies - 0.36, 1.136, 0.342, segments
                )
                for rang, coin in enumerate(rect):
                    pts = [coin] + outer[points_coin * rang : points_coin * (rang + 1)]
                    structure.face(xz(pts, ordonnee), CREME)
                    structure.face(
                        xz(
                            [
                                coin,
                                outer[points_coin * (rang + 1) - 1],
                                outer[(points_coin * (rang + 1)) % len(outer)],
                                rect[(rang + 1) % 4],
                            ],
                            ordonnee,
                        ),
                        CREME,
                    )
                structure.strip(xz(outer, ordonnee), xz(cut, cote_caisse * 1.51), BEURRE, True)
            vitres.face(xz(cut, cote_caisse * 1.51), mix(BEURRE, OCRE, 0.5))
        seat.box(abscisse, cote_caisse * 1.14, 0, largeur - 0.35, 0.38, 0.33, FONTE, omit=("-z", "+z"))
        # Les bandes du siège se terminent contre la joue, sans débord.
        assise = largeur - 2 * (0.14 + 0.031)
        for rang in range(2 * nombre_baies):
            centre_baie = abscisse + (rang - (2 * nombre_baies - 1) / 2) * assise / (
                2 * nombre_baies
            )
            profile = [
                (0.79, 0.33),
                (1.40, 0.33),
                (1.40, 0.939),
                (1.33, 0.939),
                (1.285, 0.88),
                (1.21, 0.5),
                (0.815, 0.5),
                (0.76, 0.45),
            ]
            ends = [
                yz(
                    [(cote_caisse * ordonnee, altitude) for ordonnee, altitude in profile],
                    centre_baie + extremite * (assise / (4 * nombre_baies)),
                )
                for extremite in [-cote_caisse, cote_caisse]
            ]
            seat.strip(*ends, mix(SAUGE, BEURRE, 0.19 + 0.046 * (rang % 2)), True)
        for extremite in [-1, 1]:
            end = [(0.76, 0.33), (1.4, 0.33), (1.4, 1.06), (1.29, 1.06), (0.77, 0.68)]
            seat.solid(
                *[
                    yz(
                        [(cote_caisse * ordonnee, altitude) for ordonnee, altitude in end],
                        abscisse + extremite * (largeur / 2 - 0.14) + decalage * 0.031,
                    )
                    for decalage in [-cote_caisse, cote_caisse]
                ],
                mix(FONTE, SAUGE, 0.65),
            )
    fixer_voiture(structure, "Baies arrondies " + ("quai" if cote_caisse < 0 else "nord"))
    fixer_voiture(seat, "Banquettes sculptées")
    ordonnee = cote_caisse * 0.866
    poignees.panel(0, ordonnee, 2.48, 11.2, 0.05, mix(OCRE, ARDOISE, 0.32))
    for abscisse in [-5, -2, 2, 5]:
        poignees.panel(abscisse, ordonnee, 2.53, 0.036, 0.24, BEURRE)
    for indice in range(13):
        abscisse = (indice - 6) * 0.846
        poignees.strip(
            xz(
                [
                    (abscisse - 0.14, 2.155),
                    (abscisse + 0.14, 2.155),
                    (abscisse + 0.025, 2.44),
                    (abscisse - 0.025, 2.44),
                ],
                ordonnee,
            ),
            xz(
                [
                    (abscisse - 0.093, 2.19),
                    (abscisse + 0.093, 2.19),
                    (abscisse + 0.002, 2.422),
                    (abscisse - 0.002, 2.422),
                ],
                ordonnee,
            ),
            mix(OCRE, BOIS, 0.38),
            True,
        )
        poignees.panel(abscisse, ordonnee, 2.44, 0.064, 0.04, BOIS)


for cote in [-1, 1]:
    flanc_et_sieges(cote)
fixer_voiture(poignees, "Poignées suspendues", "decor", False)


def nez_et_bogies():
    caisse = Piece()
    roulement = Piece()
    for sens in [-1, 1]:
        # Chaque demi-pare-brise suit un pan fuyant du nez bombé.
        def galbe(profil, retrait=0):
            return [(sens * (6.29 - 0.159 * abs(axe) - retrait), axe, hauteur)
                    for axe, hauteur in profil]

        contour = [(sens * profondeur, axe) for profondeur, axe in [
            (5.8, -1.55), (5.95, -1.49), (6.045, -1.33), (6.10715, -1.15),
            (6.29, 0), (6.10715, 1.15), (6.045, 1.33), (5.95, 1.49), (5.8, 1.55),
        ]]
        for bas, haut, teinte in [
            (-0.22, 0.84, SAUGE),
            (0.84, 0.9, TERRE_CUITE),
            (0.9, 2.34, CREME),
        ]:
            for bord in (contour[:4], contour[-4:]):
                caisse.strip(xy(bord, bas), xy(bord, haut), teinte)
            if bas < 0.9:
                caisse.strip(xy(contour[3:6], bas), xy(contour[3:6], haut), teinte)
        for cote in (-1, 1):
            axe = cote * 0.575
            facade = rectangle_arrondi(axe, 1.62, 1.15, 1.44, 0.002)
            cadre = rectangle_arrondi(axe, 1.62, 0.989, 1.254, 0.22)
            ouverture = rectangle_arrondi(axe, 1.62, 0.793, 1.034, 0.17)
            caisse.strip(galbe(facade), galbe(cadre, -0.035), CREME, True)
            caisse.strip(galbe(cadre, -0.035), galbe(ouverture, 0.067), BEURRE, True)
            vitres.face(galbe(ouverture, 0.067), mix(BEURRE, OCRE, 0.58))
        caisse.box(6.02 * sens, 0, 0.60, 0.15, 2.35, 0.32, mix(SAUGE, BEURRE, 0.17), 0.044)
        if sens < 0:
            # La porte de communication est affleurante côté habitacle.
            caisse.box(-6.2, 0, 0, 0.073, 0.49, 2.36, mix(CREME, TERRE_CUITE, 0.24), omit=("-z",))
            caisse.face(yz(rectangle_arrondi(0, 1.549, 0.36, 1.097, 0.12), -6.00),
                        mix(LAVANDE, BEURRE, 0.46))
        else:
            caisse.box(5.816, 0, 0.18, 0.124, 2.34, 0.83, mix(SAUGE, CREME, 0.17), 0.048)
            for cote in [-1, 1]:
                caisse.box(
                    5.50, 0.47 * cote, 0.26, 0.115, 0.85, 0.773, mix(SAUGE, BEURRE, 0.2), 0.054
                )

        bonnet = [(largeur * (1.15 / 1.55), 2.34 + (hauteur - 2.41) * 0.70) for largeur, hauteur in toiture]
        milieu = [(5.99 * sens, largeur * 0.974, hauteur - 0.046) for largeur, hauteur in toiture]
        for demi in (bonnet[:6], bonnet[5:]):
            caisse.face(galbe(demi + [(0, 2.34)]), CREME)
        caisse.strip(galbe(bonnet), milieu, CREME)
        caisse.strip(milieu, yz(toiture, 5.8 * sens), CREME)
        for cote in [-1, 1]:
            caisse.face(
                [(longueur, abs(largeur) * cote, 2.34) for longueur, largeur in contour[:4]]
                + [milieu[0 if cote < 0 else -1], (5.8 * sens, 1.55 * cote, 2.41)],
                CREME,
            )
        for cote in [-1, 1]:
            caisse.face(galbe(ring(cote * 0.78, 0.48, 0.195, 10), -0.07), FONTE)
            phares.face(galbe(ring(cote * 0.78, 0.48, 0.145, 10), -0.14), BEURRE)
        roulement.box(3.96 * sens, 0, -0.684, 2.76, 2.45, 0.39, ACIER)
        for essieu in [-1, 1]:
            for cote in [-1, 1]:
                axe = 3.96 * sens + essieu * 0.86
                roue = ring(axe, -0.61, 0.39, 8)
                roulement.strip(xz(roue, 1.28 * cote), xz(roue, 1.06 * cote), ARDOISE, True)
                roulement.face(xz(roue, 1.28 * cote), ARDOISE)
                roulement.face(xz(ring(axe, -0.61, 0.18), 1.35 * cote), ZINC)
    caisse.box(0, 0, -0.72, 4.85, 2.23, 0.51, ARDOISE, omit=("+z",))
    fixer_voiture(caisse, "Nez arrondis")
    fixer_voiture(roulement, "Bogies")


nez_et_bogies()
fixer_voiture(phares, "Phares", "lumiere", False)
fixer_voiture(vitres, "Vitrages", "vitre", False)
for enfant in arriere.children:
    copie_liee(enfant, (0, 0, 0), parent=avant)
