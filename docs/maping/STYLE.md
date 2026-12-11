# Style « Diorama Craie »

Direction artistique retenue (piste A sur 3), relevée sur la page de direction artistique : https://claude.ai/artifact/HVsgobFF6QriAZiXR2e6eC. Cette page est un prototype statique : ses images sont provisoires et servent à juger une ambiance, pas à fixer des modèles. Les prompts complets des images y sont ; ils ne sont que résumés ici.

Les images de référence sont à déposer dans `docs/maping/references/` (voir la liste en fin de document). L'image cible d'un tour de dream-loop va dans `.dream-loop/target.png`.

## Intention

Une maquette en carton mat et bois peint, baignée de soleil matinal. Derrière l'écran d'une borne d'arcade s'ouvre une ville de papier plié sans fin. L'ambiance est celle d'un petit matin rêveur, comme un souvenir d'enfance sous une cloche de verre, avec l'émerveillement d'un livre animé. Entrer dans la machine doit émerveiller, pas faire peur.

## Références

| Référence | Ce qu'on en retient |
| --- | --- |
| A Short Hike | L'échelle « maquette » : peu d'éléments, volumes simples, palette douce |
| 80.lv, « Creating Visual Interest in Low Poly Artworks » | Hiérarchie grand, moyen, petit, et de légères irrégularités d'angle pour que les bornes trapues ne fassent pas générées |
| Tunic | Aplats sur géométrie simple, la lumière crée la profondeur, pas de texture, lumière rasante, ombres colorées |
| Passages couverts de Paris | Galeries couvertes à verrière, pour la salle d'arcade |
| La Muralla Roja (Ricardo Bofill) | Plans pastel au soleil et escaliers imbriqués, pour l'intérieur de la machine |
| Risographie | Encres mates en nombre limité, grain et léger décalage de repérage, pour l'interface |

## Palette

| Nom | Hex | Rôle |
| --- | --- | --- |
| Crème papier | `#F6EFE2` | Fond de l'interface, murs propres, papier de la maquette |
| Terre cuite | `#D96B4F` | Accent principal, sélection, caisses chaudes |
| Vert sauge | `#7FA68E` | Banquettes du métro, bornes d'arcade |
| Ocre matin | `#E6B35A` | Lumière rasante, invites du HUD |
| Encre ardoise | `#37424D` | Texte, silhouettes, structures sombres ; à réserver au héros et aux cadres |
| Lavande ombre | `#9EA5BF` | Ombres portées, brume d'horizon |
| Céladon portail | `#6CE0C8` | **Seule couleur émissive** : le portail et le cœur de la machine |

Les faces éclairées tirent vers un jaune « beurre frais ». Attention : une palette pastel peut noyer la silhouette du héros dans l'allée.

## Formes et matières

- Surfaces entièrement mates et poudrées : carton, balsa peint à la gouache, pastel sec. Aucun reflet ni spéculaire.
- Formes trapues, coins chanfreinés, biseaux doux, légères asymétries.
- Héros aux proportions de figurine en bois tourné : grosse tête à facettes, corps trapu, jambes courtes.
- Couleurs de sommets avec l'occlusion ambiante cuite et un léger dégradé vertical. Normales lissées autour des biseaux.
- **Budget** : 300 à 900 triangles par élément principal ; moins de 60 appels de rendu et moins de 45 000 triangles visibles, décor fusionné par matériau.

## Lumière et rendu (Babylon.js)

- `StandardMaterial` avec `specularColor` à noir.
- `DirectionalLight` rasante avec `ShadowGenerator` en PCF doux, 1024 px.
- `HemisphericLight` à deux tons : ciel crème, rebond terre cuite.
- Pas de `GlowLayer` global. Seul le portail est émissif, avec un halo additif plat sur un plan.
- Brouillard `FOGMODE_EXP2` abricot (densité à régler).
- Étalonnage chaud et léger grain de papier (valeurs à régler).
- Lumière dorée de petit matin, rasante, filtrée d'abord par les vitres du métro puis par la verrière de la salle. Contraste modéré, longues ombres teintées de lavande.

## Lieux prévus

- **Métro aérien** : rame claire, banquettes sauge, sol terre cuite, murs crème, poignées en papier, lumière rasante par des fenêtres arrondies, aucun brillant de plastique.
- **Salle d'arcade** : galerie de quartier sous une verrière cintrée à l'aube, bornes chanfreinées mates en terre cuite, sauge, ocre et ardoise, carrelage crème, rayons de lumière, pas d'éblouissement de néon. Plan : entrée à gauche, deux rangées de bornes, la borne n° 7 qui luit tout au fond à droite.
- **Intérieur de la machine** : immense et non euclidien, escaliers en origami flottants, passerelles céladon rétroéclairées sous un ciel abricot et lavande, sans plafond ni sol.

## Interface

- Polices : Fredoka pour l'interface, Nunito pour les textes longs (Fraunces sert seulement au document de direction artistique).
- Du papier découpé posé sur la scène, pas des cartes web : rubans à bord déchiré pour les titres, logements en creux pour les objets, ruban adhésif et ombres de contact.
- Texte de jeu crème cerné d'encre. La sélection est une bande terre cuite qui glisse derrière l'entrée, avec une flèche ocre.
- HUD : repère d'objectif au-dessus de la cible (avec la distance, par exemple « 6 m »), invite à maintenir avec jauge (« E Maintenir Examiner la borne »), glyphes de touches façon touches de clavier, notifications qui glissent.
- **Écran de pause** : la scène se fige, l'image se floute et s'assombrit du côté du menu, une carte du lieu à droite. Menu : Reprendre, Options, Commandes, Accessibilité, Retour au titre. Infos : lieu, objectif, temps de jeu, oiseaux de calque trouvés. Options : volumes général, musique et effets, sensibilité de la souris, qualité graphique. Commandes : bascule AZERTY / QWERTY, deux touches par action, une touche déjà prise est échangée, chaque changement s'annule ; Échap et Tab sont réservés aux menus. Accessibilité : sous-titres, atténuer les clignotements, texte agrandi, repère d'objectif toujours visible. Le retour au titre demande confirmation (la progression depuis le dernier point de passage est perdue).
- **Carnet à souches** (inventaire, piste à discuter) : carnet à spirale où chaque objet ramassé est collé dans un logement comme un timbre découpé, la page de droite le montre en grand avec une note manuscrite ; l'onglet Journal sert aussi de suivi de quête. Objets d'exemple : ticket composté, jeton en laiton, plan plié, note du client, oiseau de calque, fusible fendu.

## Images de référence

Prompts complets sur la page de direction artistique. Fichiers à déposer dans `docs/maping/references/` :

| Fichier | Contenu |
| --- | --- |
| `scene.webp` | Capture de jeu 16:9 : caméra à la troisième personne derrière et au-dessus du héros, perspective centrale symétrique dans l'allée, borne en panne à 6 m dont l'écran céladon s'ouvre sur un paysage en livre animé, un client la montre du doigt. **Cible principale de la salle d'arcade.** |
| `arcade.webp` | La salle d'arcade sous sa verrière à l'aube |
| `carte.webp` | Plan vu de dessus de la galerie (pour le placement) |
| `metro.webp` | Intérieur du métro aérien |
| `interieur.webp` | Intérieur non euclidien de la machine |
| `matieres.webp` | Planche de six matières mates sur des formes chanfreinées |
| `titre.webp` | Écran titre |
| `heros.webp` | Héros de face, de trois quarts et de dos |
| `objets/*.webp` | Icônes des six objets |
