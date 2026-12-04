"""Build public/zadacha-dnya/index.html: a daily ENT task plus the archive with solutions.

The tasks are the December channel posts (answers checked in kanal/dekabr/check.py).
The page is static HTML so search engines see every task; JS only adds the answer check
and picks "today's" task. Run: .venv\\Scripts\\python.exe scripts\\build_zadacha.py
"""
import re
from html import escape as _escape
from pathlib import Path

UNIT = re.compile(r'(\d) (?=(?:Н|Ом|кг|с|м/с²|м/с|см|км|₸)(?![А-Яа-яё]))')


def escape(text):
    """HTML-escape and keep numbers with their units on one line."""
    return _escape(UNIT.sub('\\1\u00a0', str(text)))


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public' / 'zadacha-dnya' / 'index.html'
SITE = 'https://mus-kz-public.onrender.com'
CHANNEL = 'https://t.me/+iMzbFj1piQcwMTBi'
WA = '77771102585'

# subject, topic, question, options, correct index, solution lines, trap
TASKS = [
    ('Математика', 'Арифметическая прогрессия', 'Арифметическая прогрессия: a₁ = 3, разность d = 4. Найдите a₁₀.',
     ['36', '43', '39', '40'], 2,
     ['Формула n-го члена: aₙ = a₁ + (n − 1) · d.', 'a₁₀ = 3 + 9 · 4 = 3 + 36 = 39.'],
     'Частая ошибка — умножить d на 10, а не на 9: так получается 43, а это уже a₁₁. 36 — это только 9d, без a₁.'),
    ('Физика', 'Второй закон Ньютона', 'Тело массой 2 кг из состояния покоя за 2 с разогналось до 6 м/с. Найдите равнодействующую силу.',
     ['3 Н', '6 Н', '12 Н', '1,5 Н'], 1,
     ['Ускорение: a = (v − v₀) / t = (6 − 0) / 2 = 3 м/с².', 'Сила: F = m · a = 2 · 3 = 6 Н.'],
     '12 получается, если умножить массу на скорость. Но m · v — это импульс, а не сила.'),
    ('Математика', 'Тригонометрия', 'Чему равен sin 30°?',
     ['√3/2', '1/2', '√2/2', '1'], 1,
     ['sin 30° = 1/2.', 'Лайфхак: синусы 30°, 45°, 60° — это √1/2, √2/2, √3/2. Под корнем просто 1, 2, 3.'],
     '√3/2 — это sin 60°, а √2/2 — sin 45°.'),
    ('Математика', 'Неравенства', 'Решите неравенство x² − 9 < 0.',
     ['(−3; 3)', '(−∞; 3)', '(−∞; −3) ∪ (3; +∞)', '(−9; 9)'], 0,
     ['Раскладываем: (x − 3)(x + 3) < 0. Корни −3 и 3.',
      'Парабола y = x² − 9 смотрит ветвями вверх, значит ниже нуля она только между корнями: −3 < x < 3.'],
     'Запись «x < ±3» не бывает. Для параболы ветвями вверх «< 0» — между корнями, «> 0» — снаружи.'),
    ('Информатика', 'Системы счисления', 'Переведите число 11001₂ в десятичную систему.',
     ['19', '21', '25', '26'], 2,
     ['Над цифрами справа налево подписываем степени двойки: 1, 2, 4, 8, 16.',
      'Складываем те, над которыми стоит единица: 16 + 8 + 1 = 25.'],
     'Не перепутайте направление: степени двойки идут справа налево.'),
    ('История Казахстана', 'Независимый Казахстан', 'В каком году была введена национальная валюта — тенге?',
     ['1991', '1993', '1995', '1997'], 1,
     ['Тенге введён 15 ноября 1993 года.'],
     '1991 — год независимости, 1995 — принята действующая Конституция, 1997 — столицу перенесли в Акмолу. Учите даты парами «событие — год».'),
    ('География', 'Масштаб', 'Масштаб карты 1 : 200 000, расстояние между городами на карте — 4,5 см. Сколько это на местности?',
     ['9 км', '0,9 км', '90 км', '4,5 км'], 0,
     ['Зачеркните в масштабе пять нулей — получите, сколько километров в 1 см: 1 см = 2 км.', '4,5 · 2 = 9 км.'],
     'Пять нулей, потому что 1 км = 100 000 см.'),
    ('Математика', 'Логарифмы', 'Найдите log₅125.',
     ['5', '25', '3', '1/3'], 2,
     ['Логарифм — это показатель степени: 5³ = 125, значит log₅125 = 3.'],
     '25 — это 125 : 5. 1/3 получается, если перепутать основание и число.'),
    ('Математика', 'Площадь треугольника', 'Две стороны треугольника 6 и 8, угол между ними 30°. Найдите площадь треугольника.',
     ['24', '12√3', '12', '48'], 2,
     ['S = ½ · a · b · sin C = ½ · 6 · 8 · sin 30° = ½ · 6 · 8 · ½ = 12.'],
     'Без ½ получается 24, с sin 60° вместо sin 30° — 12√3. Формула работает только для угла между сторонами a и b.'),
    ('Математика', 'Производная', 'Дана функция f(x) = x³ − 4x. Найдите f′(2).',
     ['12', '8', '4', '0'], 1,
     ['f′(x) = 3x² − 4.', 'f′(2) = 3 · 2² − 4 = 12 − 4 = 8.'],
     '0 — это f(2) = 8 − 8, а не производная. 12 — забыли вычесть 4.'),
    ('Физика', 'Соединение проводников', 'Два резистора, 6 Ом и 3 Ом, соединены параллельно. Найдите общее сопротивление участка.',
     ['9 Ом', '2 Ом', '18 Ом', '4,5 Ом'], 1,
     ['Для двух резисторов: R = R₁ · R₂ / (R₁ + R₂) = 6 · 3 / (6 + 3) = 18 / 9 = 2 Ом.'],
     'При параллельном соединении общее сопротивление меньше самого маленького. 9 Ом — это последовательное соединение.'),
    ('Мат. грамотность', 'Проценты', 'Товар стоил 8 000 ₸ и подорожал на 25%. Какая теперь цена?',
     ['9 600 ₸', '10 500 ₸', '8 250 ₸', '10 000 ₸'], 3,
     ['25% — это четверть: 8 000 : 4 = 2 000 ₸.', '8 000 + 2 000 = 10 000 ₸. Или сразу: 8 000 · 1,25 = 10 000.'],
     '8 250 получается, если прибавить 250 вместо 25%.'),
    ('Математика', 'Показательные уравнения', 'Решите уравнение 2ˣ⁺¹ = 16.',
     ['4', '7', '2', '3'], 3,
     ['Приводим к одному основанию: 16 = 2⁴.', 'Показатели равны: x + 1 = 4, откуда x = 3.'],
     'Частая ошибка — разделить 16 на 2 и написать x + 1 = 8. Но 2ˣ⁺¹ — это степень, а не произведение.'),
    ('Английский язык', 'Second Conditional', 'Fill the gap: If I ___ more free time, I would learn Spanish.',
     ['will have', 'would have', 'had', 'have'], 2,
     ['Second Conditional — «если бы» о нереальном в настоящем: If + Past Simple, … would + глагол.', 'Past Simple от have — had.'],
     'В части с if would не ставим: «If I would have…» — ошибка.'),
    ('Математика', 'Вероятность', 'В коробке 3 красных и 5 синих шаров. Наугад достают один шар. Какова вероятность, что он красный?',
     ['3/5', '5/8', '1/3', '3/8'], 3,
     ['Всего исходов 3 + 5 = 8, благоприятных (красных) — 3.', 'P = 3/8.'],
     '3/5 — отношение красных к синим, а не ко всем шарам. 5/8 — вероятность достать синий.'),
]

