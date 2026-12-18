"""Génère pong_spec.json : boîtes (centre, taille) en mètres, repère Blender (Z haut, Y nord).

Version 3 : grande salle. La salle B est la salle A tournée d'un quart de tour, générée par la même
liste de pièces (`hall`), donc strictement conforme. Dans A on marche sur le sol et l'écran est au mur nord ;
dans B on marche sur l'écran (l'ancien mur nord devient le sol) et l'ancien sol de A devient le mur est.

Passage de A (xa, ya, za) à B :  xb = X0 + H - za ;  yb = xa + W/2 ;  zb = D - ya
Les tailles suivent : (sx, sy, sz)_A -> (sz, sx, sy)_B. Le « bas » de l'écran est du côté du mur est de B.
B reprend aussi les ouvertures et les couloirs de A (sans portail) : on les voit, ils ne mènent nulle part.
"""
import json

W, D, H = 34.0, 25.5, 21.0      # intérieur du hall : x -17..17, y 0..25.5 (face de l'écran), z 0..21
T = 0.4                          # épaisseur des murs
X0 = 80.0                        # B est décalée de 80 m sur X
SX, SZ0, SZ1 = 12.0, 1.5, 19.5   # écran : x -12..12, z 1.5..19.5 (24 x 18 m)
DOOR_W, DOOR_H = 2.4, 3.2        # largeur et hauteur intérieures des couloirs et des portails

boxes = []


def add(room, name, c, s, mat, collider="mesh"):
    boxes.append({"room": room, "name": name, "center": [round(v, 4) for v in c],
                  "size": [round(v, 4) for v in s], "material": mat, "collider": collider})


def to_b(c, s):
    """Rotation de A vers B (tourne de 90°, ne change que les axes)."""
    return [X0 + H - c[2], c[0] + W / 2, D - c[1]], [s[2], s[0], s[1]]


def spans(box):
    """boîte (xmin,xmax,ymin,ymax,zmin,zmax) -> (centre, taille)"""
    x0, x1, y0, y1, z0, z1 = box
    return [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0]


def hall(name, extent, mat, collider="mesh"):
    """Pièce du hall commune à A et B."""
    c, s = spans(extent)
    add("Salle_A", "A_" + name, c, s, mat, collider)
    cb, sb = to_b(c, s)
    add("Salle_B", "B_" + name, cb, sb, mat, collider)


hw = W / 2
# --- Pièces communes : sol, plafond, mur est, mur nord, écran, palets ---
hall("sol",      (-hw - T, hw + T, -T, D + T + 0.5, -T, 0),            "mur")
hall("plafond",  (-hw - T, hw + T, -T, D + T + 0.5, H, H + T),         "mur")
hall("mur_est",  (hw, hw + T, -T, D + T + 0.5, 0, H),                  "mur")
hall("mur_nord", (-hw, hw, D, D + T + 0.5, 0, H),                      "mur")
hall("ecran",    (-SX, SX, D - 0.04, D, SZ0, SZ1),                     "ecran", "none")

# Palets : 2 (x) x 3,6 (y, saillie) x 4,5 (z). Bas gauche creux (niche de 1,4 m ouverte côté mur ouest), haut droit plein.
PY0, PY1 = D - 3.6, D
hall("palet_haut_droite", (10.1, 12.1, PY0, PY1, 14.0, 18.5), "palet")
NZ0, NZ1 = 5.25 - DOOR_W / 2, 5.25 + DOOR_W / 2           # ouverture de la niche : z 4,05..6,45
hall("palet_bg_avant",   (-10.7, -10.1, PY0, PY1, 3.0, 7.5),     "palet")   # paroi côté balle
hall("palet_bg_bas",     (-12.1, -10.7, PY0, PY1, 3.0, NZ0),     "palet")   # joue basse
hall("palet_bg_haut",    (-12.1, -10.7, PY0, PY1, NZ1, 7.5),     "palet")   # joue haute
hall("palet_bg_dessus",  (-12.1, -10.7, PY0, PY1 - DOOR_H, NZ0, NZ1), "palet")  # linteau côté salle

# --- Murs sud et ouest percés (entrée et couloir du portail) et couloirs : présents dans A et dans B ---
A, B = "Salle_A", "Salle_B"
# mur sud (y -0,4..0), ouverture x -1,2..1,2, z 0..3,2
for name, ext in {
    "mur_sud_ouest": (-hw, -DOOR_W / 2, -T, 0, 0, H),
    "mur_sud_est":   (DOOR_W / 2, hw, -T, 0, 0, H),
    "mur_sud_haut":  (-DOOR_W / 2, DOOR_W / 2, -T, 0, DOOR_H, H),
}.items():
    hall(name, ext, "mur")
