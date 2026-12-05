"""Build the topic index for the ENT trainer page (/trenazher/).

Reads every public/probnik/data/vNN/<subject>.json and writes
public/trenazher/topics.json:

{
  "generated": "2026-12-04",
  "variants": [1, 2, ...],
  "subjects": [
    {"code": "math", "name": "Математика", "count": 400,
     "topics": [{"name": "Проценты", "n": 28, "q": [[1, 4], [3, 17], ...],
                 "aka": ["Сложные проценты"]}, ...]},
    ...
  ]
}

"q" holds question refs [variant, questionIndex] (index is 0-based inside the
variant file).

The "topic" strings in the question files come from different generators, so
the same topic has many spellings and very different granularity. The file
scripts/trainer_topics.json turns them into a short list a student can read:

  "<subject>": {
    "order":     ["Кинематика", ...],              topics shown, textbook order
    "map":       {"<raw topic>": "<topic shown>"},
    "overrides": {"<topic shown>": ["6:1", ...]}   single questions, "variant:index"
  }

A raw topic that is not in "map" (and whose question is not in "overrides")
still works: it is shown under its own name after the listed topics, and the
script prints a warning so the name can be added to the mapping.

Raw names are kept in each topic's "aka" list, so links with the raw question
topic (/trenazher/?s=physics&t=Фотоэффект) still open the right topic.

Usage: .venv\\Scripts\\python.exe scripts\\build_trainer_index.py
"""
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'public' / 'probnik' / 'data'
OUT = ROOT / 'public' / 'trenazher' / 'topics.json'
TOPICS = Path(__file__).resolve().parent / 'trainer_topics.json'

# Display order on the subject picker: profile subjects first, then the required ones.
SUBJECTS = [
    ('math', 'Математика'),
    ('physics', 'Физика'),
    ('informatics', 'Информатика'),
    ('geography', 'География'),
    ('english', 'Английский язык'),
    ('history', 'История Казахстана'),
    ('mathlit', 'Математическая грамотность'),
    ('reading', 'Грамотность чтения'),
]
NO_TOPIC = 'Без темы'


def clean(name):
    return ' '.join(str(name or '').split()) or NO_TOPIC


def group_key(name):
    return name[:1].lower() + name[1:]


def page_key(name):
    """Same normalisation as norm() in public/trenazher/index.html."""
    return clean(name).lower().replace('ё', 'е')


def variant_dirs():
    found = []
    for d in DATA.iterdir() if DATA.is_dir() else []:
        m = re.fullmatch(r'v(\d+)', d.name)
        if d.is_dir() and m:
            found.append((int(m.group(1)), d))
    return sorted(found)


def load_mapping(warnings):
    """Returns {subject: {"order": [...], "map": {group_key(raw): name}, "ov": {(variant, index): name}}}."""
    if not TOPICS.exists():
        warnings.append('%s not found: topics are grouped by their raw names' % TOPICS.name)
        return {}
    doc = json.loads(TOPICS.read_text(encoding='utf-8'))
    out = {}
    for code, cfg in doc.items():
        if code.startswith('_') or not isinstance(cfg, dict):
            continue
        order = [clean(n) for n in cfg.get('order', [])]
        mapping = {group_key(clean(raw)): clean(name) for raw, name in cfg.get('map', {}).items()}
        ov = {}
        for name, refs in cfg.get('overrides', {}).items():
            for ref in refs:
                m = re.fullmatch(r'(\d+):(\d+)', str(ref).strip())
                if not m:
                    warnings.append('%s: override %r is not "variant:index"' % (code, ref))
                    continue
                key = (int(m.group(1)), int(m.group(2)))
                if key in ov:
                    warnings.append('%s: question %s is listed in overrides twice' % (code, ref))
                ov[key] = clean(name)
        for name in sorted(set(mapping.values()) | set(ov.values())):
            if name not in order:
                warnings.append('%s: topic "%s" is used in map/overrides but missing from "order"' % (code, name))
        out[code] = {'order': order, 'map': mapping, 'ov': ov}
    return out


