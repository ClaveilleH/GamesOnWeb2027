import { VertexBuffer } from "@babylonjs/core/Buffers/buffer";
import { Material } from "@babylonjs/core/Materials/material";
import { StandardMaterial } from "@babylonjs/core/Materials/standardMaterial";
import { Color3 } from "@babylonjs/core/Maths/math.color";
import { Vector3 } from "@babylonjs/core/Maths/math.vector";

// Ambiance de la map `diorama` (style « Diorama Craie », docs/maping/STYLE.md). La lumière des puits,
// l'occlusion et la lueur de l'écran sont cuites dans les couleurs de sommets ; le jeu n'ajoute qu'un
// modelé léger et l'unique ombre. Les matériaux portent les noms donnés dans Blender :
//   coque (sol, murs, plafond), decor (bornes), ecran et lumiere (émissifs).
const EMISSIVE = new Set(["ecran", "lumiere"]);
// Part de la couleur cuite affichée telle quelle, et part modulée par les lumières de la scène.
const BAKED = 0.68;
const LIT = 0.3;

// glTF stocke les couleurs de sommets en linéaire ; StandardMaterial travaille en sRGB.
const toSrgb = (value) => (value <= 0.0031308 ? value * 12.92 : 1.055 * value ** (1 / 2.4) - 0.055);

function encodeColors(mesh) {
  const colors = mesh.getVerticesData(VertexBuffer.ColorKind);
  if (!colors) return;
  const stride = mesh.getVertexBuffer(VertexBuffer.ColorKind).getSize();
  const encoded = Float32Array.from(colors, (value, i) => (i % stride === 3 ? value : toSrgb(value)));
  mesh.setVerticesData(VertexBuffer.ColorKind, encoded, false, stride);
}

function createMatte(scene, source) {
  const material = new StandardMaterial(source.name, scene);
  material.specularColor = Color3.Black();
  // Les couleurs de sommets ont un canal alpha : sans cela, la pièce passerait par le rendu transparent.
  material.transparencyMode = Material.MATERIAL_OPAQUE;
  material.backFaceCulling = source.backFaceCulling;
  material.sideOrientation = source.sideOrientation;
  material.twoSidedLighting = source.twoSidedLighting;
  if (EMISSIVE.has(source.name)) {
    material.disableLighting = true;
    material.diffuseColor = Color3.Black();
    material.emissiveColor = Color3.White();
  } else {
    material.diffuseColor = new Color3(LIT, LIT, LIT);
    material.emissiveColor = new Color3(BAKED, BAKED, BAKED);
  }
  return material;
}

export function applyDioramaAmbience(scene, { ambient, sun, shadows, meshes }) {
  const materials = new Map();
  for (const mesh of meshes) {
    const source = mesh.material;
    if (!source) continue;
    if (!materials.has(source)) materials.set(source, createMatte(scene, source));
    encodeColors(mesh);
    mesh.material = materials.get(source);
    // La pièce est fermée : les murs et le plafond mettraient tout le sol à l'ombre. Seules les bornes
    // (et le joueur) projettent.
    if (source.name !== "decor") shadows.removeShadowCaster(mesh, false);
  }
  for (const source of materials.keys()) source.dispose();

  // Ciel crème, rebond terre cuite.
  ambient.diffuse = Color3.FromHexString("#fff1dc");
  ambient.groundColor = Color3.FromHexString("#c98f78");
  ambient.intensity = 0.72;

  // Soleil du matin venu des puits de lumière, légèrement de côté.
  sun.direction = new Vector3(0.45, -1, 0.3).normalize();
  sun.direction.scaleToRef(-20, sun.position);
  sun.diffuse = Color3.FromHexString("#ffe3b5");
  sun.intensity = 0.66;
  // Une seule ombre, resserrée sur le couloir.
  sun.shadowFrustumSize = 15;
  sun.shadowMaxZ = 45;
  shadows.mapSize = 1024;
  shadows.setDarkness(0.1);

  // Brume abricot légère. Linéaire : le rendu des portails impose ce mode et reprend ces valeurs.
  scene.fogColor = Color3.FromHexString("#e0bd9e");
  scene.fogStart = 5;
  scene.fogEnd = 42;
}
