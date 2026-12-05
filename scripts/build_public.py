"""Build the landing page without a database or running backend."""
import sys
import json
import os
import shutil
import time
from urllib.request import urlopen
from urllib.error import URLError
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.public_pages import landing_context, SITE_URL
import subprocess

TOOL_PAGES = ('probnik', 'trenazher', 'kalkulyator', 'zadacha-dnya', 'predmety')

REDIRECT_HOME = ('<!doctype html><html lang="ru"><head><meta charset="utf-8">'
                 '<meta http-equiv="refresh" content="0; url=/"><link rel="canonical" href="/">'
                 '<title>MUS.KZ</title></head><body><a href="/">MUS.KZ — на главную</a></body></html>')


def build(cabinet_url, output=None):
    url=urlsplit(cabinet_url)
    if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or url.fragment or url.path not in ('','/'):
        raise ValueError('CABINET_URL must be the HTTPS origin of your Render web service, without a path or credentials.')
    login=cabinet_url.rstrip('/')+'/login'
    source=os.environ.get('PUBLIC_CONTENT_URL','').strip()
    if source:
        parsed=urlsplit(source)
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('PUBLIC_CONTENT_URL must be a public HTTPS URL without secrets.')
        for attempt in range(4):
            try:
                with urlopen(source,timeout=45) as response:
                    data=json.load(response)
                break
            except (URLError,TimeoutError):
                if attempt==3: raise RuntimeError('Public content endpoint unavailable; deployment stopped, previous site remains live.') from None
                time.sleep(5)
    else:
        data=json.loads((ROOT/'public/content.json').read_text(encoding='utf-8'))
    env=Environment(loader=FileSystemLoader(ROOT/'app/templates'),autoescape=select_autoescape(['html']))
    env.filters['date']=lambda value: datetime.fromisoformat(value).astimezone(ZoneInfo('Asia/Qyzylorda')).strftime('%d.%m.%Y · %H:%M') if value else '—'
    env.filters['label']=lambda value: {'subscription':'Из абонемента','separate':'Отдельная оплата','free':'Бесплатно'}.get(value,value)
    data['events']=[event for event in data['events'] if datetime.fromisoformat(event['starts_at'])>datetime.now(timezone.utc)]
    common=dict(settings=data['settings'],user=None,public_only=True,static_site=True,cabinet_login_url=login)
    html=env.get_template('landing.html').render(events=data['events'],**landing_context(),**common)
    output=Path(output or ROOT/'dist-public')
    output.mkdir(parents=True,exist_ok=True)
    (output/'index.html').write_text(html,encoding='utf-8')
    # The personal teacher pages are archived (archive/teacher-profiles/); old links lead home.
    for subject in ('math', 'russian'):
        directory = output / subject
        directory.mkdir(exist_ok=True)
        (directory / 'index.html').write_text(REDIRECT_HOME, encoding='utf-8')
    # Copy only public assets, never app sources, configuration, or uploaded files.
    shutil.copytree(ROOT/'app/static',output/'static',dirs_exist_ok=True)
    # Self-contained free tools: the practice test with its question files, the topic trainer,
    # the score calculator and the task of the day. Each lives in public/<name>/.
    if (ROOT/'scripts/build_trainer_index.py').exists() and (ROOT/'public/trenazher').exists():
        subprocess.run([sys.executable,str(ROOT/'scripts/build_trainer_index.py')],check=True,cwd=ROOT,stdout=subprocess.DEVNULL)
    # Subject pages read the fresh topics.json, so they are built after the trainer index.
    if (ROOT/'scripts/build_subject_pages.py').exists():
        subprocess.run([sys.executable,str(ROOT/'scripts/build_subject_pages.py')],check=True,cwd=ROOT,stdout=subprocess.DEVNULL)
    pages=[]
    for name in TOOL_PAGES:
        if not (ROOT/'public'/name/'index.html').exists():
            continue
        if (output/name).exists():
            shutil.rmtree(output/name)
        shutil.copytree(ROOT/'public'/name,output/name)
        pages.append(name)
    urls=[SITE_URL+'/']+[f'{SITE_URL}/{name}/' for name in pages]
    if 'predmety' in pages:
        urls+=[f'{SITE_URL}/predmety/{d.name}/' for d in sorted((ROOT/'public/predmety').iterdir()) if (d/'index.html').exists()]
    (output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        +''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n',encoding='utf-8')
    (output/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n',encoding='utf-8')
    return output

if __name__=='__main__':
    print(build(os.environ.get('CABINET_URL','https://mus-kz.onrender.com')))