def build(warnings=None):
    warnings = [] if warnings is None else warnings
    variants = variant_dirs()
    if not variants:
        raise SystemExit('No variant folders found in %s' % DATA)
    codes = [c for c, _ in SUBJECTS]
    names = dict(SUBJECTS)
    # Pick up subjects added later without touching this script.
    extra = sorted({p.stem for _, d in variants for p in d.glob('*.json')} - set(codes))
    codes += extra
    mapping = load_mapping(warnings)

    subjects = []
    for code in codes:
        cfg = mapping.get(code, {'order': [], 'map': {}, 'ov': {}})
        groups = {}    # group_key(shown name) -> {"spell": Counter, "q": [...]}
        raws = {}      # group_key(raw name) -> {"spell": Counter, "to": Counter of group keys}
        unmapped = {}  # raw name -> [refs]
        used_ov = set()
        count = 0
        for num, d in variants:
            path = d / (code + '.json')
            if not path.exists():
                continue
            doc = json.loads(path.read_text(encoding='utf-8'))
            for i, q in enumerate(doc.get('questions', [])):
                raw = clean(q.get('topic'))
                rk = group_key(raw)
                if (num, i) in cfg['ov']:
                    name = cfg['ov'][(num, i)]
                    used_ov.add((num, i))
                elif rk in cfg['map']:
                    name = cfg['map'][rk]
                else:
                    name = raw
                    unmapped.setdefault(raw, []).append('%d:%d' % (num, i))
                gk = group_key(name)
                g = groups.setdefault(gk, {'spell': Counter(), 'q': []})
                g['spell'][name] += 1
                g['q'].append([num, i])
                r = raws.setdefault(rk, {'spell': Counter(), 'to': Counter()})
                r['spell'][raw] += 1
                r['to'][gk] += 1
                count += 1
        if not count:
            continue

        for num, i in sorted(set(cfg['ov']) - used_ov):
            warnings.append('%s: override %d:%d points to a question that does not exist' % (code, num, i))
        if unmapped:
            warnings.append('%s: %d raw topic name(s) are not in %s and are shown as they are:\n%s' % (
                code, len(unmapped), TOPICS.name,
                '\n'.join('      "%s" (%s)' % (raw, ', '.join(refs)) for raw, refs in sorted(unmapped.items()))))

        rank = {group_key(n): k for k, n in enumerate(cfg['order'])}
        topics = {}
        for gk, g in groups.items():
            # Most frequent spelling wins; prefer a capitalised first letter on ties.
            spell = sorted(g['spell'].items(), key=lambda kv: (-kv[1], not kv[0][:1].isupper(), kv[0]))[0][0]
            spell = spell[:1].upper() + spell[1:]
            topics[gk] = {'name': spell, 'n': len(g['q']), 'q': g['q']}

        # Every raw name becomes an alias of exactly one topic: the one "map" sends it to, or
        # (when its questions were all placed one by one) the topic that got most of them.
        owner = {page_key(t['name']): gk for gk, t in topics.items()}
        akas = {}
        for rk, r in sorted(raws.items()):
            raw = sorted(r['spell'].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            if page_key(raw) in owner:
                # The raw name is itself a shown topic, so a link with it opens that topic.
                shown = owner[page_key(raw)]
                if not r['to'][shown]:
                    warnings.append('%s: links with the raw topic "%s" open the shown topic "%s", '
                                    'which has none of its questions' % (code, raw, topics[shown]['name']))
                continue
            target = group_key(cfg['map'][rk]) if rk in cfg['map'] else None
            if not r['to'][target]:
                target = sorted(r['to'].items(), key=lambda kv: (-kv[1], rank.get(kv[0], len(rank)), kv[0]))[0][0]
            akas.setdefault(target, []).append(raw)
        for gk, names_ in akas.items():
            topics[gk]['aka'] = sorted(names_)

        # Listed topics keep the textbook order from trainer_topics.json; the rest go after, biggest first.
        ordered = sorted(topics.items(), key=lambda kv: (
            rank.get(kv[0], len(rank)), -kv[1]['n'] if kv[0] not in rank else 0, kv[1]['name'].lower()))
        subjects.append({'code': code, 'name': names.get(code, code), 'count': count,
                         'topics': [t for _, t in ordered]})

    out = {
        'generated': datetime.date.today().isoformat(),
        'variants': [n for n, _ in variants],
        'subjects': subjects,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    warnings = []
    out = build(warnings)
    print('Wrote %s: %d variants' % (OUT.relative_to(ROOT), len(out['variants'])))
    for s in out['subjects']:
        sizes = [t['n'] for t in s['topics']]
        print('  %-12s %4d questions, %3d topics (%d-%d questions per topic)' % (
            s['code'], s['count'], len(sizes), min(sizes), max(sizes)))
    if warnings:
        print('\nWARNINGS (%d):' % len(warnings))
        for w in warnings:
            print('  - ' + w)
    else:
        print('No warnings: every raw topic name is mapped.')


if __name__ == '__main__':
    main()
