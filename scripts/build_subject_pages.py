"""Build the search landing pages per ENT subject: public/predmety/ and public/predmety/<slug>/.

Every page is static HTML, so search engines see the format, the topic list and the sample
tasks with solutions without running JS (JS only renders the LaTeX with MathJax).

What is read at build time:
  public/trenazher/topics.json        topics per subject and the questions of each topic
  public/probnik/data/vNN/<code>.json the practice-test questions (samples and task layout)
  public/kalkulyator/index.html       the pairs of profile subjects (same list as the calculator)

The official numbers (tasks, maximum and minimum score per subject, scoring of the 2-point
tasks) are the ones verified on /kalkulyator/ with links to the sources. They are checked
against the practice-test data here, and the build stops if they disagree. Do not add other
"official" facts to these pages.

Run: .venv\\Scripts\\python.exe scripts\\build_subject_pages.py
"""
import json
import re
import sys
import zlib
from html import escape
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
DATA = PUBLIC / 'probnik' / 'data'
TOPICS = PUBLIC / 'trenazher' / 'topics.json'
CALC = PUBLIC / 'kalkulyator' / 'index.html'
OUT = PUBLIC / 'predmety'
SITE = 'https://mus-kz-public.onrender.com'
CHANNEL = 'https://t.me/+iMzbFj1piQcwMTBi'
WA = '77771102585'
YEAR = 2026

# Facts from /kalkulyator/ (table "Как считаются баллы ЕНТ"): tasks, maximum, minimum.
PROFILE = dict(tasks=40, max=50, min=5)
REQUIRED = {'history': dict(tasks=20, max=20, min=5), 'mathlit': dict(tasks=10, max=10, min=3),
            'reading': dict(tasks=10, max=10, min=3)}
TOTAL = dict(subjects=5, tasks=120, max=140, minutes=240)

# code = file name in the question data, slug = page address, po = "ЕНТ по …" (dative case),
# official = name in the ENT rules when it differs, shared = what the tasks with a shared text refer to.
SUBJECTS = [
    dict(code='history', slug='istoriya-kazakhstana', name='История Казахстана', po='по истории Казахстана',
         shared='к историческому источнику'),
    dict(code='mathlit', slug='matematicheskaya-gramotnost', name='Математическая грамотность',
         po='по математической грамотности', on_ent=True),
    dict(code='reading', slug='gramotnost-chteniya', name='Грамотность чтения', po='по грамотности чтения',
         on_ent=True, shared='к текстам'),
    dict(code='math', slug='matematika', name='Математика', po='по математике'),
    dict(code='physics', slug='fizika', name='Физика', po='по физике'),
    dict(code='informatics', slug='informatika', name='Информатика', po='по информатике'),
    dict(code='geography', slug='geografiya', name='География', po='по географии'),
    dict(code='english', slug='angliyskiy', name='Английский язык', po='по английскому языку',
         official='Иностранный язык', lang='en', shared='к тексту для чтения'),
]
for _s in SUBJECTS:
    _s['profile'] = _s['code'] not in REQUIRED
    _s['facts'] = PROFILE if _s['profile'] else REQUIRED[_s['code']]
    _s.setdefault('shared', 'к общему тексту или условию')

LETTERS = 'ABCDEFGH'
NUM_GEN = {2: 'двух', 3: 'трёх', 4: 'четырёх', 5: 'пяти', 6: 'шести', 7: 'семи', 8: 'восьми'}
VISIBLE_TOPICS = 30   # the rest of the topic list is folded into <details>, still in the HTML
FIGURES = 2           # sample tasks with a drawing, when the subject has them
MONEY = re.compile(r'₸|тенге|\bтг\b|\bkzt\b|\btenge\b', re.I)   # the site shows no prices and no ₸ sign
NEEDS_FIGURE = re.compile(r'рисун|на график|на схем|на диаграмм|на карт|в таблиц|picture|the table|the chart|diagram', re.I)

LOGO = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" rx="24" fill="#173e79"/>'
        '<path d="M64 24H36v7l13 19-13 19v7h28v-9H48l12-17-12-17h16z" fill="#ffb66d"/><path d="M30 25c-9-7-10 5-10 13v27c0 10-2 16-9 10M74 25c9 0 7 8 7 15 0 6 3 10 8 10-5 0-8 4-8 10 0 7 2 15-7 15" fill="none" stroke="#fff8ed" stroke-width="5" stroke-linecap="round"/></svg>')
OVAL = ('<svg viewBox="0 0 210 170" preserveAspectRatio="none" aria-hidden="true"><path d="M30 92 C 22 40, 120 8, 176 40 C 214 64, 196 134, 120 150 C 60 162, 18 132, 34 84" '
        'fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')

