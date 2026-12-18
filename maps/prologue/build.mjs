// Optimise source/prologue.glb (exporté de source/prologue.blend par les scripts de source/blender/) en public/models/maps/prologue.glb (npm run maps).
// La géométrie, les couleurs de sommets cuites et le départ sont définis dans la source.
import { fileURLToPath } from "node:url";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, flatten, join, quantize, unpartition, weld } from "@gltf-transform/functions";

const here = (path) => fileURLToPath(new URL(path, import.meta.url));
const OUTPUT = here("../../public/models/maps/prologue.glb");

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const document = await io.read(here("source/prologue.glb"));
const scene = document.getRoot().getDefaultScene();

// flatten et join suppriment les nœuds vides : le départ est relevé puis rétabli.
const spawns = [];
scene.traverse((node) => {
  if (node.getExtras().spawn) {
    spawns.push({ name: node.getName(), matrix: node.getWorldMatrix(), extras: node.getExtras() });
  }
});

// Les matériaux ne diffèrent que par leur nom, dont dépend l'ambiance : dedup ne doit pas les confondre.
await document.transform(weld(), dedup({ keepUniqueNames: true }), flatten());

// Ce parent empêche join de mêler les maillages sans collision aux obstacles.
const decorations = document.createNode("decors").setExtras({ collider: "none" });
for (const node of scene.listChildren()) {
  if (node.getExtras().collider === "none") decorations.addChild(node);
}
scene.addChild(decorations);
// Couleurs sur 16 bits : elles sont linéaires, 8 bits feraient des paliers dans les ombres.
await document.transform(join(), quantize({ quantizeNormal: 8, quantizeColor: 16 }), unpartition());

for (const { name, matrix, extras } of spawns) {
  scene.addChild(document.createNode(name).setMatrix(matrix).setExtras(extras));
}
await io.write(OUTPUT, document);
console.log(`Map écrite : ${OUTPUT}`);
