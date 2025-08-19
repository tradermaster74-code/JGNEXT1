import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
tests = root / 'src' / 'api' / 'v1' / 'test_api.py'
out = Path(r'C:/Projeto JGNEXT7/test_output.txt')
cmd = [sys.executable, '-m', 'pytest', str(tests), '-q', '-rA']
print('Running:', ' '.join(cmd))
proc = subprocess.run(cmd, capture_output=True, text=True)
out.write_text(proc.stdout + "\n" + proc.stderr, encoding='utf-8')
print('Exit code:', proc.returncode)
print('Wrote:', out)
