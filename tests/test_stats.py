"""First-party visit counter: POST /hit beacons and the admin page /admin/stats."""
import json
from datetime import timedelta
from sqlalchemy import select, func
import app.main as main
from app.models import PageHit
from conftest import login

SITE = main.SITE_URL
UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36'
DESKTOP_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def beacon(client, data, origin=SITE, ua=UA, ip='203.0.113.7', raw=None):
    headers = {'content-type': 'text/plain;charset=UTF-8', 'user-agent': ua, 'x-forwarded-for': f'{ip}, 10.0.0.1'}
    if origin:
        headers['origin'] = origin
    return client.post('/hit', content=raw if raw is not None else json.dumps(data), headers=headers)


def hits(db):
    db.expire_all()
    return db.scalars(select(PageHit).order_by(PageHit.id)).all()


def test_view_and_goal_are_stored(client, db):
    response = beacon(client, {'k': 'view', 'p': '/probnik/?utm=x#top', 'r': 'https://www.google.com'})
    assert response.status_code == 204 and response.content == b''
    assert response.headers['access-control-allow-origin'] == SITE
    assert 'set-cookie' not in response.headers
    assert beacon(client, {'k': 'goal', 'p': '/probnik/', 'g': 'probnik_finish'}, ua=DESKTOP_UA).status_code == 204
    view, goal = hits(db)
    assert (view.kind, view.path, view.goal, view.ref_host, view.device) == ('view', '/probnik/', None, 'google.com', 'mobile')
    assert (goal.kind, goal.goal, goal.ref_host, goal.device) == ('goal', 'probnik_finish', None, 'desktop')
    assert view.day == main.local_today()


def test_same_site_referrer_and_index_path_are_normalized(client, db):
    beacon(client, {'k': 'view', 'p': '/trenazher/index.html?s=log', 'r': SITE + '/probnik/'})
    beacon(client, {'k': 'view', 'p': '/', 'r': ''})
    first, second = hits(db)
    assert first.path == '/trenazher/' and first.ref_host is None
    assert second.ref_host is None


def test_invalid_hits_are_dropped_silently(client, db):
    bad = [
        {'k': 'goal', 'p': '/', 'g': 'buy_now'},
        {'k': 'goal', 'p': '/', 'g': ['whatsapp']},
        {'k': 'goal', 'p': '/'},
        {'k': 'click', 'p': '/'},
        {'k': 'view', 'p': 'https://evil.example/'},
        {'k': 'view', 'p': '//evil.example/'},
        {'k': 'view', 'p': '/a b'},
        {'k': 'view'},
        ['view'],
    ]
    for data in bad:
        assert beacon(client, data).status_code == 204
    for raw in (b'not json', b'\xff\xfe', b'[' * 1500 + b']' * 1500):
        assert beacon(client, None, raw=raw[:2000]).status_code == 204
    assert hits(db) == []


def test_bots_and_do_not_track_are_ignored(client, db):
    for ua in ('Googlebot/2.1 (+http://www.google.com/bot.html)', 'Mozilla/5.0 HeadlessChrome/131.0',
               'Mozilla/5.0 Chrome-Lighthouse', 'AhrefsSiteAudit crawler', 'Baiduspider', ''):
        assert beacon(client, {'k': 'view', 'p': '/'}, ua=ua).status_code == 204
    response = client.post('/hit', content=json.dumps({'k': 'view', 'p': '/'}), headers={'origin': SITE, 'user-agent': UA, 'dnt': '1'})
    assert response.status_code == 204
    assert hits(db) == []


def test_oversize_body_is_ignored(client, db):
    data = {'k': 'view', 'p': '/', 'r': 'https://example.com/' + 'x' * 3000}
    assert beacon(client, data).status_code == 204
    def chunks():
        yield json.dumps(data).encode()[:1500]
        yield json.dumps(data).encode()[1500:]
    response = client.post('/hit', content=chunks(), headers={'origin': SITE, 'user-agent': UA, 'content-type': 'text/plain'})
    assert response.status_code == 204
    assert hits(db) == []


def test_per_visitor_and_daily_caps(client, db, monkeypatch):
    monkeypatch.setattr(main, 'HITS_PER_VISITOR', 3)
    for _ in range(5):
        assert beacon(client, {'k': 'view', 'p': '/'}).status_code == 204
    assert len(hits(db)) == 3
    beacon(client, {'k': 'view', 'p': '/'}, ip='198.51.100.9')
    assert len(hits(db)) == 4
    monkeypatch.setattr(main, 'HITS_PER_DAY', 4)
    beacon(client, {'k': 'view', 'p': '/'}, ip='192.0.2.55')
    assert len(hits(db)) == 4