LOGO = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" rx="24" fill="#173e79"/>'
        '<path d="M64 24H36v7l13 19-13 19v7h28v-9H48l12-17-12-17h16z" fill="#ffb66d"/><path d="M30 25c-9-7-10 5-10 13v27c0 10-2 16-9 10M74 25c9 0 7 8 7 15 0 6 3 10 8 10-5 0-8 4-8 10 0 7 2 15-7 15" fill="none" stroke="#fff8ed" stroke-width="5" stroke-linecap="round"/></svg>')

CSS = """
:root{--bg:#f5f7fb;--paper:#fff;--ink:#14233b;--muted:#56667e;--navy:#173e79;--navy-deep:#0f2c59;--pen:#2b55c7;--pen-soft:#e6edfb;--apricot:#ffb66d;--red:#d33f36;--red-soft:#fbe8e6;--green:#1f7a4d;--green-soft:#e3f3ea;--grid:#dfe8f5;--rule:#dde5f0;--title:#173e79;
--sans:"Golos Text","Segoe UI",Roboto,Arial,sans-serif;--hand:"Caveat","Segoe Print","Comic Sans MS",cursive}
@media (prefers-color-scheme:dark){:root{--bg:#0c1424;--paper:#131f35;--ink:#e5ecf7;--muted:#9aabc4;--navy:#1b3a6e;--navy-deep:#0a1830;--pen:#8fb0ff;--pen-soft:#1c2d50;--red:#ff8076;--red-soft:#3a1c22;--green:#5fd39a;--green-soft:#133126;--grid:#1a2843;--rule:#26354f;--title:#e5ecf7;color-scheme:dark}}
*{box-sizing:border-box}html,body{margin:0}body{background:var(--bg);color:var(--ink);font:400 17px/1.6 var(--sans)}
h1,h2,h3,p{margin:0}h1,h2,h3{font-weight:700;letter-spacing:-.02em;text-wrap:balance}a{color:inherit}
.wrap{width:100%;max-width:960px;margin:0 auto;padding:0 16px}
.site-head{background:var(--navy-deep);color:#fff}.site-head .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px;padding-block:10px}
.brand{display:inline-flex;align-items:center;gap:10px;font-weight:800;font-size:19px;text-decoration:none;color:#fff}.brand svg{width:36px;height:36px;border-radius:9px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:11px 20px;border-radius:12px;border:1.5px solid transparent;font:600 16px/1.2 var(--sans);text-decoration:none;cursor:pointer;background:var(--navy);color:#fff}
.btn-apricot{background:var(--apricot);color:#0f2c59}.btn-ghost{background:var(--paper);color:var(--pen);border-color:var(--rule)}
.btn-line{background:transparent;color:#fff;border-color:rgba(255,255,255,.45)}.btn-sm{min-height:38px;padding:7px 14px;font-size:14px;border-radius:10px}
.hero{padding:36px 0 8px}.eyebrow{font:700 13px/1 var(--sans);letter-spacing:.08em;color:var(--muted);text-transform:uppercase}
.hero h1{margin-top:10px;font-size:clamp(34px,5vw,52px);line-height:1.05;letter-spacing:-.035em;color:var(--title)}
.hero .lead{margin-top:12px;color:var(--muted);max-width:60ch}
.task{background:var(--paper);border:1.5px solid var(--rule);border-radius:20px;padding:24px;display:grid;gap:14px;box-shadow:0 18px 40px -28px rgba(23,62,121,.35)}
.task.today{border-color:var(--navy);box-shadow:10px 10px 0 var(--apricot)}@media(max-width:560px){.task.today{box-shadow:6px 6px 0 var(--apricot)}.wrap{padding:0 18px}}
.meta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px;color:var(--muted)}
.tag{display:inline-block;padding:2px 10px;border-radius:999px;background:var(--pen-soft);color:var(--pen);font-weight:600;font-size:13px}
.q{font-size:20px;font-weight:500}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:8px}@media(max-width:560px){.opts{grid-template-columns:1fr}}
.opt{display:flex;gap:12px;align-items:center;padding:12px 14px;border-radius:12px;border:1.5px solid var(--rule);background:var(--paper);color:var(--ink);font:500 17px/1.3 var(--sans);text-align:left;cursor:pointer}
.opt b{flex:none;display:grid;place-items:center;width:30px;height:30px;border-radius:50%;border:2px solid var(--pen);color:var(--pen);font-size:14px}
.opt:hover{border-color:var(--pen)}.opt[disabled]{cursor:default}
.opt.right{border-color:var(--green);background:var(--green-soft)}.opt.right b{background:var(--green);border-color:var(--green);color:#fff}
.opt.wrong{border-color:var(--red);background:var(--red-soft)}.opt.wrong b{background:var(--red);border-color:var(--red);color:#fff}
.verdict{font-weight:700}.verdict.ok{color:var(--green)}.verdict.bad{color:var(--red)}
details{border-top:1px dashed var(--rule);padding-top:10px}summary{cursor:pointer;font-weight:600;color:var(--pen)}
.sol{margin-top:8px;display:grid;gap:6px}.sol .trap{color:var(--muted);font-size:15px}
.mark{font-family:var(--hand);font-size:30px;color:var(--red);line-height:1}
.cta{margin:28px 0;padding:24px;border-radius:20px;background:var(--navy-deep);color:#fff;display:grid;gap:12px}
.cta p{color:#dfe8f7}.cta .row{display:flex;flex-wrap:wrap;gap:10px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:28px 0 14px}
.chip{padding:7px 14px;border-radius:999px;border:1.5px solid var(--rule);background:var(--paper);color:var(--ink);font:600 14px/1.2 var(--sans);cursor:pointer}
.chip[aria-pressed="true"]{background:var(--navy);border-color:var(--navy);color:#fff}
.list{display:grid;gap:16px;margin-bottom:40px}
.foot{padding:24px 0 48px;color:var(--muted);font-size:14px}
:focus-visible{outline:3px solid var(--pen);outline-offset:2px}
"""


