# Consigne de projet pour dream-loop

Cette consigne adapte la compétence `.claude/skills/dream-loop/` au jeu. **Elle prime sur les fichiers de la compétence** quand ils se contredisent, en particulier sur `references/*/assets-3d.md` et `references/fal.md`. Ne pas modifier la compétence elle-même : elle reste une copie de l'original, mise à jour d'un bloc.

À lire avant : `docs/maping/METHODE.md` (méthode et budget), `docs/maping/STYLE.md` (style « Diorama Craie » et images de référence), `docs/MAPS.md` (conventions des maps), `.claude/skills/glb/SKILL.md` (contrôles d'un .glb).

## Ce qui change par rapport à la compétence

| La compétence dit | Dans ce projet |
| --- | --- |
| Ne pas modeler dans Blender, trop lent | **On modèle dans Blender, via Blender MCP.** C'est le seul moyen d'obtenir les formes chanfreinées et les couleurs de sommets du style. |
| Générer les objets avec Fal (Tripo, Trellis) | **Pas de Fal**, ni d'autre service image vers 3D, pour le décor. Leurs maillages (jusqu'à 200 000 faces, textures PBR) sortent du budget et du style. |
| Télécharger des modèles si l'utilisateur l'autorise | **Pas de modèles téléchargés.** |
| Générer l'image cible | **L'image cible est fournie** (page « Diorama Craie » ou image donnée dans la conversation). Sans image fournie, s'arrêter et la demander. N'en générer une que si une clé d'API d'image est fournie, à partir d'une capture du jeu actuel. |
| Textures, normales et shaders pour coller à la cible | **Pas de texture image.** Couleurs de sommets et matériaux mats seulement. |
| Assets procéduraux construits en code | Le JS sert au placement des pièces, aux animations du décor, aux lumières et à l'ambiance, pas à la géométrie du décor. |

## Déroulé

- **Mode Plus**, 3 tours, puis s'arrêter et demander l'avis de l'utilisateur avant d'en faire d'autres.
- L'orchestrateur ne modèle pas lui-même. Chaque sous-agent reçoit : l'image cible, la dernière capture, la demande de l'utilisateur, et les chemins absolus de cette consigne, de `METHODE.md`, de `STYLE.md`, de `MAPS.md` et de la compétence `glb`. Il ne doit pas utiliser dream-loop lui-même.
- Après chaque tour, l'orchestrateur vérifie que le jeu se charge, fait les contrôles ci-dessous et corrige les erreurs (orientation, échelle, collisions), sans retoucher l'apparence.
- Tenir un journal dans `.dream-loop/journal.md` : heure de début et de fin de chaque tour, écarts relevés par le critique, mesures du budget. Il sert à juger le coût de la méthode.
- `.dream-loop/` est ignoré par git. Travailler sur une branche partie de `dev`. Ne commiter que sur demande.

## Modéliser dans Blender

Blender doit être ouvert avec le panneau « MCP for Blender » connecté. Le serveur tourne en mode sûr (`BLENDER_MCP_SAFE_MODE=true`) : si le mode sûr refuse une opération nécessaire, comme l'export, le signaler à l'utilisateur au lieu de le contourner.

- **Unités et repère** : le mètre, Z vers le haut dans Blender (Y vers le haut en glTF). Origine de chaque pièce au centre de sa base, posée sur le sol.
- **Formes** : trapues, chanfreinées (modificateur Bevel, 1 ou 2 segments), avec de légères asymétries. Pas de détail que l'on ne verrait pas à 3 m.
- **Triangles** : 300 à 900 par pièce principale, moins pour les petites. Appliquer les modificateurs avant l'export.
- **Couleurs** : couleurs de sommets (attribut de couleur exporté en `COLOR_0`) prises dans la palette, avec l'occlusion ambiante cuite dedans et un léger dégradé vertical. Palette : crème papier `#F6EFE2`, terre cuite `#D96B4F`, vert sauge `#7FA68E`, ocre `#E6B35A`, encre ardoise `#37424D`, lavande `#9EA5BF`. Le céladon `#6CE0C8` est réservé au portail, seule couleur émissive.
- **Matériaux** : mats (rugosité 1, pas de métal), le moins possible, partagés entre pièces pour que la fusion par matériau marche.
- **Propriétés** : `collider` (`"mesh"` ou `"none"`) et `spawn` comme dans `docs/MAPS.md`. Pas de collision sur les petits accents.
- **Mesures du joueur** : passages d'au moins 0,8 m de large et 2,05 m de haut, marches de 0,23 m au plus, pentes de 45° au plus.
- **Export** : glTF binaire, propriétés personnalisées incluses (`export_extras=True`), Y vers le haut, modificateurs appliqués, couleurs de sommets exportées. Sans Draco. Sources dans `maps/<map>/source/`, puis assemblage par un script de build comme `maps/arcade/build.mjs` vers `public/models/maps/<map>.glb`.

## Contrôles à chaque tour

1. `python3 -I .claude/skills/glb/tree.py <map.glb>` : objets, positions, `extras`, départ présent.
2. `npx --no gltf-transform validate <map.glb>` : aucune erreur.
3. `npx --no gltf-transform inspect <map.glb>` : triangles et matériaux.
4. Dans le jeu, `await window.gowDev.benchmark()` : appels de rendu (`drawCalls`, `null` si le compteur de Babylon est désactivé) et temps par image.

Plafonds, pour ce que le joueur voit : **moins de 45 000 triangles, moins de 60 appels de rendu**, une seule ombre. Un tour qui les dépasse est à corriger avant de passer au critique.

## Capture

- Lancer le serveur de dev (`npm run dev`, port 5173) et piloter le jeu avec Playwright, comme dans `tests/support/devGame.js` : `startDevGame(page, "&map=<clé ou url>")`.
- Fenêtre de 1280 × 720. Placer le point de vue de la cible avec `gowDev.teleportPlayer({ x, y, z, yaw })` et `gowDev.look(dx, dy)`, et noter ces valeurs dans le journal pour reprendre exactement le même cadrage à chaque tour.
- `gowDev.setPlayerVisible(false)` si la cible ne montre pas de personnage. Fermer le menu et le menu debug avant la capture.
- Enregistrer `.dream-loop/shot-<tour>.png`.

## Critique

Le critique compare la capture à la cible et rend une liste d'écarts classés du plus visible au moins visible : composition et cadrage, silhouettes et proportions, couleurs, lumière et ombres, matières, densité du décor. Il ne demande rien qui sorte de la palette, du budget ou du style mat (pas de reflets, de textures ni de halo global). Si la cible montre quelque chose d'impossible dans ces limites, il le dit et propose l'équivalent le plus proche.
