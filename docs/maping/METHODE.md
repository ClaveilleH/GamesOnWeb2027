# Méthode de modélisation des maps

Méthode décidée le 11 décembre 2026, à reprendre au début de chaque session sur les maps. Le style visé est « Diorama Craie », une maquette en carton mat, décrit en entier dans `docs/maping/STYLE.md`. Les conventions techniques des maps glTF sont dans `docs/MAPS.md`, les salles de test de rendu dans `docs/DIRECTION_ARTISTIQUE.md`.

## Principe

Le format ne décide pas de la fluidité. Une fois chargés, un GLB, un maillage construit en JS et une salle décrite en JSON deviennent les mêmes tampons sur la carte graphique. Ce qui coûte, dans l'ordre : les appels de rendu, les lumières et les ombres, les effets d'image (halo, miroirs, sondes), puis les triangles et les textures. Le format joue sur le temps de chargement et le confort de production.

On fait donc un **hybride** :

| Quoi | Où | Pourquoi |
| --- | --- | --- |
| Pièces du décor (bornes, murs modulaires, comptoir, plantes…) | Blender, puis kit `.glb` | Chanfreins et asymétries faits main, couleurs de sommets, aucune texture |
| Plan d'une salle (quelle pièce, où, avec quels réglages) | JSON ou JS | Facile à modifier, et une pièce répétée ne coûte qu'un appel de rendu (instances) |
| Animations du décor (rotation, balancement, néon qui respire) | JS (`onUpdate`, comme dans `src/world/art/themes/`) | Presque gratuites, réglables dans le code |
| Personnages et squelettes | GLB avec squelette et animations | Babylon lit directement les `AnimationGroups` |
| Lumières, ambiance, effets d'image | JS | C'est déjà le rôle des thèmes |

**À changer dans le code** : `src/world/map.js` fusionne toute la map par matériau et ignore ses animations glTF. Il faudra une propriété du type `animated: true` pour garder certains objets à part, le reste restant fusionné.

## Le circuit (dream-loop)

1. **Image cible** : une image de la page de direction artistique « Diorama Craie ». dream-loop accepte une image fournie, ce qui évite d'avoir besoin d'une clé de génération d'image.
2. **Blender** : Claude scripte la pièce via Blender MCP. Formes trapues, chanfreins, couleurs de sommets avec l'occlusion ambiante cuite dedans, propriétés `collider` et `spawn` (voir `docs/MAPS.md`).
3. **Kit GLB** : export dans `maps/<map>/source/`, puis `npm run maps`.
4. **Contrôles** avec la compétence `glb` : passages d'au moins 0,8 × 2,05 m, marches de 0,23 m au plus, budget ci-dessous. Le critique de dream-loop ne juge que l'apparence, ces contrôles restent obligatoires.
5. **Salle Babylon** : plan en JSON ou JS, animations et lumières en JS.
6. **Capture** dans le jeu avec Playwright (lumières et brouillard compris).
7. **Critique** : un sous-agent compare la capture à la cible et liste les écarts. Retour à l'étape 2.

On s'arrête après **3 tours** pour faire le point avant de continuer.

## Budget de performance

Plafonds de la direction artistique, pour ce que le joueur voit à un moment donné :

