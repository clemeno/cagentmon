import pathlib, re, sys, xml.etree.ElementTree as ET

folder = pathlib.Path(__file__).parent
doc = (folder / '../../docs/spinner-verbs.md').read_text(encoding='utf-8')
verbs = [v.strip() for l in doc.splitlines() if l.startswith('- **') and '**:' in l for v in l.split('**:', 1)[1].split(',')]
names = [re.sub(r'[^a-z0-9-]+', '', v.lower()) + '.svg' for v in verbs]
banned = ('<text', '<style', 'style=', 'Gradient', '<filter', 'opacity', '<image')

problems, missing, cards = [], [], []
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
	cards.append(f'<figure style="margin:6px;text-align:center"><img src="{name}" width="200" height="200" style="border:1px solid #ddd"><figcaption style="font:12px sans-serif">{name[:-4]}</figcaption></figure>')
extra = sorted(p.name for p in folder.glob('*.svg') if p.name not in names)
if extra:
	problems.append('not a verb: ' + ', '.join(extra))
(folder / 'gallery.html').write_text('<!doctype html><meta charset="utf-8"><body style="background:#fff"><div style="display:flex;flex-wrap:wrap">' + ''.join(cards) + '</div></body>', encoding='utf-8')
print(f'{len(cards)}/{len(names)} drawn' + (f'; missing: {", ".join(missing)}' if missing else ''))
print('\n'.join(problems) if problems else 'no problems')
sys.exit(1 if problems else 0)
