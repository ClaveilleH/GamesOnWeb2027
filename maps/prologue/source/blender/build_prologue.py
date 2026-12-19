"""Générer le Prologue depuis la racine du dépôt.

blender -b --factory-startup --python-exit-code 1 -P maps/prologue/source/blender/build_prologue.py -- .dream-loop/prologue/tour-5
Après le dossier, préciser éventuellement test, rapide ou les vues (p1 p2 ... bas bouche plan).
"""

from pathlib import Path
import collections
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from atelier import options, scene

# Chaque module assemble ses pièces dans sa collection à l'import.
import rame, ouvrage, rue, paris  # noqa: F401

counts = collections.Counter()
for objet in scene.objects:
    if objet.type == "MESH":
        assert objet.get("collider") in ("mesh", "none"), objet.name
        assert "Col" in objet.data.color_attributes, objet.name
        triangles = sum(len(face.vertices) - 2 for face in objet.data.polygons)
        assert triangles <= 900, (objet.name, triangles)
        counts[objet.users_collection[0].name] += triangles
print("TRIANGLES", counts, sum(counts.values()), flush=True)
assert sum(counts.values()) < 100_000, counts
import mesures  # noqa: F401

if "test" not in options:
    import sortie  # noqa: F401