# mur ouest (x -17,4..-17), ouverture y 11,8..14,2, z 0..3,2
PYC = 13.0
for name, ext in {
    "mur_ouest_sud":  (-hw - T, -hw, -T, PYC - DOOR_W / 2, 0, H),
    "mur_ouest_nord": (-hw - T, -hw, PYC + DOOR_W / 2, D + T + 0.5, 0, H),
    "mur_ouest_haut": (-hw - T, -hw, PYC - DOOR_W / 2, PYC + DOOR_W / 2, DOOR_H, H),
}.items():
    hall(name, ext, "mur")

# --- Couloir d'entrée de A (au sud) : intérieur 2,4 x 3,2 m, long de 10 m ---
E0 = -T - 10.0
for name, ext in {
    "entree_sol":      (-DOOR_W / 2 - T, DOOR_W / 2 + T, E0 - T, -T, -T, 0),
    "entree_plafond":  (-DOOR_W / 2 - T, DOOR_W / 2 + T, E0 - T, -T, DOOR_H, DOOR_H + T),
    "entree_mur_g":    (-DOOR_W / 2 - T, -DOOR_W / 2, E0 - T, -T, 0, DOOR_H),
    "entree_mur_d":    (DOOR_W / 2, DOOR_W / 2 + T, E0 - T, -T, 0, DOOR_H),
    "entree_fond":     (-DOOR_W / 2 - T, DOOR_W / 2 + T, E0 - T, E0, -T, DOOR_H + T),
}.items():
    hall(name, ext, "mur")

# --- Couloir du portail de A (à l'ouest) : intérieur 2,4 x 3,2 m, long de 9 m, plus 1 m libre derrière le plan ---
P_END = -hw - T - 9.0 - 1.0      # fond intérieur du couloir
for name, ext in {
    "portail_sol":     (P_END - T, -hw - T, PYC - DOOR_W / 2 - T, PYC + DOOR_W / 2 + T, -T, 0),
    "portail_plafond": (P_END - T, -hw - T, PYC - DOOR_W / 2 - T, PYC + DOOR_W / 2 + T, DOOR_H, DOOR_H + T),
    "portail_mur_s":   (P_END - T, -hw - T, PYC - DOOR_W / 2 - T, PYC - DOOR_W / 2, 0, DOOR_H),
    "portail_mur_n":   (P_END - T, -hw - T, PYC + DOOR_W / 2, PYC + DOOR_W / 2 + T, 0, DOOR_H),
    "portail_fond":    (P_END - T, P_END, PYC - DOOR_W / 2 - T, PYC + DOOR_W / 2 + T, -T, DOOR_H + T),
}.items():
    hall(name, ext, "mur")
PORTAL_A_X = P_END + 1.0          # plan du portail A

# --- Balles (sphères de 1,8 m de diamètre, au centre de l'écran) ---
R = 0.9
ball_a = [0.0, D - 0.04 - R, (SZ0 + SZ1) / 2]
ball_b = to_b(ball_a, [0, 0, 0])[0]

# --- Portail B : face arrière du palet bas gauche (x_A = -12,1), plan au sol de B, face avant vers le sud de B ---
portal_b = to_b([-12.1, D, 5.25], [0, 0, 0])[0]

spec = {
    "unites": "metres, repère Blender (Z haut, Y vers le nord)",
    "materiaux": {
        "mur":   {"couleur": "#F6EFE2", "emissif": False},
        "ecran": {"couleur": "#37424D", "emissif": False},
        "palet": {"couleur": "#D96B4F", "emissif": False},
        "balle": {"couleur": "#E6B35A", "emissif": False},
    },
    "boites": boxes,
    "spheres": [
        {"room": "Salle_A", "name": "A_balle", "center": [round(v, 4) for v in ball_a], "rayon": R, "material": "balle", "collider": "none"},
        {"room": "Salle_B", "name": "B_balle", "center": [round(v, 4) for v in ball_b], "rayon": R, "material": "balle", "collider": "none"},
    ],
    "empties": [
        {"room": "Salle_A", "name": "spawn", "position": [0, E0 + 2.0, 0], "rotation_z_deg": 180, "props": {"spawn": True},
         "note": "regarde vers +Y (nord) dans Blender"},
        {"room": "Salle_A", "name": "portail_A", "position": [round(PORTAL_A_X, 4), PYC, 0], "rotation_z_deg": 90,
         "props": {"portail": "A", "lien": "B", "largeur": DOOR_W, "hauteur": DOOR_H},
         "note": "face avant vers +X ; bas-centre de l'ouverture"},
        {"room": "Salle_B", "name": "portail_B", "position": [round(v, 4) for v in portal_b], "rotation_z_deg": 0,
         "props": {"portail": "B", "lien": "A", "largeur": DOOR_W, "hauteur": DOOR_H},
         "note": "face avant vers -Y (le sud de B, derrière le palet) ; bas-centre de l'ouverture de la niche"},
    ],
}
with open("pong_spec.json", "w", encoding="utf-8") as f:
    json.dump(spec, f, indent=1, ensure_ascii=False)
print(len(boxes), "boîtes ; portail A", spec["empties"][1]["position"], "portail B", spec["empties"][2]["position"], "spawn", spec["empties"][0]["position"])
