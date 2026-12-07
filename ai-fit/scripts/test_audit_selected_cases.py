"""Selected-case audit resilience without model weights or production data."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch
import urllib.error
from PIL import Image
import audit_selected_cases as audit


class SelectedAuditTests(unittest.TestCase):
    def test_renderer_switch_health_503_is_retried_without_losing_case(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)/'project';(root/'instance/images').mkdir(parents=True)
            (root/'instance/gpu.key').write_text('fixture-key')
            photos=root.parent/'MODEL PICTURES';photos.mkdir()
            Image.new('RGB',(128,192),'blue').save(photos/'person.png')
            Image.new('RGB',(128,192),'green').save(root/'instance/images/garment',format='PNG')
            plan=root/'plan.json';plan.write_text(json.dumps([{'tag':'one','photo':'person.png','product_id':'p'}]))
            product={'id':'p','name':'Fixture','active':True,'image':'garment','category':'overall'}
            content=io.BytesIO();Image.new('RGB',(128,192),'red').save(content,format='JPEG')
            response=Mock();response.read.return_value=content.getvalue();response.headers={
                'X-AIFIT-Backend':'fashn','X-AIFIT-Attempts':'1'}
            opener=Mock();opener.open.return_value.__enter__=Mock(return_value=response)
            opener.open.return_value.__exit__=Mock(return_value=False)
            transient=urllib.error.HTTPError('http://fixture/health',503,'switching',{},None)
            with patch.object(audit,'ROOT',root),patch.object(audit,'source_version',return_value='fixture-v1'), \
                    patch.object(audit,'Store',return_value=Mock(get=Mock(return_value=product))), \
                    patch.object(audit.urllib.request,'build_opener',return_value=opener), \
                    patch.object(audit,'ensure_service',side_effect=[transient,None]) as check, \
                    patch.object(audit.time,'sleep') as sleep:
                audit.run(plan,root/'out')
            self.assertEqual(check.call_count,2);sleep.assert_called_once_with(3)
            self.assertEqual(opener.open.call_count,1)
            rows=(root/'out/results.jsonl').read_text().splitlines()
            self.assertEqual(len(rows),1)
            self.assertEqual(json.loads(rows[0])['status'],'technical_pass_needs_visual_review')
            self.assertEqual(json.loads((root/'out/progress.json').read_text())['status'],'complete')


if __name__=='__main__':unittest.main()