def task_html(i, t, today=False):
    subj, topic, q, opts, ans, sol, trap = t
    letters = 'ABCD'
    opt_html = ''.join(
        f'<button type="button" class="opt" data-i="{k}"><b>{letters[k]}</b><span>{escape(o)}</span></button>'
        for k, o in enumerate(opts))
    lang = ' lang="en"' if subj == 'Английский язык' else ''
    sol_html = ''.join(f'<p>{escape(s)}</p>' for s in sol)
    return (f'<article class="task" data-n="{i}" data-subj="{escape(subj)}" data-ans="{ans}">'
            f'<div class="meta"><span class="tag">{escape(subj)}</span><span>{escape(topic)}</span></div>'
            f'<p class="q"{lang}>{escape(q)}</p>'
            f'<div class="opts" role="group" aria-label="Варианты ответа"{lang}>{opt_html}</div>'
            f'<p class="verdict" aria-live="polite"></p>'
            f'<details><summary>Ответ и решение</summary><div class="sol">'
            f'<p><strong>Ответ: {letters[ans]}) {escape(opts[ans])}</strong></p>{sol_html}'
            f'<p class="trap">{escape(trap)}</p></div></details></article>')


def build():
    subjects = []
    for t in TASKS:
        if t[0] not in subjects:
            subjects.append(t[0])
    chips = '<button type="button" class="chip" aria-pressed="true" data-s="">Все</button>' + ''.join(
        f'<button type="button" class="chip" aria-pressed="false" data-s="{escape(s)}">{escape(s)}</button>' for s in subjects)
    archive = ''.join(task_html(i, t) for i, t in enumerate(TASKS))
    title = 'Задача дня ЕНТ с решением — бесплатно | MUS.KZ'
    desc = ('Каждый день новая задача ЕНТ: математика, физика, информатика, история Казахстана, география, английский. '
            'Ответ, решение и типичные ошибки. Бесплатно от онлайн-школы MUS.KZ.')
    html = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/zadacha-dnya/"><link rel="icon" type="image/svg+xml" href="/static/favicon.svg?v=2">
