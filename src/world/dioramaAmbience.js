import { VertexBuffer } from "@babylonjs/core/Buffers/buffer";
import { Material } from "@babylonjs/core/Materials/material";
import { StandardMaterial } from "@babylonjs/core/Materials/standardMaterial";
import { Color3 } from "@babylonjs/core/Maths/math.color";
import { Vector3 } from "@babylonjs/core/Maths/math.vector";

// Ambiance des maps du style « Diorama Craie » (docs/maping/STYLE.md) : `diorama` et `prologue`.
// L'occlusion (et pour `diorama` la lumière des puits) est cuite dans les couleurs de sommets ; le jeu
// n'ajoute qu'un modelé léger et l'unique ombre. Les matériaux portent les noms donnés dans Blender :
//   coque (sol, murs, structures), decor (objets qui portent une ombre), ecran, lumiere et ciel
//   (non éclairés), vitre et verriere (translucides).
const EMISSIVE = new Set(["ecran", "lumiere", "ciel"]);
const TRANSLUCENT = new Set(["vitre", "verriere"]);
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
  material.transparencyMode = TRANSLUCENT.has(source.name) ? Material.MATERIAL_ALPHABLEND : Material.MATERIAL_OPAQUE;
  if (TRANSLUCENT.has(source.name)) material.alpha = source.alpha;
  // Le ciel et les plans lointains portent déjà leur brume.
  if (source.name === "ciel") material.fogEnabled = false;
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

// Réglages propres à chaque map.
const SETTINGS = {
  // Salle fermée : soleil venu des puits de lumière, brume courte.
  diorama: {
    ambient: { sky: "#fff1dc", ground: "#c98f78", intensity: 0.72 },
    sun: { direction: [0.45, -1, 0.3], color: "#ffe3b5", intensity: 0.66, frustum: 15, maxZ: 45 },
    fog: { color: "#e0bd9e", start: 5, end: 42 },
  },
  // Plein air : soleil bas venu de +X (Blender), la ville s'étend sur des centaines de mètres.
  prologue: {
    ambient: { sky: "#f3e4f0", ground: "#c98f78", intensity: 0.75 },
    sun: { direction: [-1, -0.35, -0.25], color: "#ffe3b5", intensity: 0.7, frustum: 120, maxZ: 300 },
    fog: { color: "#d9c3d6", start: 60, end: 480 },
  },
};

export const DIORAMA_MAPS = Object.keys(SETTINGS);

export function applyDioramaAmbience(scene, mapKey, { ambient, sun, shadows, meshes }) {
  const settings = SETTINGS[mapKey];
  const materials = new Map();
  for (const mesh of meshes) {
    const source = mesh.material;
    if (!source) continue;
    if (!materials.has(source)) materials.set(source, createMatte(scene, source));
    encodeColors(mesh);
    mesh.material = materials.get(source);
    // Seuls les objets (et le joueur) projettent : murs, sols et ciel mettraient tout à l'ombre.
    if (source.name !== "decor") shadows.removeShadowCaster(mesh, false);
  }
  for (const source of materials.keys()) source.dispose();

  ambient.diffuse = Color3.FromHexString(settings.ambient.sky);
  ambient.groundColor = Color3.FromHexString(settings.ambient.ground);
  ambient.intensity = settings.ambient.intensity;

  sun.direction = new Vector3(...settings.sun.direction).normalize();
  sun.direction.scaleToRef(-20, sun.position);
  sun.diffuse = Color3.FromHexString(settings.sun.color);
  sun.intensity = settings.sun.intensity;
  sun.shadowFrustumSize = settings.sun.frustum;
  sun.shadowMaxZ = settings.sun.maxZ;
  shadows.mapSize = 1024;
  shadows.setDarkness(0.1);

  // Linéaire : le rendu des portails impose ce mode et reprend ces valeurs.
  scene.fogColor = Color3.FromHexString(settings.fog.color);
  scene.fogStart = settings.fog.start;
  scene.fogEnd = settings.fog.end;
}
