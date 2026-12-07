"""Configured startup reaches the public service without launcher recursion."""
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch,Mock
import run_live


class LiveEntrypointTests(unittest.TestCase):
    def test_existing_run_local_command_delegates_to_live_when_configured(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'scripts').mkdir();(root/'instance').mkdir()
            (root/'instance/ngrok.yml').write_text('fixture config')
            entry=root/'scripts/run_local.py'
            entry.write_text(Path(run_live.ROOT/'scripts/run_local.py').read_text())
            with patch('sys.argv',[str(entry)]),patch('os.chdir'), \
                    patch('subprocess.run',return_value=Mock(returncode=0)) as launch:
                with self.assertRaises(SystemExit) as exit:
                    runpy.run_path(str(entry),run_name='__main__')
            self.assertEqual(exit.exception.code,0)
            self.assertEqual(Path(launch.call_args.args[0][-1]),root/'scripts/run_live.py')
            self.assertTrue(launch.call_args.kwargs['check'])

    def test_live_startup_persists_site_and_calls_local_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'instance').mkdir();(root/'instance/ngrok.yml').write_text('fixture config')
            def read(url):
                if ':4040/' in url:return {'tunnels':[{'public_url':run_live.ENDPOINT,'config':{'addr':'http://127.0.0.1:5051'}}]}
                return {'public_url':run_live.SITE}
            with patch.object(run_live,'ROOT',root),patch.object(run_live,'read',side_effect=read), \
                    patch.object(run_live.os,'chdir'),patch.object(run_live.subprocess,'run') as launch:
                run_live.main()
            self.assertIn('--local-only',launch.call_args.args[0])
            self.assertIn(run_live.SITE,(root/'instance/public-site.json').read_text())


if __name__=='__main__':unittest.main()
