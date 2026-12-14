# Decisions from the 3D comparison

- Codex has no default model provider. The Kimi default is tested. Choose authoring before provider resolution and preserve every external operation and failure path. A Blender provider shim would entangle native work with submission semantics.
- [Tools-C, a87ddcb](https://github.com/ConstantineJJ/Tools-C/tree/a87ddcb3e74178ae0cb75a2309a1502cb0469329/skills) shows the value of teaching controlled shape construction, separate artwork, assembly and delivery checks. Develop independent content and tools. No dependency, images, code or fixtures from upstream.
- The existing opaque frame comparator uses Pillow and NumPy. Use the same local dependencies for explicit masks. Compare calibrated silhouettes separately from frame appearance. Measure named visible anchors and leave uncertain ones unmeasured.
- Local engines identified as Blender 4.5.11 LTS and Godot 4.7 mono. A clean process per file avoids mutating a live scene. Use an independent Godot fixture for runtime verification. No new agent installation.
