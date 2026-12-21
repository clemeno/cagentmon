import pathlib, re, sys, xml.etree.ElementTree as ET

folder = pathlib.Path(__file__).parent
doc = (folder / '../../docs/spinner-verbs.md').read_text(encoding='utf-8')
verbs = [v.strip() for l in doc.splitlines() if l.startswith('- **') and '**:' in l for v in l.split('**:', 1)[1].split(',')]
names = [re.sub(r'[^a-z0-9-]+', '', v.lower()) + '.svg' for v in verbs]
banned = ('<text', '<style', 'style=', 'Gradient', '<filter', 'opacity', '<image')

problems, missing, cards = [], [], []
# motions.txt: each verb's motion, bob for those on no line
MOTIONS = {
	'bob': '0%,100%{transform:scale(1.1)}50%{transform:scale(1.1) translateY(-3%)}',
	'bounce': '0%,100%{transform:scale(1.1);animation-timing-function:ease-out}50%{transform:scale(1.1) translateY(-4.5%);animation-timing-function:ease-in}',
	'sway': '0%,100%{transform:scale(1.1) rotate(-2.5deg)}50%{transform:scale(1.1) rotate(2.5deg)}',
	'shake': '0%,30%,100%{transform:scale(1.1)}6%{transform:scale(1.1) translateX(-1.5%)}12%{transform:scale(1.1) translateX(1.5%)}18%{transform:scale(1.1) translateX(-1.5%)}24%{transform:scale(1.1) translateX(1.5%)}',
	'pulse': '0%,100%{transform:scale(1.1)}50%{transform:scale(1.16)}',
	'drift': '0%,100%{transform:scale(1.1) translateX(-4%)}50%{transform:scale(1.1) translateX(4%)}',
}
PERIODS = {'bob': 2.4, 'bounce': 0.8, 'sway': 2.4, 'shake': 1.2, 'pulse': 1.6, 'drift': 3.2}
motion = {}
for l in (folder / 'motions.txt').read_text(encoding='utf-8').splitlines():
	if not l.strip() or l.startswith('#'):
		continue
	kind, _, stems = l.partition(':')
	if kind not in MOTIONS:
		problems.append(f'motions.txt: unknown motion {kind}')
	for stem in stems.split():
		if stem + '.svg' not in names:
			problems.append(f'motions.txt: {stem} is not a verb')
		if stem in motion:
			problems.append(f'motions.txt: {stem} is both {motion[stem]} and {kind}')
		motion[stem] = kind
for name in names:
	p = folder / name
	if not p.exists():
		missing.append(name[:-4])
		continue
	text = p.read_text(encoding='utf-8')
	try:
		root = ET.fromstring(text)
	except ET.ParseError as e:
		problems.append(f'{name}: invalid XML ({e})')
		continue
	first = next(iter(root), None)
	if root.get('viewBox') != '0 0 600 600':
		problems.append(f'{name}: viewBox is not 0 0 600 600')
	if first is None or first.tag.split('}')[-1] != 'rect' or first.get('fill') != '#ffffff':
		problems.append(f'{name}: first element is not the white background rect')
	problems += [f'{name}: contains {b}' for b in banned if b in text]
	kind = motion.get(name[:-4], 'bob')
	cards.append(f'<figure><div class="frame"><img class="{kind}" src="{name}" width="200" height="200"></div><figcaption>{name[:-4]} · {kind}</figcaption></figure>')
extra = sorted(p.name for p in folder.glob('*.svg') if p.name not in names)
if extra:
	problems.append('not a verb: ' + ', '.join(extra))
css = ('figure{margin:6px;text-align:center}figcaption{font:12px sans-serif}'
	'.frame{width:200px;height:200px;overflow:hidden;border:1px solid #ddd}.frame img{display:block}'
	# no prefers-reduced-motion rule: this page is there to preview the motions
	+ ''.join(f'@keyframes {k}{{{v}}}.{k}{{animation:{k} {PERIODS[k]}s ease-in-out infinite}}' for k, v in MOTIONS.items()))
(folder / 'gallery.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{css}</style><body style="background:#fff"><div style="display:flex;flex-wrap:wrap">' + ''.join(cards) + '</div></body>', encoding='utf-8')
print(f'{len(cards)}/{len(names)} drawn' + (f'; missing: {", ".join(missing)}' if missing else ''))
print('\n'.join(problems) if problems else 'no problems')
sys.exit(1 if problems else 0)