<meta property="og:type" content="website"><meta property="og:site_name" content="MUS.KZ"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{SITE}/zadacha-dnya/"><meta property="og:image" content="{SITE}/static/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;500;600;700;800&family=Caveat:wght@600;700&display=swap">
<style>{CSS}</style><script src="/static/metrika.js" defer></script></head>
<body>
<header class="site-head"><div class="wrap"><a class="brand" href="/" aria-label="MUS.KZ — на главную">{LOGO}MUS.KZ</a>
<a class="btn btn-line btn-sm" href="{CHANNEL}" target="_blank" rel="noopener">Telegram-канал</a></div></header>
<main class="wrap">
<section class="hero"><p class="eyebrow">Бесплатно каждый день</p><h1>Задача дня ЕНТ</h1>
<p class="lead">Одна задача в день из разных предметов ЕНТ. Выберите ответ — сразу увидите, верно ли, а под кнопкой «Ответ и решение» — разбор и типичные ошибки.</p></section>
<section aria-labelledby="today-h" style="margin-top:22px;display:grid;gap:12px">
<h2 id="today-h" style="font-size:22px">Сегодня, <span id="today-date"></span></h2>
<div id="today">{task_html(0, TASKS[0], True)}</div></section>
<section class="cta"><h2>Хотите больше таких задач?</h2>
<p>Проверьте себя на полном пробнике ЕНТ: 5 предметов, 140 баллов, результат и слабые темы сразу после теста. Или потренируйте одну тему в тренажёре.</p>
<div class="row"><a class="btn btn-apricot" href="/probnik/">Пройти бесплатный пробник</a><a class="btn btn-line" href="/trenazher/">Тренажёр по темам</a>
<a class="btn btn-line" href="{CHANNEL}" target="_blank" rel="noopener">Задачи каждый день в Telegram</a></div></section>
<h2 style="font-size:28px;margin-top:36px">Все задачи с решениями</h2>
<div class="filters" role="group" aria-label="Фильтр по предметам">{chips}</div>
<div class="list" id="list">{archive}</div>
<section class="cta"><h2>Разберём ваши ошибки на бесплатном уроке</h2>
<p>Живые онлайн-уроки в небольших группах, пробник каждую неделю и разбор каждой ошибки. Первый урок бесплатно.</p>
<div class="row"><a class="btn btn-apricot" href="https://wa.me/{WA}?text=%D0%97%D0%B4%D1%80%D0%B0%D0%B2%D1%81%D1%82%D0%B2%D1%83%D0%B9%D1%82%D0%B5!%20%D0%A5%D0%BE%D1%87%D1%83%20%D0%BD%D0%B0%20%D0%B1%D0%B5%D1%81%D0%BF%D0%BB%D0%B0%D1%82%D0%BD%D1%8B%D0%B9%20%D1%83%D1%80%D0%BE%D0%BA%20MUS.KZ" target="_blank" rel="noopener">Записаться в WhatsApp</a>
<a class="btn btn-line" href="/">О школе MUS.KZ</a></div></section>
</main>
<footer class="wrap foot"><p>MUS.KZ — онлайн-школа подготовки к ЕНТ. <a href="/">Главная</a> · <a href="/probnik/">Пробник ЕНТ</a> · <a href="/trenazher/">Тренажёр</a> · <a href="/kalkulyator/">Калькулятор баллов</a></p></footer>
<script>
(function () {{
  var MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
  var list = document.getElementById('list'), tasks = list.querySelectorAll('.task');
  // Today's task: the same for everyone on a given day (Almaty time), cycling through the archive.
  var now = new Date(Date.now() + (5 * 60 + new Date().getTimezoneOffset()) * 60000);
  var day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5);
  var n = ((day % tasks.length) + tasks.length) % tasks.length;
  document.getElementById('today-date').textContent = now.getDate() + ' ' + MONTHS[now.getMonth()];
  var today = document.getElementById('today');
  today.innerHTML = ''; var copy = tasks[n].cloneNode(true); copy.classList.add('today'); today.appendChild(copy);
  function wire(task) {{
    var ans = +task.getAttribute('data-ans'), opts = task.querySelectorAll('.opt'), v = task.querySelector('.verdict');
    for (var i = 0; i < opts.length; i++) opts[i].addEventListener('click', function () {{
      var k = +this.getAttribute('data-i');
      if (window.musGoal) musGoal('zadacha_answer');
      for (var j = 0; j < opts.length; j++) {{ opts[j].disabled = true; if (j === ans) opts[j].classList.add('right'); }}
      if (k !== ans) this.classList.add('wrong');
      v.className = 'verdict ' + (k === ans ? 'ok' : 'bad');
      v.textContent = k === ans ? 'Верно! Посмотрите разбор, чтобы закрепить.' : 'Не совсем. Откройте решение ниже — там разобрана эта ошибка.';
      task.querySelector('details').open = true;
    }});
  }}
  wire(copy); for (var i = 0; i < tasks.length; i++) wire(tasks[i]);
  var chips = document.querySelectorAll('.chip');
  for (var c = 0; c < chips.length; c++) chips[c].addEventListener('click', function () {{
    var s = this.getAttribute('data-s');
    for (var d = 0; d < chips.length; d++) chips[d].setAttribute('aria-pressed', String(chips[d] === this));
    for (var t = 0; t < tasks.length; t++) tasks[t].hidden = !!s && tasks[t].getAttribute('data-subj') !== s;
  }});
}})();
</script>
</body></html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding='utf-8')
    return OUT


if __name__ == '__main__':
    print(build())
