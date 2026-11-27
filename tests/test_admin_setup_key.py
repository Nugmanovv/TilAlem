import re
import secrets

import pytest
from fastapi.testclient import TestClient

from app import db as database
from app.main import app


@pytest.fixture
def render_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', tmp_path / 'setup.db')
    monkeypatch.setenv('RENDER', 'true')
    monkeypatch.delenv('TILALEM_ADMIN_SETUP_KEY', raising=False)


def owner_form(html):
    return {
        'csrf': re.search(r'name="csrf" value="([^"]+)"', html).group(1),
        'name': 'Сайт иесі',
        'username': 'owner',
        'email': 'owner@example.test',
        'password': secrets.token_urlsafe(24),
    }


@pytest.mark.parametrize('configured_key', [None, '', 'short'])
def test_render_requires_configured_key_even_for_loopback(render_database, monkeypatch, configured_key):
    if configured_key is not None:
        monkeypatch.setenv('TILALEM_ADMIN_SETUP_KEY', configured_key)
    with TestClient(app, client=('127.0.0.1', 12345)) as client:
        page = client.get('/auth?mode=setup').text
        assert 'action="/setup"' not in page
        form = owner_form(page)
        form['setup_key'] = configured_key or ''
        assert client.post('/setup', data=form).status_code == 403


def test_render_owner_key_creates_only_first_admin(render_database, monkeypatch):
    key = secrets.token_urlsafe(32)
    monkeypatch.setenv('TILALEM_ADMIN_SETUP_KEY', key)
    with TestClient(app, client=('203.0.113.10', 12345)) as client:
        page = client.get('/auth?mode=setup').text
        assert 'type="password" name="setup_key"' in page and key not in page
        assert 'name="setup_key"' not in client.get('/auth?mode=register').text
        form = owner_form(page)
        assert client.post('/setup', data=form).status_code == 403
        wrong = secrets.token_urlsafe(32)
        denied = client.post('/setup', data={**form, 'setup_key': wrong})
        assert denied.status_code == 403 and wrong not in denied.text and key not in denied.text
        form['setup_key'] = key
        assert client.post('/setup', data={**form, 'csrf': ''}).status_code == 403
        created = client.post('/setup', data=form, follow_redirects=False)
        assert created.status_code == 303 and created.headers['location'] == '/admin'
        assert client.get('/admin').status_code == 200
        assert 'action="/setup"' not in client.get('/auth?mode=setup').text
        second = owner_form(client.get('/admin').text)
        second.update(username='second', email='second@example.test', setup_key=key)
        assert client.post('/setup', data=second).status_code == 403
    with database.db() as c:
        assert c.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0] == 1
