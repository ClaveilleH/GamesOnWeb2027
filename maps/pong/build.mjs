// Assemble maps/pong/source/pong.glb (export de pong.blend) en public/models/maps/pong.glb (npm run maps).
// Deux salles de test : A (écran vertical) et B (écran couché), séparées de 40 m. Voir docs/maping/.
import { fileURLToPath } from "node:url";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, flatten, join, quantize, unpartition, weld } from "@gltf-transform/functions";

const here = (path) => fileURLToPath(new URL(path, import.meta.url));
const INPUT = here("source/pong.glb");
const OUTPUT = here("../../public/models/maps/pong.glb");

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const document = await io.read(INPUT);
const scene = document.getRoot().getDefaultScene();
scene.setExtras({});

// Les nœuds vides (départ, portails) disparaissent avec flatten et join : on les remet après.
const markers = [];
scene.traverse((node) => {
  const extras = node.getExtras();
  if (!node.getMesh() && (extras.spawn || extras.portail)) {
    markers.push({ name: node.getName(), matrix: node.getWorldMatrix(), extras });
  }
});

await document.transform(weld(), dedup(), flatten());

// Chaque salle a ses propres groupes : join ne fusionne qu'au sein d'un même parent, ce qui garde des
// boîtes englobantes par salle (sinon l'écran et les murs de A et B, à 40 m l'un de l'autre, n'en feraient qu'un).
// Les balles restent chacune dans leur propre nœud (elles deviendront mobiles), sans collision pour l'instant.
// Le reste sans collision (écran du terrain, plans de portail) est regroupé sous « decors_<salle> ».
const rooms = {};
const group = (room, kind, extras) => {
  const key = `${kind}_${room}`;
  if (!rooms[key]) {
    rooms[key] = document.createNode(key).setExtras(extras);
    scene.addChild(rooms[key]);
  }
  return rooms[key];
};
for (const node of scene.listChildren()) {
  if (!node.getMesh()) continue;
  const name = node.getName();
  const room = name.startsWith("B_") ? "B" : "A";
  if (name.endsWith("_balle")) {
    const holder = document.createNode(`${name}_groupe`).setExtras({ collider: "none" });
    holder.addChild(node);
    scene.addChild(holder);
  } else if (node.getExtras().collider === "none") {
    group(room, "decors", { collider: "none" }).addChild(node);
  } else {
    group(room, "salle", {}).addChild(node);
  }
}

await document.transform(join(), quantize({ quantizeNormal: 8 }), unpartition());

for (const { name, matrix, extras } of markers) {
  scene.addChild(document.createNode(name).setMatrix(matrix).setExtras(extras));
}
await io.write(OUTPUT, document);
console.log(`Map écrite : ${OUTPUT}`);