# Same design system as /kalkulyator/ and /probnik/: navy bar, school graph paper, hand-written marks.
CSS = """
:root{--bg:#f5f7fb;--paper:#fff;--ink:#14233b;--muted:#56667e;--navy:#173e79;--navy-deep:#0f2c59;--on-navy:#fff;--pen:#2b55c7;--pen-soft:#e6edfb;--apricot:#ffb66d;--apricot-ink:#0f2c59;--title:#173e79;--red:#d33f36;--red-soft:#fbe8e6;--green:#1f7a4d;--green-soft:#e3f3ea;--grid:#dfe8f5;--rule:#dde5f0;
--sans:"Golos Text","Segoe UI",Roboto,Arial,sans-serif;--hand:"Caveat","Segoe Print","Comic Sans MS",cursive;--mono:"JetBrains Mono",ui-monospace,Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--title:#e5ecf7;--bg:#0c1424;--paper:#131f35;--ink:#e5ecf7;--muted:#9aabc4;--navy:#1b3a6e;--navy-deep:#0a1830;--pen:#8fb0ff;--pen-soft:#1c2d50;--red:#ff8076;--red-soft:#3a1c22;--green:#5fd39a;--green-soft:#133126;--grid:#1a2843;--rule:#26354f;color-scheme:dark}}
:root[data-theme="dark"]{--title:#e5ecf7;--bg:#0c1424;--paper:#131f35;--ink:#e5ecf7;--muted:#9aabc4;--navy:#1b3a6e;--navy-deep:#0a1830;--pen:#8fb0ff;--pen-soft:#1c2d50;--red:#ff8076;--red-soft:#3a1c22;--green:#5fd39a;--green-soft:#133126;--grid:#1a2843;--rule:#26354f;color-scheme:dark}
*{box-sizing:border-box}[hidden]{display:none!important}
html,body{margin:0}img{max-width:100%}:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
body{background:var(--bg);color:var(--ink);font:400 17px/1.6 var(--sans);-webkit-text-size-adjust:100%}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:30;background:var(--navy-deep)}
h1,h2,h3,p,ul,ol{margin:0}h1,h2,h3{font-weight:700;letter-spacing:-.02em;text-wrap:balance;overflow-wrap:break-word}a{color:inherit}
.wrap{width:100%;max-width:1120px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.muted{color:var(--muted)}.small{font-size:14px}
:focus-visible{outline:3px solid var(--pen);outline-offset:2px;border-radius:6px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:11px 20px;border-radius:12px;border:1.5px solid transparent;font:600 16px/1.2 var(--sans);text-decoration:none;text-align:center;cursor:pointer;background:var(--navy);color:var(--on-navy)}
.btn:hover{background:var(--navy-deep)}
.btn-ghost{background:var(--paper);color:var(--pen);border-color:var(--rule)}.btn-ghost:hover{background:var(--paper);border-color:var(--pen)}
.btn-apricot{background:var(--apricot);color:var(--apricot-ink)}.btn-apricot:hover{background:#ffc68a}
.btn-line{background:transparent;color:var(--on-navy);border-color:rgba(255,255,255,.45)}.btn-line:hover{background:transparent;border-color:#fff}
.btn-sm{min-height:38px;padding:7px 14px;font-size:14px;border-radius:10px}
.site-head{background:var(--navy-deep);color:var(--on-navy)}
.site-head .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px;padding-block:10px}
.brand{display:inline-flex;align-items:center;gap:10px;font-weight:800;font-size:19px;letter-spacing:-.01em;text-decoration:none;color:var(--on-navy)}
.brand svg{width:36px;height:36px;border-radius:9px;flex:none}
.grid-paper{background-color:var(--paper);background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:24px 24px;background-position:-1px -1px}
.crumbs{display:flex;flex-wrap:wrap;gap:4px 8px;list-style:none;padding:0;font-size:14px;color:var(--muted)}
.crumbs li+li::before{content:"›";margin-right:8px}
.crumbs a{color:var(--pen);text-decoration:none}.crumbs a:hover{text-decoration:underline}
.hero{display:grid;gap:22px;padding-block:20px 26px;align-items:center}
.hero-text{display:grid;gap:14px;min-width:0}
.hero h1{font-size:clamp(29px,4.4vw,48px);line-height:1.08;letter-spacing:-.03em;color:var(--title)}
.hero .lead{font-size:18px;color:var(--muted);max-width:62ch}
.actions{display:flex;flex-wrap:wrap;gap:10px}
@media (max-width:520px){.actions .btn{width:100%}.hero .lead{font-size:17px}}
@media (min-width:900px){.hero{grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:44px;padding-block:34px 38px}}
.facts{border:1.5px solid var(--rule);border-radius:20px;padding:20px 10px 18px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;text-align:center;box-shadow:0 18px 40px -24px rgba(23,62,121,.35)}
.fact{display:grid;justify-items:center;align-content:start;gap:4px;min-width:0}
.fact b{position:relative;display:grid;place-items:center;min-width:86px;height:74px;font:700 60px/1 var(--hand);color:var(--pen);font-variant-numeric:tabular-nums}
.fact span{font-size:14px;line-height:1.25;color:var(--muted)}
.fact.top b{color:var(--red);transform:rotate(-5deg)}
.fact.top svg{position:absolute;left:-10px;top:-6px;width:calc(100% + 20px);height:calc(100% + 12px)}
.facts.big .fact b{font-size:50px;padding:0 6px}
.layout{display:grid;grid-template-columns:minmax(0,1fr);gap:26px;padding-bottom:56px}
.content{display:grid;gap:44px;min-width:0}
.side{display:grid;gap:14px;min-width:0}
.toc{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.toc b{display:none}
.toc a{padding:7px 14px;border-radius:999px;border:1.5px solid var(--rule);background:var(--paper);font:600 14px/1.2 var(--sans);text-decoration:none;color:var(--ink)}
.toc a:hover{border-color:var(--pen);color:var(--pen)}
.side-cta{display:none}
@media (min-width:1040px){
.layout{grid-template-columns:minmax(0,1fr) 264px;gap:48px;align-items:start}
.content{grid-column:1;grid-row:1}
.side{grid-column:2;grid-row:1;position:sticky;top:calc(env(safe-area-inset-top,0px) + 16px)}
.toc{flex-direction:column;align-items:stretch;gap:2px;background:var(--paper);border:1.5px solid var(--rule);border-radius:16px;padding:14px 10px}
.toc b{display:block;padding:0 10px 6px;font-size:13px;font-weight:600;color:var(--muted)}
.toc a{border:0;border-radius:10px;padding:8px 10px;font-weight:500;font-size:15px;background:transparent}
.toc a:hover{background:var(--pen-soft)}
.side-cta{display:grid;gap:10px;background:var(--navy-deep);color:var(--on-navy);border-radius:16px;padding:18px}
.side-cta strong{font-size:18px;line-height:1.25}.side-cta p{font-size:14px;line-height:1.45;color:rgba(255,255,255,.8)}
}
.block{display:grid;gap:14px;min-width:0;scroll-margin-top:16px}
.block>*{min-width:0}
.block>h2{font-size:clamp(24px,3vw,32px);color:var(--title);line-height:1.15}
.block h3{font-size:19px;color:var(--title);margin-top:6px}
.block>p{max-width:72ch}
.block a:not(.btn):not(.topic):not(.subj-card){color:var(--pen)}
.table-wrap{overflow-x:auto;background:var(--paper);border:1.5px solid var(--rule);border-radius:18px;padding:6px 12px}
.tbl{width:100%;border-collapse:collapse;font-size:16px}
.tbl th,.tbl td{padding:10px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
.tbl th{font-size:13px;color:var(--muted);font-weight:600}
.tbl td.n,.tbl th.n{text-align:right;font-variant-numeric:tabular-nums}
.tbl td.n{white-space:nowrap}
.tbl td.k{white-space:nowrap;font-weight:600;font-variant-numeric:tabular-nums}
.tbl tr:last-child td{border-bottom:0}
@media (max-width:520px){.table-wrap{padding:4px 6px}.tbl{font-size:15px}.tbl th,.tbl td{padding:9px 6px}.tbl th{font-size:12px}}
.topics{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}
.topics li{max-width:100%}
.topic{display:inline-flex;align-items:baseline;gap:8px;max-width:100%;padding:7px 13px;border-radius:14px;border:1.5px solid var(--rule);background:var(--paper);text-decoration:none;font-size:15px;line-height:1.3;color:var(--ink);overflow-wrap:anywhere}
.topic:hover{border-color:var(--pen);color:var(--pen)}
.topic i{font-style:normal;font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums;flex:none}
.fold>summary{cursor:pointer;font-weight:600;color:var(--pen);width:fit-content;padding:4px 0}
.fold[open]>summary{margin-bottom:12px}
.tasks{display:grid;gap:16px}
.task{background:var(--paper);border:1.5px solid var(--rule);border-radius:18px;padding:20px 22px;display:grid;gap:14px;min-width:0}
.task>*{min-width:0}
@media (max-width:520px){.task{padding:16px 14px;border-radius:16px}}
.meta{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3px 12px;align-items:center;font-size:14px;line-height:1.35;color:var(--muted)}
.no{grid-row:1 / span 2;display:grid;place-items:center;width:38px;height:38px;border-radius:50%;border:2px solid var(--pen);color:var(--pen);font:700 24px/1 var(--hand);background:var(--paper)}
.tag{justify-self:start;padding:3px 10px;border-radius:10px;background:var(--pen-soft);color:var(--pen);font-weight:600;font-size:13px}
.pre{white-space:pre-wrap;overflow-wrap:anywhere}
.tex{overflow-x:auto;overflow-y:hidden}
.qtext{font-size:18px;font-weight:500;line-height:1.5}
.context{border-left:3px solid var(--pen);background:var(--pen-soft);border-radius:0 14px 14px 0;padding:16px 18px;display:grid;gap:8px;min-width:0}
.context>*{min-width:0}
.context .ctitle{font-weight:700;font-size:18px}
.figure{display:flex;justify-content:center;padding:4px 0;color:var(--ink);overflow-x:auto}
.figure svg{max-width:100%;height:auto}
pre.code{margin:0;font-family:var(--mono);font-size:14px;line-height:1.55;background:var(--bg);border:1px solid var(--rule);border-radius:10px;padding:12px 14px;overflow-x:auto;white-space:pre}
.opts{list-style:none;padding:0;display:grid;gap:8px}
.opts.two,.opts.short{grid-template-columns:repeat(2,minmax(0,1fr))}
@media (max-width:560px){.opts.two:not(.short){grid-template-columns:minmax(0,1fr)}}
.opts li{display:flex;gap:12px;align-items:center;padding:9px 12px;border-radius:12px;border:1.5px solid var(--rule);min-width:0}
.opts li>b{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;border:2px solid var(--pen);color:var(--pen);font-size:13px;font-weight:700;line-height:1}
.opts li>span{min-width:0;flex:1;line-height:1.4}
.opts.sq li>b,.opts.num li>b{border-radius:8px}
.opts.rows li{background:var(--bg);border-color:transparent}
.task:has(.sol[open]) .opts li.ok{border-color:var(--green);background:var(--green-soft)}
.task:has(.sol[open]) .opts li.ok>b{background:var(--green);border-color:var(--green);color:var(--paper)}
.hint{font-size:14px;color:var(--muted)}
.sol{border-top:1px dashed var(--rule);padding-top:12px}
.sol>summary{cursor:pointer;font-weight:600;color:var(--pen);width:fit-content}
.sol-body{margin-top:12px;display:grid;gap:10px;min-width:0}
.sol-body>*{min-width:0}
.ans{background:var(--green-soft);border-radius:10px;padding:9px 12px;font-weight:600}
.ans b{color:var(--green)}
.more{font-size:15px}
.steps{list-style:none;padding:0;display:grid;gap:12px}
.steps li{display:grid;grid-template-columns:auto minmax(0,1fr);gap:2px 14px;align-items:start;background:var(--paper);border:1.5px solid var(--rule);border-radius:16px;padding:16px 18px}
.steps i{grid-row:1 / span 2;font-style:normal;display:grid;place-items:center;width:38px;height:38px;border-radius:50%;border:2px solid var(--pen);color:var(--pen);font:700 25px/1 var(--hand)}
.steps strong{font-size:18px;line-height:1.3;align-self:center;min-height:38px;display:flex;align-items:center}
.steps p{grid-column:2;color:var(--muted)}
.cta{background:var(--navy-deep);color:var(--on-navy);border-radius:20px;padding:26px;display:grid;gap:12px;scroll-margin-top:16px}
@media (max-width:520px){.cta{padding:20px 16px;border-radius:16px}}
.cta h2{font-size:clamp(22px,2.8vw,28px);line-height:1.15}
.cta p{color:rgba(255,255,255,.82);max-width:64ch}
.try{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;border:1.5px solid var(--rule);border-radius:18px;padding:18px 20px}
.try p{font-weight:600;font-size:18px;line-height:1.3;min-width:0;flex:1 1 240px}
.subjects{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:12px;list-style:none;padding:0}
.subj-card{display:grid;gap:4px;height:100%;padding:16px 18px;border-radius:16px;border:1.5px solid var(--rule);background:var(--paper);text-decoration:none;align-content:start}
.subj-card:hover{border-color:var(--pen)}
.subj-card b{font-size:18px;line-height:1.25;color:var(--title)}
.subj-card span{font-size:14px;line-height:1.4;color:var(--muted)}
.subj-card em{font-style:normal;font-weight:600;font-size:15px;color:var(--pen);margin-top:6px}
.hub .subjects{grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:14px}
.hub .subj-card{padding:20px}.hub .subj-card b{font-size:21px}
.hub-main{display:grid;gap:44px;padding-bottom:56px}
.foot{padding-block:24px 44px;color:var(--muted);font-size:14px;border-top:1px solid var(--rule);display:grid;gap:8px}
.foot a{color:var(--pen)}
mjx-container{font-size:108%!important}mjx-container[display="false"]{margin:0 .08em}
mjx-container.wide{display:block;max-width:100%;overflow-x:auto;overflow-y:hidden;margin:4px 0;padding-bottom:4px}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
"""

