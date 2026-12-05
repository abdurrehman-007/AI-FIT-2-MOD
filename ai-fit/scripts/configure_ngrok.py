"""Save an existing ngrok authtoken locally without echoing it or using argv."""
from pathlib import Path
import getpass
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
config = ROOT / 'instance/ngrok.yml'
print('AI-FIT: connect your existing FREE ngrok account.')
print('Copy Your Authtoken from the ngrok dashboard and paste it below.')
print('Input is hidden. Never paste the token into chat. Press Enter after pasting.')
print('Paste with right-click inside this console. In Windows Terminal, Ctrl+Shift+V also works.')
print('No letters or stars will appear. Press Enter to check how many characters were received.')
while True:
    token = getpass.getpass('ngrok authtoken (hidden): ').strip()
    print('Received ' + str(len(token)) + ' characters. The token itself is not displayed.')
    if len(token) >= 20 and not any(c.isspace() or ord(c) < 32 for c in token):
        break
    print('Token was empty or invalid. Copy only Your Authtoken, then right-click to paste and press Enter again.')
    print('Press Ctrl+C to cancel without saving.')
config.parent.mkdir(exist_ok=True)
config.touch(exist_ok=True)
if os.name == 'nt':
    sid = subprocess.check_output(['whoami', '/user', '/fo', 'csv', '/nh'], text=True)
    import csv
    sid = next(csv.reader([sid.strip()]))[1]
    result = subprocess.run(['icacls', str(config), '/inheritance:r', '/grant:r', '*' + sid + ':(F)'], capture_output=True)
    if result.returncode:
        raise SystemExit('Could not protect the local token file. Token was not saved.')
config.write_text('version: "2"\nauthtoken: ' + json.dumps(token) + '\n', encoding='utf8')
token = None
print('Configured. The token is stored only in the ignored instance/ngrok.yml file.')
input('Return to Codex and say done. Press Enter to close this window.')
