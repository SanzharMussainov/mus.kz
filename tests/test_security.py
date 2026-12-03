"""Regression tests for the December 2026 security review."""
from datetime import timedelta
from fastapi.testclient import TestClient
from sqlalchemy import select, func
import app.main as main
from app.db import now
from app.models import Lead, LoginFailure
from conftest import login, token


def test_api_schema_is_not_public(client):
    for path in ('/openapi.json', '/docs', '/redoc'):
        assert client.get(path).status_code == 404


def test_security_headers_include_hsts(client):
    headers = client.get('/login').headers
    assert headers['strict-transport-security'].startswith('max-age=')
    assert headers['x-frame-options'] == 'DENY'
    assert "frame-ancestors 'none'" in headers['content-security-policy']
    assert headers['x-content-type-options'] == 'nosniff'
    assert 'camera=()' in headers['permissions-policy']


def test_session_cookie_is_httponly_and_samesite(client):
    cookie = client.get('/login').headers['set-cookie'].lower()
    assert 'httponly' in cookie and 'samesite=lax' in cookie


def test_unknown_email_still_runs_password_check(client, data, monkeypatch):
    checked = []
    real = main.verify
    monkeypatch.setattr(main, 'verify', lambda password, hashed: checked.append(hashed) or real(password, hashed))
    csrf = token(client)
    response = client.post('/login', data={'csrf': csrf, 'email': 'nobody@example.test', 'password': 'Wrong-password-1'})
    assert response.status_code == 400
    assert checked == [main.DUMMY_HASH]


def test_old_login_failures_are_pruned(client, db, data):
    db.add(LoginFailure(key='old', created_at=now() - timedelta(days=2))); db.commit()
    client.post('/login', data={'csrf': token(client), 'email': 'alice@example.test', 'password': 'Wrong-password-1'})
    assert db.scalar(select(func.count()).select_from(LoginFailure).where(LoginFailure.key == 'old')) == 0
    assert db.scalar(select(func.count()).select_from(LoginFailure)) == 1


def test_chunked_body_over_limit_is_rejected(client, monkeypatch):
    monkeypatch.setattr(main, 'MAX_BODY', 64 * 1024)
    def chunks():
        for _ in range(10):
            yield b'a=' + b'x' * 16 * 1024 + b'&'
    response = client.post('/login', content=chunks(), headers={'content-type': 'application/x-www-form-urlencoded'})
    assert response.status_code == 413


def test_invalid_content_length_is_rejected(client):
    response = client.post('/login', content=b'a=b', headers={'content-type': 'application/x-www-form-urlencoded', 'content-length': 'abc'})
    assert response.status_code == 400


def test_lead_flood_is_capped_even_with_fresh_sessions(client, db, data):
    for i in range(main.LEADS_PER_HOUR):
        db.add(Lead(name=f'spam{i}', contact='x'))
    db.commit()
    fresh = TestClient(main.app)
    response = fresh.post('/apply', data={'csrf': token(fresh), 'name': 'Родитель', 'contact': 'parent@example.test'})
    assert response.status_code == 400
    assert db.scalar(select(func.count()).select_from(Lead)) == main.LEADS_PER_HOUR


def test_student_cannot_reach_teacher_actions(client, data):
    login(client, 'alice')
    for path in ('/admin/students', f'/admin/students/{data["bob"].id}', '/messages', '/admin/settings'):
        assert client.get(path).status_code == 403
    csrf = token(client, '/profile')
    posts = {
        '/billing/payment': {'user_id': data['alice'].id, 'minutes': 600, 'amount': 0, 'reason': 'x'},
        '/admin/students/new': {'name': 'x'},
        f'/groups/{data["g2"].id}/members': {'students': data['alice'].id},
        '/admin/publish-public': {},
    }
    for path, values in posts.items():
        assert client.post(path, data=dict(values, csrf=csrf)).status_code == 403


def test_student_cannot_read_other_student_data(client, db, data):
    from app.models import Meeting
    m = Meeting(title='bob lesson', group_id=data['g2'].id, starts_at=now() + timedelta(days=1), duration=60, material='SECRET-MATERIAL')
    db.add(m); db.commit()
    login(client, 'alice')
    assert client.get(f'/meetings/{m.id}').status_code == 403
    assert client.get(f'/reports?student={data["bob"].id}').status_code == 403
    page = client.get(f'/billing?student={data["bob"].id}').text
    assert 'bob' not in page and 'alice' in page


def test_user_text_is_escaped(client, db, data):
    data['alice'].name = '<script>alert(1)</script><img src=x onerror=alert(1)>'
    db.commit()
    login(client, 'admin')
    for path in ('/admin/students', '/admin/memberships', '/billing', '/reports'):
        text = client.get(path).text
        assert '<script>alert(1)' not in text and '<img src=x' not in text


def test_every_state_change_requires_csrf(client, data):
    login(client, 'admin')
    alice, g1 = data['alice'].id, data['g1'].id
    for path in ('/logout', '/admin/students/new', f'/admin/students/{alice}/delete', f'/admin/students/{alice}/restore',
                 f'/groups/{g1}/members', f'/groups/{g1}/members/{alice}/remove', '/meetings/1/topics', '/meetings/1/register',
                 '/meetings/1/confirm', '/meetings/1/paid/1', '/billing/payment', '/billing/refund/1', f'/billing/request/{alice}',
                 '/profile', '/admin/publish-public', '/apply', '/login'):
        assert client.post(path, data={'x': '1'}).status_code == 403, path


def test_static_mounts_block_path_traversal(client):
    for path in ('/static/../app/main.py', '/static/%2e%2e/main.py', '/static/..%2fmain.py', '/static/%2e%2e%2f%2e%2e%2f.env'):
        response = client.get(path)
        assert response.status_code == 404 and 'SECRET_KEY' not in response.text
