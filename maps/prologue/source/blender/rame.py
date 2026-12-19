from atelier import (
    ACIER,
    ARDOISE,
    BEURRE,
    BOIS,
    CREME,
    FONTE,
    LAVANDE,
    LETTRES,
    OCRE,
    Piece,
    SAUGE,
    TERRE_CUITE,
    ZINC,
    copie_liee,
    creer_objet,
    email,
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
laiton = mix(OCRE, BOIS, 0.37)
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
    parquet = Piece()
    for rang in range(10):
        y = -0.77 + rang * 0.154
        parquet.aplat(-5.8, 5.8, y, y + 0.019, 0, BOIS)
        x = -5.8
        for i in range(8):
            fin = min(5.8, x + (0.83 if not i and rang % 2 else 1.66))
            teinte = mix(sol, BEURRE, (3 * i + rang * 2) % 7 * 0.035)
            parquet.aplat(x, x + 0.019, y + 0.019, y + 0.154, 0, BOIS)
            parquet.aplat(x + 0.019, fin, y + 0.019, y + 0.154, 0, teinte)
            x = fin
            if x == 5.8:
                break
    fixer_voiture(parquet, "Lames de parquet")
    structure.grid(-5.8, 5.8, 0.79, 1.55, 0, 10, 1, sol, 0.026)
    structure.grid(-5.8, 5.8, -1.37, -0.79, 0, 10, 1, sol, 0.026)
    for x1, x2 in [(-5.8, -3.89), (-2.41, 2.41), (3.89, 5.8)]:
        structure.aplat(x1, x2, -1.55, -1.37, 0, sol)
    for cote_caisse in [-1, 1]:
        structure.aplat(-5.8, 5.8, cote_caisse * 0.77, cote_caisse * 0.79, 0, BOIS)
        structure.box(0, cote_caisse * 1.51, 2.25, 11.6, 0.08, 0.19, CREME, omit=("+z",))
        structure.box(0, cote_caisse * 1.51, 2.44, 11.6, 0.13, 0.06, BEURRE)
    # Le bandeau central monte dans la voûte, au-dessus des nervures.
    plafond = voute[:4] + [(-0.29, 2.8), (-0.255, 2.836), (0.255, 2.836), (0.29, 2.8)] + voute[4:]
    structure.strip(yz(plafond, 5.8), yz(plafond, -5.8), CREME)
    structure.strip(yz(toiture, -5.8), yz(toiture, 5.8), mix(SAUGE, ZINC))
    for abscisse in range(-5, 6, 2):
        nervure = [(y * 0.99, z - 0.065) for y, z in voute]
        structure.strip(yz(nervure, abscisse + 0.055), yz(nervure, abscisse - 0.055),
                        mix(BEURRE, ARDOISE, 0.18))
        for bord in (abscisse - 0.055, abscisse + 0.055):
            structure.strip(yz(nervure, bord), yz(voute, bord), BEURRE)
    fixer_voiture(structure, "Pavillon, seuils et plancher")


plancher_et_pavillon()


def portes():
    # Deux vantaux coulissants côté voie. Le couvre-joint ferme le jour
    # au centre même après quantification, pour le rayon de la caméra.
    battants, seuil, quincaillerie = Piece(), Piece(), Piece()
    for x in (-3.15, 3.15):
        battants.box(x, 1.51, 0, 0.07, 0.08, 2.25, ARDOISE, omit=("-z", "+z", "-x", "+x"))
        for sens in (-1, 1):
            axe = x + sens * 0.3875
            for z, h, teinte in [(0, 0.14, BOIS), (0.14, 0.66, SAUGE), (0.8, 0.09, TERRE_CUITE)]:
                battants.panel(axe, 1.47, z, 0.705, h, teinte)
                battants.panel(axe, 1.55, z, 0.705, h, teinte, True)
            dormant = rectangle_arrondi(axe, 1.57, 0.705, 1.36, 0.001)
            joint = rectangle_arrondi(axe, 1.54, 0.546, 1.19, 0.174)
            jour = rectangle_arrondi(axe, 1.54, 0.458, 1.105, 0.136)
            battants.strip(xz(dormant, 1.47), xz(joint, 1.47), CREME, True)
            battants.strip(xz(joint, 1.47), xz(jour, 1.51), BOIS, True)
            battants.strip(xz(dormant, 1.55), xz(jour, 1.51), BEURRE, True)
            vitres.face(xz(jour, 1.51), mix(BEURRE, OCRE, 0.5))
            panneau = rectangle_arrondi(axe, 0.42, 0.51, 0.39, 0.055)
            quincaillerie.strip(xz(panneau, 1.47), xz(panneau, 1.40), SAUGE, True)
            quincaillerie.face(xz(panneau, 1.40), FONTE)
            quincaillerie.beam((axe - 0.21, 1.32, 0.73), (axe + 0.21, 1.32, 0.73),
                               0.065, laiton, caps=True)
            for bord in (-1, 1):
                u = axe + bord * 0.164
                quincaillerie.beam((u, 1.3525, 0.73), (u, 1.47, 0.73), 0.065, BOIS, 0.08)
            # Lèvre visible des portes rentrées dans le flanc côté quai.
            u = x + sens * 0.70
            for z, h, teinte in [(0.024, 0.776, FONTE), (0.8, 0.137, OCRE), (0.937, 1.313, BOIS)]:
                seuil.box(u, -1.51, z, 0.08, 0.08, h, teinte,
                          omit=("-z", "+z", "-x" if sens < 0 else "+x"))
        for y, fin, teinte in [(-1.55, -1.50, laiton), (-1.50, -1.47, BOIS),
                               (-1.47, -1.40, OCRE), (-1.40, -1.37, laiton)]:
            seuil.aplat(x - 0.74, x + 0.74, y, fin, 0.024, teinte)
        seuil.panel(x, -1.37, 0, 1.48, 0.024, OCRE, True)
        seuil.panel(x, -1.55, 0, 1.48, 0.024, OCRE)
    fixer_voiture(battants, "Vantaux à joint central")
    fixer_voiture(seuil, "Seuils rainurés et montants")
    fixer_voiture(quincaillerie, "Poignées des portes", coll=False)


def opalines():
    support, verre = Piece(), Piece()
    # Demi-globe opalin dans une couronne de laiton, entre deux nervures.
    support.post(0, 0, 2.745, 0.32, 0.099, laiton, 12, 0.27, False)
    support.post(0, 0, 2.673, 0.28, 0.072, OCRE, 12, 0.32, False)
    verre.post(0, 0, 2.58, 0.16, 0.093, BEURRE, 12, 0.28, False)
    verre.face(xy(ring(0, 0, 0.16, 12), 2.58)[::-1], CREME)
    for objet in [fixer_voiture(support, "Couronne de laiton", coll=False),
                  fixer_voiture(verre, "Globe opalin", "lumiere", False)]:
        for x in (-4, -2, 2, 4):
            copie_liee(objet, (x, 0, 0))


def plan_ligne():
    # Le tracé, les pastilles et le nom de la station sont découpés dans
    # l'émail. Aucun décalque en surépaisseur sur le papier crème.
    plan = Piece()
    cadre = rectangle_arrondi(0, 0, 1.81, 0.34, 0.064)
    champ = rectangle_arrondi(0, 0, 1.74, 0.279, 0.052)
    plan.strip(xz(cadre, -1.37), xz(champ, -1.295), BOIS, True)
    # Le dos se prolonge au-dessous du linteau, côté quai.
    plan.face(xz(cadre, -1.37), laiton)
    for x in (-0.65, 0.65):
        plan.beam((x, -1.47, 0.03), (x, -1.37, 0.03), 0.065, BOIS)
    signes = [[(-0.74, -0.072), (0.74, -0.072), (0.74, -0.043), (-0.74, -0.043)]]
    for i, lettre in enumerate("PASSY"):
        for boucle in LETTRES[lettre]:
            signes.append([((x - 2.5 + 7 * (i - 2)) * 0.014, z * 0.014 + 0.018) for x, z in boucle])
    email(plan, lambda x, z: (-x, -1.295, z), champ, signes, CREME, ARDOISE)
    for i in range(-4, 5):
        x = 0.18 * i
        r = 0.059 if not i else 0.038
        plan.rivet((x, -1.295, -0.057), (0, 1, 0), r, TERRE_CUITE if not i else OCRE)
    ref = fixer_voiture(plan, "Plan de ligne • Passy", coll=False)
    ref.location.x -= 3.15
    ref.location.z += 2.315
    copie_liee(ref, (6.3, 0, 0))


portes()
opalines()
plan_ligne()


def flanc_et_sieges(cote_caisse):
    structure = Piece()
    seat = Piece()
    moulures = Piece()
    ferrures = Piece()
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
                structure.strip(xz(outer, ordonnee), xz(cut, cote_caisse * 1.51), laiton, True)
            # Imposte mobile, moulure en creux et ferme-vitre.
            y = cote_caisse * 1.36
            demi = largeur / nombre_baies / 2 - 0.18
            moulures.box(centre_baie, y, 1.729, 2 * demi, 0.072, 0.065, BOIS)
            for sens in (-1, 1):
                u = centre_baie + sens * (demi - 0.027)
                moulures.strip(xy(ring(u, cote_caisse * 1.47, 0.039, 5), 1.184),
                               xy(ring(u, y, 0.034, 5), 1.729), laiton, True)
                moulures.rivet((u, y - cote_caisse * 0.036, 1.76), (0, -cote_caisse, 0), 0.042)
            moulures.box(centre_baie, cote_caisse * 1.289, 1.735, 0.153, 0.07, 0.058,
                         OCRE, omit=("+y" if cote_caisse > 0 else "-y",))
            vitres.face(xz(cut, cote_caisse * 1.51), mix(BEURRE, OCRE, 0.5))
        seat.box(abscisse, cote_caisse * 1.14, 0, largeur - 0.35, 0.38, 0.33, FONTE, omit=("-z", "+z"))
        # Les bandes du siège se terminent contre la joue, sans débord.
        assise = largeur - 2 * (0.14 + 0.031)
        nombre = 6 if nombre_baies == 2 else 2
        for rang in range(nombre):
            centre = abscisse + (rang - (nombre - 1) / 2) * assise / nombre
            demi = assise / (2 * nombre)
            # Chaque coussin prend du volume entre ses deux coutures.
            dos = [(0.79, 0.33), (1.4, 0.33), (1.4, 0.98), (1.33, 0.98),
                   (1.285, 0.916), (1.21, 0.48), (0.815, 0.48), (0.76, 0.42)]
            bombe = [(0.79, 0.33), (1.4, 0.33), (1.4, 1.015), (1.30, 1.015),
                     (1.248, 0.926), (1.17, 0.505), (0.804, 0.505), (0.742, 0.433)]
            sections = [
                yz([(cote_caisse * y, z) for y, z in profil], centre + cote_caisse * x)
                for x, profil in [(-demi, dos), (0.046 - demi, bombe),
                                  (demi - 0.046, bombe), (demi, dos)]
            ]
            teinte = mix(SAUGE, BEURRE, 0.115 + 0.067 * (rang % 3))
            for a, b, ton in zip(sections, sections[1:], [FONTE, teinte, SAUGE]):
                seat.strip(a, b, ton, True)
            ferrures.rivet((centre, cote_caisse * 1.204, 0.72), (0, -cote_caisse, 0.18),
                           0.043, mix(ARDOISE, SAUGE))
        for extremite in [-1, 1]:
            end = [(0.76, 0.33), (1.4, 0.33), (1.4, 1.06), (1.29, 1.06), (0.77, 0.68)]
            x = abscisse + extremite * (largeur / 2 - 0.14)
            ferrures.rivet((x + extremite * 0.031, cote_caisse * 1.1, 0.597),
                           (extremite, 0, 0), 0.063)
            section = [(0.77, 0.68), (0.798, 0.785), (1.292, 1.157), (1.29, 1.06)]
            faces = [yz([(cote_caisse * y, z) for y, z in section], x + d) for d in (-0.042, 0.042)]
            ferrures.strip(*faces, BOIS)
            for face in faces:
                ferrures.face(face, BOIS)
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
    fixer_voiture(moulures, "Traverses des impostes", coll=False)
    fixer_voiture(ferrures, "Accoudoirs et capitons", coll=False)


def maintien():
    # Deux tringles longitudinales et des montants scellés dans les joues.
    tube, colliers = Piece(), Piece()
    tube.beam((-5.65, 0.866, 2.505), (5.65, 0.866, 2.505), 0.064, laiton, caps=True)
    for x in (-5.45, -2.27, 2.27, 5.45):
        tube.post(x, 0.866, 2.537, 0.042, 0.263, BOIS, caps=False)
    for x in (-4.03, -2.27, 2.27, 4.03):
        tube.post(x, 0.866, 0.813, 0.036, 1.567, OCRE, caps=False)
        colliers.post(x, 0.866, 0.72, 0.073, 0.093, laiton, 8, 0.036, False)
        colliers.post(x, 0.866, 2.38, 0.036, 0.093, laiton, 8, 0.064, False)
    for objet in (fixer_voiture(tube, "Barres de maintien"),
                  fixer_voiture(colliers, "Embouts de laiton", coll=False)):
        copie_liee(objet, (0, 0, 0), scale=(1, -1, 1))

    # Ganse triangulaire en cuir avec une traverse de bois et son bouton.
    sangle = Piece()
    exterieur = [(-0.141, 2.119), (0.141, 2.119), (0.149, 2.18),
                 (0.032, 2.45), (-0.032, 2.45), (-0.149, 2.18)]
    interieur = [(-0.088, 2.18), (0.088, 2.18), (0.098, 2.196),
                 (0.013, 2.394), (-0.013, 2.394), (-0.098, 2.196)]
    sangle.strip(xz(exterieur[1:] + exterieur[:1], 0.866),
                 xz(interieur[1:] + interieur[:1], 0.866), BOIS)
    sangle.solid(xz([exterieur[0], exterieur[1], interieur[1], interieur[0]], 0.834),
                 xz([exterieur[0], exterieur[1], interieur[1], interieur[0]], 0.898), OCRE)
    sangle.panel(0, 0.866, 2.45, 0.078, 0.023, BOIS)
    sangle.rivet((0, 0.866, 2.434), (0, -1, 0), 0.039, OCRE)
    ref = fixer_voiture(sangle, "Sangle et poignée", coll=False)
    for i in range(-6, 7):
        x = i * 0.848
        if i:
            copie_liee(ref, (x, 0, 0))
        copie_liee(ref, (x, 0, 0), scale=(1, -1, 1))


for cote in [-1, 1]:
    flanc_et_sieges(cote)
maintien()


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
        caisse.face(xy(contour, 0), BOIS)
        caisse.face(xy(contour, -0.22), FONTE)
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
fixer_voiture(vitres, "Vitrages", "vitre")
for enfant in arriere.children:
    copie_liee(enfant, (0, 0, 0), parent=avant)
