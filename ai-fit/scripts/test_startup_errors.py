import tempfile
import unittest
from pathlib import Path
from startup_errors import gpu_startup_error


class StartupErrorsTests(unittest.TestCase):
    def test_policy_block_is_explained_without_changing_the_log(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'gpu-error.log'
            content=b'ImportError: DLL load failed: An Application Control policy has blocked this file.\n'
            path.write_bytes(content)
            message=gpu_startup_error(path)
            self.assertIn('blocked by Windows Application Control',message)
            self.assertIn('approved runtime',message)
            self.assertEqual(path.read_bytes(),content)

    def test_an_old_policy_failure_does_not_misdiagnose_a_new_attempt(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'gpu-error.log'
            old=b'An Application Control policy has blocked this file.\n'
            path.write_bytes(old+b'RuntimeError: Another startup failure\n')
            self.assertNotIn('blocked by Windows Application Control',gpu_startup_error(path,len(old)))

    def test_missing_log_remains_an_actionable_generic_error(self):
        self.assertIn('GPU startup failed. See',gpu_startup_error('missing-startup-log.txt'))
