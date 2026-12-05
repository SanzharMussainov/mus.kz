from datetime import timedelta
from app.db import now
from app.models import Meeting
from app.export_public import export
from scripts.build_public import build
import pytest


def test_export_is_public_allowlist(db,data):
    data['course'].public=True
    data['g1'].meet_url='https://meet.google.com/private-meeting'
    db.add(Meeting(title='Private event',is_event=True,public=False,starts_at=now()+timedelta(days=2),duration=60))
    db.commit()
    result=export(db)
    assert len(result['courses'])==1
    assert len(result['groups'])==2
    assert result['events']==[]
    assert 'meet_url' not in result['groups'][0]
    assert set(result)=={'settings','courses','groups','events'}
    assert 'password_hash' not in str(result)


def test_static_build_has_no_backend_requests(tmp_path,monkeypatch):
    monkeypatch.delenv('DATABASE_URL',raising=False)
    output=build('https://cabinet.example.com',tmp_path)
    html=(output/'index.html').read_text(encoding='utf-8')
    assert 'https://cabinet.example.com/login' in html
    assert 'href="/login"' not in html
    assert '<form' not in html and 'csrf' not in html
    assert (output/'probnik/index.html').is_file()
    assert (output/'probnik/data/v01/math.json').is_file()
    assert (output/'static/teacher.jpg').is_file()
    assert not (output/'static/teacher-aigul.jpg').exists()
    assert (output/'static/logo.jpg').is_file()
    assert not (output/'.env').exists()
    with pytest.raises(ValueError): build('https://user:secret@example.com',tmp_path)
    with pytest.raises(ValueError): build('',tmp_path)


def test_ent_school_pages(client, db, data, tmp_path, monkeypatch):
    from app.public_pages import page_data
    sample = dict(courses=[dict(title='Algebra', direction='Математика'), dict(title='Reading', direction='Русский язык')], groups=[dict(title='M', direction='Математика'), dict(title='R', direction='Русский язык')])
    assert [g['title'] for g in page_data(sample, 'math')['groups']] == ['M']
    assert [c['title'] for c in page_data(sample, 'russian')['courses']] == ['Reading']
    home = client.get('/')
    assert home.status_code == 200
    for route in ('/math/', '/russian/'):
        response = client.get(route, follow_redirects=False)
        assert response.status_code == 301 and response.headers['location'] == '/'
    from app.public_pages import SITE_URL
    for route, target in (('/probnik/', '/probnik/'), ('/probnik', '/probnik/'), ('/trenazher/?s=math&t=x', '/trenazher/?s=math&t=x'),
                          ('/kalkulyator/', '/kalkulyator/'), ('/zadacha-dnya/', '/zadacha-dnya/'),
                          ('/probnik/data/v01/math.json', '/probnik/data/v01/math.json')):
        response = client.get(route, follow_redirects=False)
        assert response.status_code == 302 and response.headers['location'] == SITE_URL + target
    from scripts.build_public import ROOT
    probnik = (ROOT/'public/probnik/index.html').read_text(encoding='utf-8')
    assert 'Пробник ЕНТ' in probnik and "english:" in probnik and "География и английский язык" in probnik
    monkeypatch.delenv('PUBLIC_CONTENT_URL', raising=False)
    build('https://cabinet.example.com', tmp_path)
    landing = (tmp_path/'index.html').read_text(encoding='utf-8')
    for text in ('https://wa.me/77771102585?text=', '+7 777 110 25 85', 'https://forms.gle/sQU8Ba7ngVowuxZM9',
                 'https://t.me/+iMzbFj1piQcwMTBi', 'href="/probnik/"', 'theme-ent',
                 'src="/static/teacher.jpg"', 'Санжар Русланович', 'Назарбаев Университет', 'по 1 часу',
                 'Айым Жандарбекқызы', 'src="/static/teacher-aiym.jpg"', 'Astana International University', 'IELTS 7',
                 'Английский язык', 'Информатика', 'История Казахстана', 'Всё в одном'):
        assert text in landing
    for gone in ('₸', 'Ислам', 'Ахметбек', 'ent-photo-placeholder','buki', 'teacher-aigul.jpg', 'Айгуль', 'wa.me/77012562010', 'href="/russian/"', 'href="/math/"'):
        assert gone not in landing
    assert 'url=/' in (tmp_path/'math/index.html').read_text(encoding='utf-8')
    assert 'url=/' in (tmp_path/'russian/index.html').read_text(encoding='utf-8')
    test = (tmp_path/'probnik/index.html').read_text(encoding='utf-8')
    assert test.startswith('<!doctype html>') and '<meta charset="utf-8">' in test


def test_static_site_free_tools_and_seo(tmp_path, monkeypatch):
    import json, re
    from scripts.build_public import build
    monkeypatch.delenv('PUBLIC_CONTENT_URL', raising=False)
    build('https://cabinet.example.com', tmp_path)
    landing = (tmp_path/'index.html').read_text(encoding='utf-8')
    for text in ('id="free"', 'href="/trenazher/"', 'href="/kalkulyator/"', 'href="/zadacha-dnya/"', 'id="faq"',
                 'Частые вопросы', 'rel="canonical"', 'og:image', '/static/og.png', 'ent-wa-float'):
        assert text in landing
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', landing, re.S)
    types = {json.loads(b)['@type'] for b in blocks}
    assert {'EducationalOrganization', 'FAQPage'} <= types
    assert (tmp_path/'static/og.png').stat().st_size > 10000
    sitemap = (tmp_path/'sitemap.xml').read_text(encoding='utf-8')
    for page in ('/probnik/', '/zadacha-dnya/'):
        assert page in sitemap
    assert 'Sitemap:' in (tmp_path/'robots.txt').read_text(encoding='utf-8')
    task = (tmp_path/'zadacha-dnya/index.html').read_text(encoding='utf-8')
    assert task.count('class="task"') >= 15 and 'Ответ и решение' in task
    probnik = (tmp_path/'probnik/index.html').read_text(encoding='utf-8')
    assert 'Поделиться результатом' in probnik and '/trenazher/?s=' in probnik
    # Analytics: one shared script on the public pages and the goal hooks; never in the cabinet.
    assert (tmp_path/'static/metrika.js').is_file()
    for page in ('index.html', 'probnik/index.html', 'trenazher/index.html', 'kalkulyator/index.html', 'zadacha-dnya/index.html'):
        assert '/static/metrika.js' in (tmp_path/page).read_text(encoding='utf-8'), page
    assert "musGoal('probnik_finish')" in probnik and "musGoal('zadacha_answer')" in task
    # Subject pages for search: in the sitemap, with analytics, never with prices.
    assert '/predmety/matematika/' in sitemap and 'href="/predmety/"' in landing
    for slug in ('', 'matematika/', 'istoriya-kazakhstana/', 'gramotnost-chteniya/'):
        page = (tmp_path/'predmety'/slug/'index.html').read_text(encoding='utf-8')
        assert '/static/metrika.js' in page and '₸' not in page and 'rel="canonical"' in page


def test_cabinet_pages_have_no_analytics(client):
    assert 'metrika' not in client.get('/').text
