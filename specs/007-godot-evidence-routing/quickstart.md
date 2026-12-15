# Release validation

Use Python with Pillow, NumPy and PyYAML in a development environment. Set GODOT_BIN and BLENDER_BIN to executables. For Mono, check dotnet --list-sdks in the same process. Set LOCAL_3D_DISPLAY=1 for the existing rendered fixture. Run python -B -m unittest discover -s tests -v and python -B -m unittest discover -s godot-game-production/tests -v. Inspect engine coverage, skips and tests/behavioral examples. Validate the packaged skill independently. Confirm README, metadata, main, tag and installed bytes.
