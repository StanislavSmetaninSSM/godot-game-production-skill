# Verification

GODOT_BIN points at the Godot 4.7 console executable. Set LOCAL_2D_DISPLAY=1 for actual viewport readback. Run python -B -m unittest discover -s tests -p test_smooth_2d.py -v. Then run full repository and package discovery plus node tests/test_grid.js. Enable the pre-existing local 3D checks with BLENDER_BIN and LOCAL_3D_DISPLAY. Check the final case archive on a fresh import and decode the video.