def test_cors_only_for_the_public_site(client, db, monkeypatch):
    monkeypatch.delenv('STATS_ALLOW_LOCAL', raising=False)
    for origin in ('https://evil.example', 'http://127.0.0.1:8000', 'null', None):
        response = beacon(client, {'k': 'view', 'p': '/'}, origin=origin)
        assert response.status_code == 204
        assert 'access-control-allow-origin' not in response.headers
    assert hits(db) == []
    preflight = client.options('/hit', headers={'origin': SITE, 'access-control-request-method': 'POST'})
    assert preflight.status_code == 204 and preflight.headers['access-control-allow-origin'] == SITE
    assert 'access-control-allow-origin' not in client.options('/hit', headers={'origin': 'https://evil.example'}).headers
    # The security headers stay on the beacon endpoint.
    assert beacon(client, {'k': 'view', 'p': '/'}).headers['x-content-type-options'] == 'nosniff'
    monkeypatch.setenv('STATS_ALLOW_LOCAL', '1')
    response = beacon(client, {'k': 'view', 'p': '/'}, origin='http://127.0.0.1:8131')
    assert response.headers['access-control-allow-origin'] == 'http://127.0.0.1:8131'
    assert 'access-control-allow-origin' not in beacon(client, {'k': 'view', 'p': '/'}, origin='http://127.0.0.1.evil.example').headers
    assert len(hits(db)) == 2


def test_visitor_hash_holds_no_ip_or_user_agent(client, db):
    ip = '203.0.113.77'
    beacon(client, {'k': 'view', 'p': '/'}, ip=ip)
    beacon(client, {'k': 'view', 'p': '/kalkulyator/'}, ip=ip)
    beacon(client, {'k': 'view', 'p': '/'}, ip='203.0.113.78')
    rows = hits(db)
    assert rows[0].visitor == rows[1].visitor != rows[2].visitor
    for row in rows:
        assert len(row.visitor) == 16 and int(row.visitor, 16) >= 0
        stored = ' '.join(str(getattr(row, c.name)) for c in PageHit.__table__.columns)
        assert ip not in stored and '203.0.113' not in stored and 'Android' not in stored and 'Mozilla' not in stored
    # The hash rotates daily.
    day = main.local_today()
    assert main.visitor_hash(day, ip, UA) != main.visitor_hash(day + timedelta(days=1), ip, UA)


def test_old_hits_are_pruned(client, db, monkeypatch):
    old = main.local_today() - timedelta(days=main.HIT_RETENTION_DAYS + 1)
    db.add(PageHit(day=old, kind='view', path='/', device='desktop', visitor='0' * 16)); db.commit()
    monkeypatch.setattr(main, 'HIT_CLEANUP_CHANCE', 1)
    beacon(client, {'k': 'view', 'p': '/'})
    assert [h.day for h in hits(db)] == [main.local_today()]


def test_stats_page_requires_admin(client, data):
    response = client.get('/admin/stats', follow_redirects=False)
    assert response.status_code == 303 and response.headers['location'] == '/login'
    login(client, 'alice')
    assert client.get('/admin/stats').status_code == 403


def test_stats_page_shows_numbers(client, db, data):
    today = main.local_today()
    rows = [('view', '/probnik/', None, 'google.com', 'mobile', 'a' * 16),
            ('view', '/probnik/', None, None, 'mobile', 'b' * 16),
            ('view', '/', None, 'instagram.com', 'desktop', 'c' * 16),
            ('goal', '/probnik/', 'probnik_finish', None, 'mobile', 'a' * 16),
            ('goal', '/', 'whatsapp', None, 'desktop', 'c' * 16)]
    for kind, path, goal, ref, device, visitor in rows:
        db.add(PageHit(day=today, kind=kind, path=path, goal=goal, ref_host=ref, device=device, visitor=visitor))
    db.add(PageHit(day=today - timedelta(days=40), kind='view', path='/old-page/', device='mobile', visitor='d' * 16))
    db.commit()
    login(client, 'admin')
    page = client.get('/admin/stats')
    assert page.status_code == 200, page.text
    text = page.text
    assert 'Статистика сайта' in text and '/probnik/' in text and 'google.com' in text and 'instagram.com' in text
    assert '/old-page/' not in text  # outside the default 30 days
    assert '<strong>3</strong>' in text  # views and visitors this period
    assert '67 %' in text  # two of three views from phones
    assert 'Пробник: завершили / открыли' in text and '1 / 2' in text and '50 %' in text
    assert 'WhatsApp: нажали / все посетители' in text and '1 / 3' in text and '33 %' in text
    assert today.strftime('%d.%m') in text
    assert '/old-page/' in client.get('/admin/stats?days=90').text
    assert client.get('/admin/stats?days=5').status_code == 200  # unknown period falls back to 30 days
    # The admin sidebar links to it; the public landing page does not.
    assert 'href="/admin/stats"' in client.get('/dashboard').text
    assert '/admin/stats' not in client.get('/').text