# MathJax is loaded exactly as on /probnik/: \\( … \\) only, SVG output, nothing typeset until asked.
MATHJAX = r"""<script>
  // A formula wider than its block is shrunk a little; a much wider one gets its own scrollable line.
  window.__mjFit = function (root) {
    var list = root && root.querySelectorAll ? root.querySelectorAll('mjx-container') : [];
    for (var i = 0; i < list.length; i++) {
      var m = list[i], box = m.closest('.tex');
      if (!box) continue;
      m.classList.remove('wide'); m.style.removeProperty('font-size');
      var cs = getComputedStyle(box), room = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      var w = m.getBoundingClientRect().width;
      if (room <= 0 || w <= room + 0.5) continue;
      var pct = Math.floor(108 * room / w);
      if (pct >= 86) m.style.setProperty('font-size', pct + '%', 'important');
      else m.classList.add('wide');
    }
  };
  window.MathJax = {
    tex: { inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']] },
    svg: { fontCache: 'global' },
    options: { enableMenu: false },
    startup: {
      typeset: false,
      pageReady: function () {
        var q = window.__mjQueue || []; window.__mjQueue = [];
        return MathJax.startup.defaultPageReady().then(function () {
          q.forEach(function (el) { if (el.isConnected) MathJax.typesetPromise([el]).then(function () { window.__mjFit(el); }).catch(function () {}); });
        });
      }
    }
  };
</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.js" async></script>
<script>
(function () {
  function typeset(el) {
    if (!el || !el.isConnected) return;
    if (window.MathJax && MathJax.typesetPromise && MathJax.startup && MathJax.startup.document) {
      MathJax.typesetPromise([el]).then(function () { window.__mjFit(el); }).catch(function () {});
    } else { (window.__mjQueue = window.__mjQueue || []).push(el); }
  }
  // Formulas inside a closed <details> are typeset when it is first opened: MathJax cannot measure hidden text.
  var tex = document.querySelectorAll('.tex');
  for (var i = 0; i < tex.length; i++) {
    var box = tex[i].closest('details');
    if (!box || box.open) typeset(tex[i]);
  }
  var folds = document.querySelectorAll('details');
  for (var j = 0; j < folds.length; j++) folds[j].addEventListener('toggle', function () {
    if (!this.open || this.getAttribute('data-tex')) return;
    this.setAttribute('data-tex', '1');
    var inner = this.querySelectorAll('.tex');
    for (var k = 0; k < inner.length; k++) typeset(inner[k]);
  });
  var timer = 0;
  window.addEventListener('resize', function () { clearTimeout(timer); timer = setTimeout(function () { window.__mjFit(document); }, 200); });
})();
</script>"""


# ---------- helpers ----------
def t(text):
    """Text from the data files goes into the page only through this escape."""
    return escape(str(text), quote=True)


def plural(n, one, few, many):
    m, mm = n % 10, n % 100
    if m == 1 and mm != 11:
        return one
    if 2 <= m <= 4 and not 10 <= mm < 20:
        return few
    return many


def tasks_word(n):
    return plural(n, 'задание', 'задания', 'заданий')


def points_word(n):
    return plural(n, 'балл', 'балла', 'баллов')


def topics_word(n):
    return plural(n, 'тема', 'темы', 'тем')


def lower_first(s):
    """Lower the first letter for use inside a sentence; Latin names (English grammar topics) stay."""
    return s if re.match(r'[A-Za-z]', s) else s[:1].lower() + s[1:]


def has_tex(text):
    return '\\(' in str(text) or '\\[' in str(text)


def tex_class(*texts):
    return ' tex' if any(has_tex(x) for x in texts) else ''


TEX = re.compile(r'\\\((.+?)\\\)', re.S)
TEX_SKIP = re.compile(r'\\(?:left|right|displaystyle|dfrac|tfrac|frac|sqrt|text|mathrm|quad|qquad)(?![a-zA-Z])|\\[,;:! ]')
TEX_OPS = re.compile(r'[=+\-<>]|\\(?:cdot|times|Rightarrow|Leftrightarrow|approx|leq?|geq?|neq?|pm|to|in|cup|cap)(?![a-zA-Z])')
TEX_WORDS = re.compile(r'\\(?:arcsin|arccos|arctg|arcctg|sin|cos|tan|ctg|tg|log|ln|lg|lim|min|max)(?![a-zA-Z])')