- moins de **45 000 triangles** visibles, soit 300 à 900 par pièce principale. Le prologue fait exception avec un total strictement inférieur à **100 000 triangles** pour la map entière, copies comprises, et au plus 900 par objet source ;
- moins de **60 appels de rendu** (la salle d'arcade actuelle en fait 19) ;
- **une seule ombre** en 1024 px (PCF doux) sur une lumière directionnelle rasante, et une lumière hémisphérique à deux tons ;
- **pas de halo global** : un halo additif sur un plan pour le portail seulement.

Règles associées :

- `StandardMaterial` sans reflet spéculaire, pas de PBR.
- Une palette de quelques matériaux, les nuances passant par les couleurs de sommets.
- Décor statique fusionné par matériau, et instances pour les pièces répétées.
- `freezeWorldMatrix()` et `material.freeze()` sur tout ce qui ne bouge pas.
- L'option « Qualité graphique » règle la résolution de rendu (`setHardwareScalingLevel`), la taille de l'ombre et le brouillard.
- Quantification `KHR_mesh_quantization`, sans Draco ni Meshopt ni KTX2 (Babylon irait chercher les décodeurs sur son CDN).

Palette « Diorama Craie » : crème papier `#F6EFE2`, terre cuite `#D96B4F`, vert sauge `#7FA68E`, ocre `#E6B35A`, encre ardoise `#37424D`, lavande `#9EA5BF`. Le céladon `#6CE0C8` est la seule couleur émissive, réservée au portail.

## Outils

### Blender MCP (installé, à utiliser)

- Serveur `mcp-for-blender` en version 2.5.2, déclaré pour ce projet seulement (portée `local`, dans `~/.claude.json`), en mode sûr :
  ```sh
  claude mcp add blender -s local -e BLENDER_MCP_SAFE_MODE=true -- uvx mcp-for-blender@2.5.2
  ```
- Le module complémentaire est installé et activé dans Blender 4.5 (`~/.config/blender/4.5/scripts/addons/addon.py`).
- Pour l'utiliser : ouvrir Blender, puis le panneau latéral « MCP for Blender » de la vue 3D. Les outils `mcp__blender__*` apparaissent dans Claude Code après un redémarrage.
- Le serveur exécute du Python dans Blender. Le mode sûr filtre ce Python ; le retirer seulement s'il bloque un export. Toujours travailler sur des copies des sources.
- Sur un autre poste, refaire les deux étapes : la commande `claude mcp add` ci-dessus, puis l'installation du module complémentaire (`addon.py` du dépôt [ahujasid/mcp-for-blender](https://github.com/ahujasid/blender-mcp)).

### dream-loop (installé, à adapter)

- Compétence copiée dans `.claude/skills/dream-loop/` depuis [achimala/dream-loop](https://github.com/achimala/dream-loop) (licence MIT ; version dans `VERSION`).
- Ses fichiers de travail vont dans `.dream-loop/`, à ignorer dans git.
- **Telle quelle, elle ne convient pas à notre style.** Elle interdit de modéliser dans Blender et passe par Fal en image vers 3D (Tripo, environ 0,30 $ par objet, jusqu'à 200 000 faces avec textures PBR). Il faut une consigne propre au projet : Blender MCP pour modeler, pas de Fal, respect du budget et des couleurs de sommets. Elle est écrite dans `docs/maping/CONSIGNE_DREAM_LOOP.md`, qui prime sur la compétence.
- Claude Code ne génère pas d'images : fournir les cibles, ou ajouter une clé Gemini.
- Testée par son auteur seulement avec GPT dans Codex. Son mode Plus demande qu'un modèle moyen (Sonnet ou Opus) orchestre des sous-agents.

### Hunyuan3D et UniRig (plus tard, pour les PNJ)

Objectif : des PNJ qui nous ressemblent. Méthode prévue :

1. Photo, puis image stylisée dans un style commun (en pied, de face, bras écartés, proportions trapues, un seul prompt pour tout le monde).
2. Image vers modèle 3D : Hunyuan3D, ou TRELLIS / TripoSR (licence MIT).
3. Nettoyage dans Blender : 3 000 à 6 000 triangles, couleurs de sommets ou petite texture de 256 px, sans reflets.
4. Squelette avec UniRig, ou Mixamo, souvent plus fiable sur des humanoïdes simples. 30 à 40 os au plus, pas de doigts.
5. Une série d'animations partagée (attente, marche, parle, geste), export en GLB.

Points à vérifier avant de commencer :

- la licence communautaire de Hunyuan3D semble exclure l'Union européenne : lire le fichier LICENSE de la version utilisée ;
- le règlement de Games on Web sur les contenus générés par IA ;
- Hunyuan3D 2.1 en local et UniRig demandent une carte NVIDIA (8 Go ou plus pour UniRig).

## Prochaines étapes

1. Essai sur une seule pièce : une borne d'arcade trapue, jugée contre une image de la page « Diorama Craie ». Mesurer le nombre de tours et le coût.
2. Si ça converge : un kit de 5 ou 6 pièces, une salle placée par JSON, 2 ou 3 animations en JS. Mesurer les appels de rendu et les images par seconde en qualité « Basse ».
3. Ajouter `animated: true` au chargeur de map.
4. Plus tard : les PNJ.

Note de synthèse publiée (privée) : https://claude.ai/artifact/T6THs5Vkp88EbLM49kezcp
