import pathlib, re, sys, xml.etree.ElementTree as ET

folder = pathlib.Path(__file__).parent
doc = (folder / '../../docs/spinner-verbs.md').read_text(encoding='utf-8')
verbs = [v.strip() for l in doc.splitlines() if l.startswith('- **') and '**:' in l for v in l.split('**:', 1)[1].split(',')]
names = [re.sub(r'[^a-z0-9-]+', '', v.lower()) + '.svg' for v in verbs]
banned = ('<text', '<style', 'style=', 'Gradient', '<filter', 'opacity', '<image', '<animate ', '<animateMotion', '<set', 'begin=', 'calcMode', 'additive', 'accumulate')
# the one animation form cagentmon plays (src/art.rs): a part wrapped in <g><animateTransform .../>...</g>
ANIM = re.compile(r'<g><animateTransform attributeName="transform" type="(rotate|translate|scale)" values="([^"]+)"(?: keyTimes="([^"]+)")? dur="([\d.]+)s" repeatCount="indefinite"/>')
ARITY = {'rotate': (1, 3), 'translate': (1, 2), 'scale': (1, 2)}

def animation_problems(name, text):
	found = list(ANIM.finditer(text))
	if len(found) != text.count('<animateTransform'):
		return [f'{name}: an animateTransform is not <g><animateTransform attributeName="transform" type=… values=… [keyTimes=…] dur="…s" repeatCount="indefinite"/>']
	out = []
	if len({m[4] for m in found}) > 1:
		out.append(f'{name}: its parts have different durations')
	for m in found:
		kind, values, times, dur = m[1], m[2].split(';'), m[3], float(m[4])
		counts = {len(v.split()) for v in values}
		if len(values) < 2 or len(counts) > 1 or counts.pop() not in ARITY[kind]:
			out.append(f'{name}: {kind} values "{m[2]}" are not 2 or more entries of {" or ".join(map(str, ARITY[kind]))} numbers')
		if not 0 < dur <= 4:
			out.append(f'{name}: dur {dur}s is not within 4 s')
		if times:
			t = [float(x) for x in times.split(';')]
			if len(t) != len(values) or t[0] != 0 or t[-1] != 1 or t != sorted(t):
				out.append(f'{name}: keyTimes "{times}" do not rise from 0 to 1, one per value')
	return out

problems, missing, cards = [], [], []
animated = 0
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
	problems += animation_problems(name, text)
	animated += '<animateTransform' in text
	cards.append(f'<figure style="margin:6px;text-align:center"><img src="{name}" width="200" height="200" style="border:1px solid #ddd"><figcaption style="font:12px sans-serif">{name[:-4]}{' ▶' if '<animateTransform' in text else ''}</figcaption></figure>')
extra = sorted(p.name for p in folder.glob('*.svg') if p.name not in names)
if extra:
	problems.append('not a verb: ' + ', '.join(extra))
(folder / 'gallery.html').write_text('<!doctype html><meta charset="utf-8"><body style="background:#fff"><div style="display:flex;flex-wrap:wrap">' + ''.join(cards) + '</div></body>', encoding='utf-8')
print(f'{len(cards)}/{len(names)} drawn, {animated} animated' + (f'; missing: {", ".join(missing)}' if missing else ''))
print('\n'.join(problems) if problems else 'no problems')
sys.exit(1 if problems else 0)