def tex_width(formula):
    """Rough width of a formula in letters: enough to tell a short formula from a line-long chain."""
    s = TEX_SKIP.sub('', formula)
    ops = len(TEX_OPS.findall(s))
    s = TEX_WORDS.sub('xxx', s)
    s = re.sub(r'\\[a-zA-Z]+', 'x', s)
    return len(re.sub(r'[{}^_\s\\]', '', s)) + 1.3 * ops


def widest_formula(*texts):
    return max([tex_width(f) for x in texts for f in TEX.findall(str(x or ''))] or [0])


def visible_len(text):
    """Length of a text as the reader sees it: formulas count by their rendered width, not by the LaTeX source."""
    text = str(text)
    return len(TEX.sub('', text)) + sum(tex_width(f) for f in TEX.findall(text))


def trainer_url(code, topic=None):
    return '/trenazher/?s=' + quote(code, safe='') + ('&t=' + quote(topic, safe='') if topic else '')


def wa_url(text):
    return 'https://wa.me/' + WA + '?text=' + quote(text, safe='')


def page_url(subject=None):
    return '/predmety/' + subject['slug'] + '/' if subject else '/predmety/'


def page_paths():
    """Site paths of all generated pages, hub first — for the sitemap."""
    return ['/predmety/'] + [page_url(s) for s in SUBJECTS]


# ---------- figures ----------
# Port of isSvg() from public/probnik/index.html, plus a well-formedness check and a tag whitelist,
# because here the drawing is written into the static page.
SVG_START = re.compile(r'^\s*<svg[\s>]')
SVG_BAD = re.compile(r'''<script|<foreignobject|<iframe|<object|<embed|srcdoc|[\s/"']on\w+\s*=|href|javascript:''', re.I)
SVG_TAGS = {'svg', 'g', 'line', 'polyline', 'polygon', 'rect', 'circle', 'ellipse', 'path', 'text', 'tspan', 'title', 'desc'}


def is_svg(s):
    if not isinstance(s, str) or not SVG_START.search(s) or SVG_BAD.search(s):
        return False
    if '<!' in s or '<?' in s:
        return False
    try:
        root = ElementTree.fromstring(s)
    except ElementTree.ParseError:
        return False
    for el in root.iter():
        if not isinstance(el.tag, str) or el.tag.rpartition('}')[2].lower() not in SVG_TAGS:
            return False
        for name, value in el.attrib.items():
            if name.rpartition('}')[2].lower().startswith('on') or 'url(' in value.lower():
                return False
    return True


def figure_html(svg):
    return '<div class="figure" role="img" aria-label="Рисунок к заданию">' + svg + '</div>' if is_svg(svg) else ''


# ---------- data ----------
def load_variants(code):
    docs = {}
    for d in sorted(DATA.iterdir()) if DATA.is_dir() else []:
        m = re.fullmatch(r'v(\d+)', d.name)
        path = d / (code + '.json')
        if d.is_dir() and m and path.exists():
            docs[int(m.group(1))] = json.loads(path.read_text(encoding='utf-8'))
    if not docs:
        raise SystemExit('No question files for "%s" in %s' % (code, DATA))
    return docs


def norm(name):
    return ' '.join(str(name or '').split()).lower()


