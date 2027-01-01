from pathlib import Path
import argparse,re
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,required=True)
p.add_argument('--tree',type=Path)
p.add_argument('--seed',type=int,default=47)
p.add_argument('--wind',type=float,default=1)
p.add_argument('--clusters',type=int,default=32000)
a=p.parse_args()
if not(0<=a.wind<=1.8 and 1000<=a.clusters<=80000):p.error('wind 0..1.8, clusters 1000..80000')
root = Path(__file__).resolve().parents[1]
data = (a.tree or root / 'assets/oak.js').read_text(encoding='utf-8-sig')
match = re.search(r'vcount=(\d+),mesh64="([a-zA-Z0-9+/=]+)"', data)
if not match:
    p.error('Expected EP04 mesh.js')
s = (root / 'demo.html').read_text(encoding='utf-8')
for old, new in [
    ('<script src="assets/oak.js">', '<script>const ' + match[0] + ';'),
    ('let seed=47;', f'let seed={a.seed};'),
    ('j<32000;', f'j<{a.clusters};'),
    ('id="power" type=range min=0 max=1.8 step=.01 value="1"', f'id="power" type=range min=0 max=1.8 step=.01 value="{a.wind}"'),
]:
    if s.count(old) != 1:
        p.error('Template changed: ' + old)
    s = s.replace(old,new)
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('x',encoding='utf-8') as f:f.write(s)
print('OK',a.out)
