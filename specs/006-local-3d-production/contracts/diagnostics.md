# Local diagnostic interfaces

Use the installed skill as working directory. No network or provider calls. Pass user-selected paths directly, no shell interpolation of model names.

- Blender Python imports `form_sections.py` for editable profile geometry. Inputs are ordered centers and positive semi-axes. Invalid or reversing paths fail explicitly.
- Blender runs `blender_audit.py` on a local .blend or .glb in a clean background process, writing one new directory of observations and optionally views at a declared fixed framing. Never save or export over the source.
- Local Python runs `compare_3d.py masks` on explicit masks or `compare_3d.py delivery` on source and fresh-import observations. Emit an inspectable JSON report in a new directory, plus overlay for masks. Return nonzero for invalid data and declared delivery mismatches. No metric determines artistic acceptance.
- Existing `model_artifact.py inspect` and Godot checks remain separate. The script commands and concrete field formats will ship with the skill.
