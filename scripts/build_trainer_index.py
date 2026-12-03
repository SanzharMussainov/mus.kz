"""Build the topic index for the ENT trainer page (/trenazher/).

Reads every public/probnik/data/vNN/<subject>.json and writes
public/trenazher/topics.json:

{
  "generated": "2026-12-04",
  "variants": [1, 2, ...],
  "subjects": [
    {"code": "math", "name": "Математика", "count": 400,
     "topics": [{"name": "Проценты", "n": 28, "q": [[1, 4], [3, 17], ...]}, ...]},
    ...
  ]
}

"q" holds question refs [variant, questionIndex] (index is 0-based inside the
variant file). Topics are sorted by number of questions, most first. Topic names
are normalised only trivially: whitespace is collapsed and the case of the
first letter is ignored when grouping.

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

# Spellings of the same topic across variants: alias -> name shown in the trainer.
# The aliases are kept in "aka" so links with the raw question topic still open the topic.
MERGE = {
    'english': {'Synonyms': 'Синонимы', 'Antonyms': 'Антонимы', 'Too / enough': 'Enough / too'},
    'informatics': {'Кодирование изображения': 'Кодирование изображений', 'Основы HTML': 'HTML',
                    'Веб-проектирование: HTML': 'HTML'},
    'physics': {'Единицы физических величин': 'Единицы измерения'},
    'mathlit': {'Время и скорость': 'Скорость и время'},
}


def clean(name):
    return ' '.join(str(name or '').split()) or NO_TOPIC


def group_key(name):
    return name[:1].lower() + name[1:]


def variant_dirs():
    found = []
    for d in DATA.iterdir() if DATA.is_dir() else []:
        m = re.fullmatch(r'v(\d+)', d.name)
        if d.is_dir() and m:
            found.append((int(m.group(1)), d))
    return sorted(found)


def build():
    variants = variant_dirs()
    if not variants:
        raise SystemExit('No variant folders found in %s' % DATA)
    codes = [c for c, _ in SUBJECTS]
    names = dict(SUBJECTS)
    # Pick up subjects added later without touching this script.
    extra = sorted({p.stem for _, d in variants for p in d.glob('*.json')} - set(codes))
    codes += extra

    subjects = []
    for code in codes:
        groups = {}  # key -> {"spell": Counter, "q": [...]}
        count = 0
        for num, d in variants:
            path = d / (code + '.json')
            if not path.exists():
                continue
            doc = json.loads(path.read_text(encoding='utf-8'))
            for i, q in enumerate(doc.get('questions', [])):
                raw = clean(q.get('topic'))
                name = MERGE.get(code, {}).get(raw, raw)
                g = groups.setdefault(group_key(name), {'spell': Counter(), 'q': [], 'aka': set()})
                g['spell'][name] += 1
                if raw != name:
                    g['aka'].add(raw)
                g['q'].append([num, i])
                count += 1
        if not count:
            continue
        topics = []
        for g in groups.values():
            # Most frequent spelling wins; prefer a capitalised first letter on ties.
            spell = sorted(g['spell'].items(), key=lambda kv: (-kv[1], not kv[0][:1].isupper(), kv[0]))[0][0]
            spell = spell[:1].upper() + spell[1:]
            t = {'name': spell, 'n': len(g['q']), 'q': g['q']}
            if g['aka']:
                t['aka'] = sorted(g['aka'])
            topics.append(t)
        topics.sort(key=lambda t: (-t['n'], t['name'].lower()))
        subjects.append({'code': code, 'name': names.get(code, code), 'count': count, 'topics': topics})

    out = {
        'generated': datetime.date.today().isoformat(),
        'variants': [n for n, _ in variants],
        'subjects': subjects,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return out


def main():
    out = build()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print('Wrote %s: %d variants' % (OUT.relative_to(ROOT), len(out['variants'])))
    for s in out['subjects']:
        print('  %-12s %4d questions, %3d topics' % (s['code'], s['count'], len(s['topics'])))


if __name__ == '__main__':
    main()
