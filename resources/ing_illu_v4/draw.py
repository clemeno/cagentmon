"""Draws and checks the illustrations of scenes*.py, one SVG per spinner verb, and gallery.html:
python -I draw.py [verb…]"""
import pathlib, re, sys, xml.etree.ElementTree as ET

folder = pathlib.Path(__file__).parent
sys.path.insert(0, str(folder))
sys.dont_write_bytecode = True
import kit
import scenes_a_c, scenes_d_h, scenes_i_p, scenes_q_z, scenes_states, scenes_activity, actions

doc = (folder / '../../docs/spinner-verbs.md').read_text(encoding='utf-8')
# a state's file starts with `state-`: "thinking" is one, and Thinking a verb; an activity's with `activity-`
verbs = [{'State': 'state-', 'Activity': 'activity-'}.get(l[4:].split('**')[0], '') + v.strip() for l in doc.splitlines() if l.startswith('- **') and '**:' in l for v in l.split('**:', 1)[1].split(',')]
names = [re.sub(r'[^a-z0-9-]+', '', v.lower()) for v in verbs]
scenes = kit.SCENES
# whose characters keep their own gesture, as those of the states and the activities
STATUSES = ('waitingforapiresponse', 'compactingconversation', 'compact')
# what cagentmon's renderer (src/art.rs) cannot play or draw, or draws slowly
BANNED = ('<text', '<style', 'style=', '<filter', '<image', '<mask', '<animate ', '<animateMotion', '<set', 'begin=', 'nan', 'inf')
ANIM = re.compile(r'<g><animateTransform attributeName="transform" type="(?:rotate|translate|scale)" values="([^"]+)" keyTimes="([^"]+)" dur="([\d.]+)s" repeatCount="indefinite"/>')


def problems(text):
	"""What is wrong with the SVG `text`."""
	out = [f'contains {b}' for b in BANNED if b in text]
	try:
		ET.fromstring(text)
	except ET.ParseError as e:
		out.append(f'invalid XML ({e})')
	found = ANIM.findall(text)
	if not found or len(found) != text.count('<animateTransform'):
		out.append('no motion, or one not in the form cagentmon plays')
	if len({d for *_, d in found}) > 1 or any(not 0 < float(d) <= 4 for *_, d in found):
		out.append('its motions do not share one duration of 4 s at most')
	for values, times, _ in found:
		t = [float(x) for x in times.split(';')]
		if len(t) != len(values.split(';')) or t[0] != 0 or t[-1] != 1 or t != sorted(t):
			out.append(f'keyTimes {times} do not rise from 0 to 1, one per value')
			break
	return out


if __name__ == '__main__':
	bad = [f'{v}: no scene' for v in names if v not in scenes] + [f'{v}: a scene for no verb' for v in scenes if v not in names]
	for name in sys.argv[1:] or [v for v in names if v in scenes]:
		dur, draw = scenes[name]
		acting = name not in STATUSES and not name.startswith(('state-', 'activity-'))
		kit.start(dur, acting)
		text = kit.finish(draw())
		bad += [f'{name}: {p}' for p in problems(text)]
		bad += [f'{name}: does not do {a}' for a in kit.ACTS if acting and f'<!--for {a}-->' not in text]
		(folder / f'{name}.svg').write_text(text, encoding='utf-8', newline='\n')
	cards = ''.join(f'<figure><img src="{v}.svg" width="240" height="240" loading="lazy"><figcaption>{v}</figcaption></figure>' for v in names if v in scenes)
	(folder / 'gallery.html').write_text('<!doctype html><meta charset="utf-8"><style>body{background:#0a0a0a;color:#aaa;font:12px sans-serif;display:flex;flex-wrap:wrap}figure{margin:6px;text-align:center}img{border-radius:12px}</style>' + cards, encoding='utf-8', newline='\n')
	print('\n'.join(bad) or f'{len(names)} verbs, no problems')
	sys.exit(bool(bad))
