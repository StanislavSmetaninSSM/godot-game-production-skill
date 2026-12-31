"""Exercise jump edges and grace windows in the actual engine, outside an imported project."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class JumpInputTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('GODOT_BIN'), 'needs GODOT_BIN')
    def test_jump_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'project.godot').write_text('config_version=5\n', encoding='utf-8')
            shutil.copy(HERE.parent / 'godot-game-production/scripts/jump_input.gd', root)
            shutil.copy(HERE / 'jump_probe.gd', root)
            result = subprocess.run([os.environ['GODOT_BIN'], '--headless', '--path', tmp,
                                     '--quit-after', '60', '--script', 'res://jump_probe.gd'],
                                    text=True, capture_output=True, timeout=25)
            log = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, log)
            self.assertNotIn('ERROR', log)
            self.assertIn('JUMP PASS', result.stdout)
