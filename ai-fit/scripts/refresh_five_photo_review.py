"""Keep the private visual review current while the inventory audit runs."""
from pathlib import Path
import subprocess,sys,json,time
root=Path(__file__).resolve().parents[1]
for _ in range(480):
 subprocess.run([sys.executable,str(root/'scripts/build_five_photo_review.py')],cwd=root,check=True)
 try:
  status=json.loads((root/'instance/five-photo-audit/run/progress.json').read_text())['status']
  if status in ('complete','error','checkpointed'):break
 except (OSError,ValueError,KeyError):pass
 time.sleep(30)