def load_topics(code, docs):
    """Topics of the subject as the trainer shows them: [{name, n, refs, group}], order kept.

    topics.json is read as it is at build time. A topic lists its questions in "q" as
    [variant, index]; if a topic has no "q", its questions are found by the topic name / "aka".
    Topics may also be nested one level ({"name": group, "topics": [...]}).
    """
    try:
        index = json.loads(TOPICS.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return [], 0
    subject = next((s for s in index.get('subjects', []) if isinstance(s, dict) and s.get('code') == code), None)
    if not subject:
        return [], 0
    by_name = {}
    for v, doc in docs.items():
        for i, q in enumerate(doc.get('questions', [])):
            by_name.setdefault(norm(q.get('topic')), []).append((v, i))
    topics = []

    def add(item, group=None):
        name = ' '.join(str(item.get('name') or '').split())
        if not name:
            return
        refs = []
        for r in item.get('q') or []:
            if isinstance(r, (list, tuple)) and len(r) >= 2 and all(isinstance(x, int) for x in r[:2]):
                v, i = r[0], r[1]
                if v in docs and 0 <= i < len(docs[v].get('questions', [])):
                    refs.append((v, i))
        if not refs:
            for alias in [name] + [a for a in item.get('aka') or [] if isinstance(a, str)]:
                refs += by_name.get(norm(alias), [])
        n = item.get('n') if isinstance(item.get('n'), int) and item.get('n') > 0 else len(refs)
        label = group or item.get('group') or item.get('section')
        if n:
            topics.append(dict(name=name, n=n, refs=sorted(set(refs)), group=label if isinstance(label, str) else None))

    def walk(items, group=None):
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            if isinstance(item.get('topics'), list):
                walk(item['topics'], ' '.join(str(item.get('name') or '').split()) or group)
            else:
                add(item, group)

    walk(subject.get('topics'))
    for key in ('groups', 'sections'):
        walk(subject.get(key))
    count = subject.get('count') if isinstance(subject.get('count'), int) else sum(x['n'] for x in topics)
    return topics, count


def profile_pairs():
    """Pairs of profile subjects, taken from the calculator page so both pages always agree."""
    try:
        html = CALC.read_text(encoding='utf-8')
    except OSError:
        return []
    return re.findall(r"\{\s*id:\s*'[^']+',\s*a:\s*'([^']+)',\s*b:\s*'([^']+)'", html)


def points(q):
    return 2 if q['type'] == 'multi' else len(q.get('items') or []) if q['type'] == 'match' else 1


def layout(subject, docs):
    """Runs of tasks of one kind, the same in every variant: [{a, b, type, shared, options, items}].

    "shared" is True/False when every variant agrees for these positions and None when the
    place of the tasks with a shared text differs between variants. The official number of
    tasks and the maximum score are checked here.
    """
    facts = subject['facts']
    variants = [doc['questions'] for doc in docs.values()]
    for v, doc in docs.items():
        qs = doc['questions']
        total = sum(points(q) for q in qs)
        if len(qs) != facts['tasks'] or total != facts['max']:
            raise SystemExit('%s v%02d: %d tasks / %d points, expected %d / %d. Check the data before publishing the page.'
                             % (subject['code'], v, len(qs), total, facts['tasks'], facts['max']))
    cells = []
    for i in range(facts['tasks']):
        kinds = {qs[i]['type'] for qs in variants}
        if len(kinds) != 1:
            raise SystemExit('%s: task %d has different types in different variants' % (subject['code'], i + 1))
        shared = {bool(qs[i].get('context')) for qs in variants}
        cells.append([kinds.pop(), shared.pop() if len(shared) == 1 else None])
    unsure = {kind for kind, shared in cells if shared is None}
    runs = []
    for i, (kind, shared) in enumerate(cells):
        shared = None if kind in unsure else shared
        if runs and runs[-1]['type'] == kind and runs[-1]['shared'] == shared:
            runs[-1]['b'] = i + 1
        else:
            runs.append(dict(a=i + 1, b=i + 1, type=kind, shared=shared))
    for run in runs:
        qs = [v[i] for v in variants for i in range(run['a'] - 1, run['b'])]
        options = {len(q['options']) for q in qs}
        items = {len(q.get('items') or []) for q in qs}
        run['options'] = options.pop() if len(options) == 1 else None
        run['items'] = items.pop() if len(items) == 1 else None
    return runs


def contexts_per_variant(docs):
    counts = {len({q.get('context') for q in doc['questions'] if q.get('context')}) for doc in docs.values()}
    return counts.pop() if len(counts) == 1 else None


# ---------- choosing the sample tasks ----------
def blob(q, ctx=None):
    parts = [q.get('text'), q.get('explanation'), q.get('code'), q.get('figure')] + list(q.get('options') or []) + list(q.get('items') or [])
    if ctx:
        parts += [ctx.get('title'), ctx.get('text'), ctx.get('figure')]
    return '\n'.join(str(p) for p in parts if p)


def context_of(doc, q):
    if not q.get('context'):
        return None
    return next((c for c in doc.get('contexts') or [] if c.get('id') == q.get('context')), None)


def usable(q, ctx=None):
    if not q.get('text') or not q.get('options') or not q.get('answer') or len(str(q.get('explanation') or '')) < 20:
        return False
    if len(q['options']) > len(LETTERS) or any(not isinstance(a, int) or not 0 <= a < len(q['options']) for a in q['answer']):
        return False
    if q['type'] == 'match' and len(q.get('items') or []) != len(q['answer']):
        return False
    if q['type'] not in ('match', 'multi') and len(q['answer']) != 1:
        return False
    if MONEY.search(blob(q, ctx)) or len(q['text']) > 420:
        return False
    if q.get('figure') and not is_svg(q['figure']):
        return False
    if ctx and ctx.get('figure') and not is_svg(ctx['figure']):
        return False
    if not q.get('figure') and not ctx and NEEDS_FIGURE.search(q['text']):
        return False
    return True


def long_formulas(q):
    """0 when every formula of the task fits a phone screen, 1 or 2 when a formula would need scrolling."""
    width = max(widest_formula(q.get('text'), q.get('explanation'), *(q.get('items') or [])),
                widest_formula(*(q.get('options') or [])) + 6)
    return 0 if width <= 26 else 1 if width <= 34 else 2


def stable(code, ref):
    """Fixed pseudo-random order: the samples are spread over the variants and never change between runs."""
    return zlib.crc32(('%s/%s/%s' % (code, ref[0], ref[1])).encode('utf-8'))


def stems(name):
    return {w[:6] for w in re.findall(r'[a-zа-яё]+', name.lower()) if len(w) > 5}


def pick_examples(subject, docs, topics):
    """Sample tasks as groups [(context or None, [example, ...])], example = dict(q, topic, ref)."""
    code = subject['code']
    ranked = sorted(topics, key=lambda x: (-x['n'], x['name'].lower()))

    def candidates(topic, kind, figure=None):
        found = []
        for ref in topic['refs']:
            q = docs[ref[0]]['questions'][ref[1]]
            if q['type'] != kind or q.get('context') or not usable(q):
                continue
            if figure is not None and bool(q.get('figure')) != figure:
                continue
            found.append(ref)
        return sorted(found, key=lambda r: (long_formulas(docs[r[0]]['questions'][r[1]]), stable(code, r)))

    chosen, used = [], []

    def take(kind, count, figure=None):
        # First pass keeps the samples on clearly different topics, the second one relaxes that.
        for strict in (True, False):
            for topic in ranked:
                if count <= 0:
                    return
                if any(topic is u for u in used) or (strict and any(stems(topic['name']) & stems(u['name']) for u in used)):
                    continue
                found = candidates(topic, kind, figure)
                if found:
                    ref = found[0]
                    chosen.append(dict(q=docs[ref[0]]['questions'][ref[1]], topic=topic, ref=ref))
                    used.append(topic)
                    count -= 1

    free = sum(1 for topic in ranked if candidates(topic, 'single'))
    if free >= 5:
        singles = 6 if subject['profile'] else 8 if subject['facts']['tasks'] >= 20 else 7
        take('single', FIGURES, figure=True)
        take('single', singles - len(chosen), figure=False)
        take('single', singles - len(chosen))
        chosen.sort(key=lambda e: (e['ref'][1], e['ref'][0]))
        for kind in ('match', 'multi'):
            before = len(chosen)
            take(kind, 1, figure=False)
            if len(chosen) == before:
                take(kind, 1)
        return [(None, chosen)]

    # Every task belongs to a text (reading literacy): two texts with three or four tasks each.
    groups = {}
    for topic in topics:
        for ref in topic['refs']:
            doc = docs[ref[0]]
            q = doc['questions'][ref[1]]
            ctx = context_of(doc, q)
            if ctx and q['type'] == 'single' and usable(q, ctx) and len(str(ctx.get('text') or '')) <= 2200:
                group = groups.setdefault((ref[0], str(ctx.get('id'))), dict(ctx=ctx, items=[]))
                if all(e['ref'] != ref for e in group['items']):
                    group['items'].append(dict(q=q, topic=topic, ref=ref))
    order = sorted((g for g in groups if len(groups[g]['items']) >= 3),
                   key=lambda g: zlib.crc32(('%s/%s/%s' % (code, g[0], g[1])).encode('utf-8')))
    out, seen_variants, seen_topics = [], set(), set()
    for key in order:
        if len(out) == 2:
            break
        if key[0] in seen_variants:
            continue
        items = sorted(groups[key]['items'], key=lambda e: e['ref'][1])
        fresh = [e for e in items if e['topic']['name'] not in seen_topics]
        picked = (fresh + [e for e in items if e not in fresh])[:4]
        picked.sort(key=lambda e: e['ref'][1])
        seen_topics |= {e['topic']['name'] for e in picked}
        seen_variants.add(key[0])
        out.append((groups[key]['ctx'], picked))
    return out


# ---------- HTML pieces ----------
def option_li(mark, text, right=False):
    cls = ' class="ok"' if right else ''
    return '<li%s><b>%s</b><span class="pre%s">%s</span></li>' % (cls, mark, tex_class(text), t(text))


def options_html(q, lang):
    opts = [str(o) for o in q['options']]
    longest = max(visible_len(o) for o in opts)
    two = ' two' if longest <= 30 else ''
    if longest <= 9:
        two += ' short'
    if q['type'] == 'match':
        rows = ''.join(option_li(LETTERS[i], item) for i, item in enumerate(q['items']))
        nums = ''.join(option_li(i + 1, o) for i, o in enumerate(opts))
        return ('<ul class="opts rows"%s>%s</ul><p class="hint">Для каждой строки выберите номер ответа:</p>'
                '<ul class="opts num%s"%s>%s</ul>' % (lang, rows, two, lang, nums))
    square = ' sq' if q['type'] == 'multi' else ''
    lis = ''.join(option_li(LETTERS[i], o, i in q['answer']) for i, o in enumerate(opts))
    return '<ul class="opts%s%s"%s>%s</ul>' % (two, square, lang, lis)


def answer_html(q, lang):
    opts = [str(o) for o in q['options']]
    if q['type'] == 'match':
        parts = '<br>'.join('%s — %d) %s' % (LETTERS[i], a + 1, t(opts[a])) for i, a in enumerate(q['answer']))
        return '<p class="ans pre%s"><b>Ответ:</b> <span%s>%s</span></p>' % (tex_class(*opts), lang, parts)
    if q['type'] == 'multi':
        return '<p class="ans"><b>Ответ:</b> %s</p>' % ', '.join(LETTERS[a] for a in sorted(q['answer']))
    a = q['answer'][0]
    return '<p class="ans pre%s"><b>Ответ:</b> <span%s>%s) %s</span></p>' % (tex_class(opts[a]), lang, LETTERS[a], t(opts[a]))


KIND = {'single': 'Один правильный ответ', 'match': 'На соответствие · до 2 баллов', 'multi': 'Один или несколько ответов · до 2 баллов'}


def task_html(subject, number, example):
    q, topic = example['q'], example['topic']
    lang = ' lang="en"' if subject.get('lang') == 'en' else ''
    code = '<pre class="code">' + t(q['code']) + '</pre>' if q.get('code') else ''
    more = ('<p class="more"><a href="%s">Тема «%s» в тренажёре: %d %s</a></p>'
            % (t(trainer_url(subject['code'], topic['name'])), t(topic['name']), topic['n'], tasks_word(topic['n'])))
    return ('<article class="task" id="zadanie-%d">' % number
            + '<div class="meta"><span class="no" aria-hidden="true">%d</span><span class="tag">%s</span><span>Задание %d. %s</span></div>'
            % (number, t(topic['name']), number, KIND.get(q['type'], ''))
            + '<div class="qtext pre%s"%s>%s</div>' % (tex_class(q['text']), lang, t(q['text']))
            + figure_html(q.get('figure')) + code + options_html(q, lang)
            + '<details class="sol"><summary>Ответ и решение</summary><div class="sol-body">' + answer_html(q, lang)
            + '<div class="pre%s"><b>Решение.</b> %s</div>' % (tex_class(q['explanation']), t(q['explanation']))
            + more + '</div></details></article>')


def examples_html(subject, groups):
    out, number = [], 0
    lang = ' lang="en"' if subject.get('lang') == 'en' else ''
    for ctx, items in groups:
        if ctx:
            title = '<p class="ctitle">%s</p>' % t(ctx['title']) if ctx.get('title') else ''
            out.append('<div class="context"%s>%s<div class="pre%s">%s</div>%s</div>'
                       % (lang, title, tex_class(ctx.get('text')), t(ctx.get('text') or ''), figure_html(ctx.get('figure'))))
        for example in items:
            number += 1
            out.append(task_html(subject, number, example))
    return ''.join(out), number


def run_label(run):
    return str(run['a']) if run['a'] == run['b'] else '%d–%d' % (run['a'], run['b'])


def run_text(subject, run):
    of = ' из %s' % NUM_GEN.get(run['options'], run['options']) if run['options'] else ''
    if run['type'] == 'match':
        if run['items']:
            return 'На соответствие: к каждому из %s пунктов нужно подобрать ответ%s' % (NUM_GEN.get(run['items'], run['items']), of), 'до 2'
        return 'На соответствие', 'до 2'
    if run['type'] == 'multi':
        return 'Один или несколько правильных ответов' + of, 'до 2'
    text = 'Один правильный ответ' + of
    if run['shared'] is True:
        text += '; задания ' + subject['shared']
    elif run['shared'] is None:
        text += '; часть заданий — к общему условию (тексту, таблице или рисунку)'
    return text, '1'


def format_html(subject, runs, docs):
    facts, name, po = subject['facts'], subject['name'], subject['po']
    title = ('Формат: %s на ЕНТ %d' % (lower_first(name), YEAR)) if subject.get('on_ent') else 'Формат ЕНТ %s в %d году' % (po, YEAR)
    kind = 'профильный предмет ЕНТ' if subject['profile'] else 'обязательный предмет ЕНТ, его сдают все'
    intro = ('%s — %s. В тесте %d %s, максимум — %d %s из %d. Чтобы результат засчитали, нужно набрать не менее %d %s.'
             % (t(name), kind, facts['tasks'], tasks_word(facts['tasks']), facts['max'], points_word(facts['max']), TOTAL['max'],
                facts['min'], points_word(facts['min'])))
    rows = ''
    for run in runs:
        text, pts = run_text(subject, run)
        rows += '<tr><td class="k">%s</td><td>%s</td><td class="n">%s</td></tr>' % (run_label(run), t(text), pts)
    table = ('<div class="table-wrap"><table class="tbl"><thead><tr><th>Задания</th><th>Тип</th><th class="n">Баллы</th></tr></thead>'
             '<tbody>' + rows + '</tbody></table></div>'
             '<p class="small muted">Порядок заданий — как в пробнике MUS.KZ, который собран по формату ЕНТ.</p>')
    extra = []
    if any(run['type'] in ('match', 'multi') for run in runs):
        extra.append('Задание с одним правильным ответом стоит 1 балл. Задания на соответствие и с одним или несколькими правильными ответами — '
                     'до 2 баллов: 2 балла за полностью верный ответ, 1 балл, если допущена одна ошибка, и 0 баллов при двух и более ошибках. '
                     'Поэтому заданий %d, а баллов %d.' % (facts['tasks'], facts['max']))
    else:
        extra.append('Каждое задание — с одним правильным ответом и стоит 1 балл.')
    if subject['code'] == 'reading':
        n = contexts_per_variant(docs)
        if n:
            extra.append('Все задания относятся к текстам: в варианте пробника %d %s, к каждому — несколько вопросов.'
                         % (n, plural(n, 'текст', 'текста', 'текстов')))
    official = subject.get('official') or name
    pairs = [(a, b) for a, b in profile_pairs() if official in (a, b)] if subject['profile'] else []
    if pairs:
        listed = ', '.join('%s и %s' % (lower_first(a), lower_first(b)) for a, b in pairs)
        lead = 'В правилах ЕНТ предмет называется «%s». Он' % t(official) if subject.get('official') else t(name)
        extra.append('%s входит в %s профильных предметов: %s.' % (lead, plural(len(pairs), 'пару', 'пары', 'пары'), t(listed)))
    extra.append('Всего на ЕНТ %d предметов и %d заданий, на весь тест отводится %d минут. '
                 'Сумму по всем предметам и пороговые баллы для поступления считает <a href="/kalkulyator/">калькулятор баллов ЕНТ</a>, '
                 'там же — <a href="/kalkulyator/#istochniki">ссылки на официальные правила</a>.'
                 % (TOTAL['subjects'], TOTAL['tasks'], TOTAL['minutes']))
    return ('<section class="block" id="format"><h2>%s</h2><p>%s</p>%s' % (t(title), intro, table)
            + ''.join('<p>%s</p>' % p for p in extra) + '</section>')


def topic_link(subject, topic):
    return ('<li><a class="topic" href="%s">%s<i>%d</i></a></li>'
            % (t(trainer_url(subject['code'], topic['name'])), t(topic['name']), topic['n']))


def topics_html(subject, topics, count):
    po = subject['po']
    all_link = '<a href="%s">' % t(trainer_url(subject['code']))
    if not topics:
        return ('<section class="block" id="temy"><h2>Темы ЕНТ %s</h2><p>Темы и задания по ним — в %sтренажёре %s</a>.</p></section>'
                % (po, all_link, po))
    intro = ('В тренажёре MUS.KZ %s — %d %s и %d %s. Число рядом с темой — сколько по ней заданий. '
             'Нажмите на тему, чтобы решать только её.' % (po, len(topics), topics_word(len(topics)), count, tasks_word(count)))
    groups = []
    for topic in topics:
        if not groups or groups[-1][0] != topic['group']:
            groups.append((topic['group'], []))
        groups[-1][1].append(topic)
    if len(groups) > 1 or groups[0][0]:
        body = ''.join(('<h3>%s</h3>' % t(group) if group else '') + '<ul class="topics">'
                       + ''.join(topic_link(subject, x) for x in items) + '</ul>' for group, items in groups)
    else:
        shown, rest = topics[:VISIBLE_TOPICS], topics[VISIBLE_TOPICS:]
        if len(rest) < 6:
            shown, rest = topics, []
        body = '<ul class="topics">' + ''.join(topic_link(subject, x) for x in shown) + '</ul>'
        if rest:
            body += ('<details class="fold"><summary>Показать ещё %d %s</summary><ul class="topics">' % (len(rest), topics_word(len(rest)))
                     + ''.join(topic_link(subject, x) for x in rest) + '</ul></details>')
    return ('<section class="block" id="temy"><h2>Темы ЕНТ %s</h2><p>%s</p>%s<p>%sОткрыть все темы в тренажёре</a></p></section>'
            % (po, intro, body, all_link))


def subject_card(subject, stats=None, current=None):
    if subject is current:
        return ''
    facts = subject['facts']
    line = '%d %s · %d %s · минимум %d' % (facts['tasks'], tasks_word(facts['tasks']), facts['max'], points_word(facts['max']), facts['min'])
    more = ''
    if stats:      # the hub: the cards already stand under "required" / "profile" headings
        n, count = stats
        if n:
            more = '<span>%d %s и %d %s с решениями</span>' % (n, topics_word(n), count, tasks_word(count))
        more += '<em>Формат, темы и задания →</em>'
    else:
        line = ('Профильный предмет: ' if subject['profile'] else 'Обязательный предмет: ') + line
    return ('<li><a class="subj-card" href="%s"><b>%s</b><span>%s</span>%s</a></li>'
            % (page_url(subject), t(subject['name']), line, more))


def head_html(title, desc, path, jsonld, mono=False):
    url = SITE + path
    fonts = 'family=Golos+Text:wght@400;500;600;700;800&family=Caveat:wght@600;700' + ('&family=JetBrains+Mono:wght@400' if mono else '')
    ld = ''.join('<script type="application/ld+json">' + json.dumps(block, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
                 for block in jsonld)
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t(title)} | MUS.KZ</title>
<meta name="description" content="{t(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="ru_RU">
<meta property="og:site_name" content="MUS.KZ">
<meta property="og:title" content="{t(title)}">
<meta property="og:description" content="{t(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/static/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/static/favicon.svg?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
{ld}<style>{CSS}</style>
<script src="/static/metrika.js" defer></script>
</head>
<body>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="/" aria-label="MUS.KZ — на главную">{LOGO}MUS.KZ</a>
    <a class="btn btn-line btn-sm" href="/probnik/">Бесплатный пробник</a>
  </div>
</header>
"""


def breadcrumbs(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': SITE + path}
                                for i, (name, path) in enumerate(items)]}


FOOT = """<footer class="wrap foot">
  <p>MUS.KZ — онлайн-школа подготовки к ЕНТ. <a href="/">Главная</a> · <a href="/predmety/">Предметы ЕНТ</a> · <a href="/probnik/">Пробник ЕНТ</a> · <a href="/trenazher/">Тренажёр</a> · <a href="/kalkulyator/">Калькулятор баллов</a> · <a href="/zadacha-dnya/">Задача дня</a></p>
  <p>Задания на странице — из пробников MUS.KZ, составленных по формату ЕНТ. Это не официальные задания Национального центра тестирования.</p>
</footer>
"""


def subject_page(subject, stats):
    code, name, po, facts = subject['code'], subject['name'], subject['po'], subject['facts']
    docs = load_variants(code)
    topics, count = load_topics(code, docs)
    stats[code] = (len(topics), count)
    runs = layout(subject, docs)
    groups = pick_examples(subject, docs, topics)
    samples, shown = examples_html(subject, groups)
    with_tex = has_tex(samples)
    with_code = '<pre class="code">' in samples

    on_ent = subject.get('on_ent')
    solved = 'разбором' if code == 'reading' else 'решениями'
    head = '%s на ЕНТ %d' % (name, YEAR) if on_ent else 'ЕНТ %s %d' % (po, YEAR)
    h1 = '%s: формат, темы и задания с %s' % (head, solved)
    title = '%s: задания с %s, темы' % (head, solved) + ('' if on_ent else ', формат')
    desc = ('%s: %d %s, максимум %d %s, минимум %d. ' % (head, facts['tasks'], tasks_word(facts['tasks']), facts['max'],
                                                          points_word(facts['max']), facts['min'])
            + ('%d %s с заданиями, ' % (len(topics), topics_word(len(topics))) if topics else '')
            + 'примеры заданий с ответами и %s, бесплатный пробник — тест онлайн — и тренажёр по темам.' % solved)
    kind = 'профильный предмет ЕНТ' if subject['profile'] else 'обязательный предмет ЕНТ'
    lead = ('%s — %s: %d %s и до %d %s из %d. На странице — как устроен тест, список тем и задания с ответами и %s. '
            'Проверить себя можно сразу: пробник и тренажёр бесплатные.'
            % (name, kind, facts['tasks'], tasks_word(facts['tasks']), facts['max'], points_word(facts['max']), TOTAL['max'], solved))
    wa = t(wa_url('Здравствуйте! Готовлюсь к ЕНТ, нужна помощь %s. Хочу на бесплатный первый урок MUS.KZ' % po))
    trainer = t(trainer_url(code))

    hero = f"""<main>
  <section class="wrap hero">
    <div class="hero-text">
      <nav aria-label="Навигация по сайту"><ol class="crumbs"><li><a href="/">Главная</a></li><li><a href="/predmety/">Предметы ЕНТ</a></li><li aria-current="page">{t(name)}</li></ol></nav>
      <h1>{t(h1)}</h1>
      <p class="lead">{t(lead)}</p>
      <div class="actions">
        <a class="btn" href="/probnik/">Пройти пробник</a>
        <a class="btn btn-ghost" href="{trainer}">Тренажёр по темам</a>
      </div>
    </div>
    <div class="facts grid-paper" role="group" aria-label="{t(name)} на ЕНТ в цифрах">
      <div class="fact"><b>{facts['tasks']}</b><span>{tasks_word(facts['tasks'])}</span></div>
      <div class="fact top"><b>{OVAL}{facts['max']}</b><span>{points_word(facts['max'])} максимум</span></div>
      <div class="fact"><b>{facts['min']}</b><span>{points_word(facts['min'])} минимум</span></div>
    </div>
  </section>
"""
    side = f"""    <aside class="side">
      <nav class="toc" aria-label="На этой странице"><b>На этой странице</b><a href="#format">Формат</a><a href="#temy">Темы</a><a href="#zadaniya">Задания с {solved}</a><a href="#plan">Как готовиться</a><a href="#predmety">Другие предметы</a></nav>
      <div class="side-cta"><strong>Первый урок бесплатно</strong><p>Разберём ваши ошибки и составим план подготовки.</p><a class="btn btn-apricot btn-sm" href="{wa}" target="_blank" rel="noopener">Написать в WhatsApp</a></div>
    </aside>
"""
    if code == 'reading':
        intro = ('Ниже — %d %s и %d %s к ним из пробников MUS.KZ. Сначала ответьте сами, потом откройте «Ответ и решение».'
                 % (len(groups), plural(len(groups), 'текст', 'текста', 'текстов'), shown, tasks_word(shown)))
    else:
        intro = ('%d %s из пробников MUS.KZ по разным темам. Сначала решите сами, потом откройте «Ответ и решение» — '
                 'там правильный вариант и объяснение.' % (shown, tasks_word(shown)))
    examples = ''
    if shown:
        examples = f"""<section class="block" id="zadaniya"><h2>Задания ЕНТ {po} с {solved}</h2><p>{intro}</p>
<div class="tasks">{samples}</div>
<div class="try grid-paper"><p>Хотите ещё? В тренажёре {count} {tasks_word(count)} {po} с решениями.</p><div class="actions"><a class="btn" href="{trainer}">Тренажёр по темам</a><a class="btn btn-ghost" href="/probnik/">Пройти пробник</a></div></div>
</section>"""
    plan = f"""<section class="block" id="plan"><h2>Как готовиться к ЕНТ {po}</h2>
<ol class="steps">
<li><i aria-hidden="true">1</i><strong>Пройдите пробник</strong><p>Полный вариант в формате ЕНТ: пять предметов, таймер и баллы сразу после теста. <a href="/probnik/">Пройти пробник</a></p></li>
<li><i aria-hidden="true">2</i><strong>Выпишите слабые темы</strong><p>После теста пробник показывает темы, в которых были ошибки. Начинайте с них, а не со всего учебника подряд.</p></li>
<li><i aria-hidden="true">3</i><strong>Отработайте их в тренажёре</strong><p>Выберите одну тему и решайте только её: после каждого ответа — проверка и объяснение. <a href="{trainer}">Тренажёр {po}</a></p></li>
<li><i aria-hidden="true">4</i><strong>Решайте задачу дня</strong><p>Одна задача ЕНТ каждый день, с решением и типичными ошибками. <a href="/zadacha-dnya/">Задача дня</a></p></li>
</ol></section>"""
    cta = f"""<section class="cta" id="urok"><h2>Первый урок в MUS.KZ — бесплатно</h2>
<p>MUS.KZ — онлайн-школа подготовки к ЕНТ: живые уроки в небольших группах. Напишите нам — разберём ваши ошибки и подскажем, с чего начать подготовку {po}.</p>
<div class="actions"><a class="btn btn-apricot" href="{wa}" target="_blank" rel="noopener">Записаться в WhatsApp</a><a class="btn btn-line" href="{CHANNEL}" target="_blank" rel="noopener">Telegram-канал</a><a class="btn btn-line" href="/probnik/">Пройти пробник</a><a class="btn btn-line" href="{trainer}">Тренажёр по темам</a></div></section>"""
    others = ('<section class="block" id="predmety"><h2>Другие предметы ЕНТ</h2><ul class="subjects">'
              + ''.join(subject_card(s, current=subject) for s in SUBJECTS)
              + '</ul><p><a href="/predmety/">Все предметы ЕНТ</a> · <a href="/kalkulyator/">Калькулятор баллов ЕНТ</a></p></section>')
    crumbs = breadcrumbs([('Главная', '/'), ('Предметы ЕНТ', '/predmety/'), (name, page_url(subject))])
    blocks = [format_html(subject, runs, docs), topics_html(subject, topics, count), examples, plan, cta, others]
    html = (head_html(title, desc, page_url(subject), [crumbs], mono=with_code) + hero
            + '  <div class="wrap layout">\n' + side + '    <div class="content">\n'
            + '\n'.join(b for b in blocks if b)
            + '\n    </div>\n  </div>\n</main>\n' + FOOT + (MATHJAX + '\n' if with_tex else '') + '</body>\n</html>\n')
    return html, dict(topics=len(topics), count=count, examples=shown, figures=samples.count('class="figure"'), tex=with_tex)


def hub_page(stats):
    title = 'Предметы ЕНТ %d: формат, темы и задания с решениями' % YEAR
    desc = ('Предметы ЕНТ %d: история Казахстана, математическая грамотность, грамотность чтения и профильные предметы. '
            'По каждому — формат, список тем и задания с ответами и решениями. Бесплатный пробник и тренажёр.' % YEAR)
    required = ''.join(subject_card(s, stats.get(s['code'])) for s in SUBJECTS if not s['profile'])
    profile = ''.join(subject_card(s, stats.get(s['code'])) for s in SUBJECTS if s['profile'])
    row = '<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td></tr>'
    rows = ''.join(row % ('<a href="%s">%s</a>' % (page_url(s), t(s['name'])), s['facts']['tasks'], s['facts']['max'], s['facts']['min'])
                   for s in SUBJECTS if not s['profile'])
    rows += row % ('Первый профильный предмет', PROFILE['tasks'], PROFILE['max'], PROFILE['min'])
    rows += row % ('Второй профильный предмет', PROFILE['tasks'], PROFILE['max'], PROFILE['min'])
    rows += row % ('<b>Всего</b>', '<b>%d</b>' % TOTAL['tasks'], '<b>%d</b>' % TOTAL['max'], '')
    wa = t(wa_url('Здравствуйте! Готовлюсь к ЕНТ. Хочу на бесплатный первый урок MUS.KZ'))
    item_list = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Предметы ЕНТ %d' % YEAR,
                 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': s['name'], 'url': SITE + page_url(s)}
                                     for i, s in enumerate(SUBJECTS)]}
    body = f"""<main class="hub">
  <section class="wrap hero">
    <div class="hero-text">
      <nav aria-label="Навигация по сайту"><ol class="crumbs"><li><a href="/">Главная</a></li><li aria-current="page">Предметы ЕНТ</li></ol></nav>
      <h1>Предметы ЕНТ {YEAR}</h1>
      <p class="lead">На ЕНТ {TOTAL['subjects']} предметов: три обязательных и два профильных. По каждому предмету — формат, список тем и задания с ответами и решениями.</p>
      <div class="actions">
        <a class="btn" href="/probnik/">Пройти пробник</a>
        <a class="btn btn-ghost" href="/trenazher/">Тренажёр по темам</a>
      </div>
    </div>
    <div class="facts big grid-paper" role="group" aria-label="ЕНТ в цифрах">
      <div class="fact"><b>{TOTAL['tasks']}</b><span>{tasks_word(TOTAL['tasks'])}</span></div>
      <div class="fact top"><b>{OVAL}{TOTAL['max']}</b><span>{points_word(TOTAL['max'])} максимум</span></div>
      <div class="fact"><b>{TOTAL['minutes']}</b><span>минут на тест</span></div>
    </div>
  </section>
  <div class="wrap hub-main">
    <section class="block" id="obyazatelnye"><h2>Обязательные предметы</h2><p>Эти три предмета сдают все.</p><ul class="subjects">{required}</ul></section>
    <section class="block" id="profilnye"><h2>Профильные предметы</h2><p>Два профильных предмета зависят от того, куда вы поступаете. Здесь — предметы, по которым у MUS.KZ есть пробник и тренажёр; какие пары предметов бывают, смотрите в <a href="/kalkulyator/">калькуляторе баллов</a>.</p><ul class="subjects">{profile}</ul></section>
    <section class="block" id="format"><h2>Сколько заданий и баллов на ЕНТ</h2>
      <div class="table-wrap"><table class="tbl"><thead><tr><th>Предмет</th><th class="n">Заданий</th><th class="n">Максимум</th><th class="n">Минимум</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p>Чтобы результат засчитали, нужно набрать минимум по каждому предмету и общий пороговый балл. Пороги для поступления и ссылки на официальные правила — в <a href="/kalkulyator/">калькуляторе баллов ЕНТ</a>.</p>
    </section>
    <section class="cta" id="urok"><h2>Первый урок в MUS.KZ — бесплатно</h2>
      <p>MUS.KZ — онлайн-школа подготовки к ЕНТ: живые уроки в небольших группах. Начните с бесплатного пробника, а слабые темы разберём на уроке.</p>
      <div class="actions"><a class="btn btn-apricot" href="{wa}" target="_blank" rel="noopener">Записаться в WhatsApp</a><a class="btn btn-line" href="{CHANNEL}" target="_blank" rel="noopener">Telegram-канал</a><a class="btn btn-line" href="/probnik/">Пройти пробник</a><a class="btn btn-line" href="/zadacha-dnya/">Задача дня</a></div>
    </section>
  </div>
</main>
"""
    crumbs = breadcrumbs([('Главная', '/'), ('Предметы ЕНТ', '/predmety/')])
    return head_html(title, desc, '/predmety/', [crumbs, item_list]) + body + FOOT + '</body>\n</html>\n'


def write(path, html):
    if '₸' in html:
        raise SystemExit('%s: the ₸ sign must not appear on the public pages' % path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding='utf-8', newline='\n')


def build():
    """Write the hub and the subject pages; returns {slug: summary}, the hub under the '' key."""
    stats, report, pages = {}, {}, {}
    for subject in SUBJECTS:
        pages[subject['slug']], report[subject['slug']] = subject_page(subject, stats)
    for slug, html in pages.items():
        write(OUT / slug / 'index.html', html)
    write(OUT / 'index.html', hub_page(stats))
    report[''] = dict(pages=len(pages) + 1)
    return report


def main():
    report = build()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print('Wrote %s: %d pages' % (OUT.relative_to(ROOT), report['']['pages']))
    for subject in SUBJECTS:
        r = report[subject['slug']]
        print('  %-28s %3d topics, %3d questions, %d samples (%d with a figure)%s'
              % (subject['slug'], r['topics'], r['count'], r['examples'], r['figures'], ', MathJax' if r['tex'] else ''))


if __name__ == '__main__':
    main()
