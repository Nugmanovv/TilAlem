import json
import re
import sqlite3
import pytest
from fastapi.testclient import TestClient
from app import db as database
from app.main import app
from app.security import hash_password, verify_password

@pytest.fixture
def client(tmp_path, monkeypatch):
    from app import mail_settings
    monkeypatch.setattr(mail_settings, 'SETTINGS_PATH', tmp_path/'mail-settings.json')
    monkeypatch.setattr(database, 'DB_PATH', tmp_path/'test.db')
    monkeypatch.delenv('SMTP_HOST', raising=False)
    monkeypatch.delenv('SMTP_FROM', raising=False)
    with TestClient(app, client=('127.0.0.1',50000)) as c:
        yield c

def csrf(client, page='/login'):
    text = client.get(page).text
    return re.search(r'name="csrf" value="([^"]+)"', text).group(1)

def student(client, email='aida@example.test'):
    token = csrf(client,'/register')
    return client.post('/register',data={'name':'Айда','username':email.split('@')[0].lower(),'email':email,'password':'TestPass123!','csrf':token},follow_redirects=False)

def admin_login(client):
    with database.db() as c:
        c.execute("INSERT OR IGNORE INTO users(name,email,password_hash,role,username) VALUES(?,?,?,'admin',?)",('Әкімші','admin@example.test',hash_password('AdminPass123!'),'site_admin'))
    token = csrf(client)
    return client.post('/login',data={'email':'admin@example.test','password':'AdminPass123!','csrf':token},follow_redirects=False)

def purchase(client, course_id=1):
    token=csrf(client,'/dashboard')
    client.post(f'/courses/{course_id}/order',data={'csrf':token})
    with database.db() as c:
        oid=c.execute("SELECT id FROM orders WHERE course_id=? AND status='new'",(course_id,)).fetchone()[0]
    manager=TestClient(app)
    admin_login(manager)
    admin_token=csrf(manager,'/admin')
    assert manager.post(f'/admin/orders/{oid}/confirm',data={'csrf':admin_token},follow_redirects=False).status_code==303
    manager.close()

def test_public_pages_and_search(client):
    for path in ['/','/courses','/courses/1','/register','/login','/about','/static/style.css']:
        assert client.get(path).status_code == 200
    assert 'Курс табылмады' in client.get('/courses?q=zzzzzz').text
    assert 'Merhaba.' in client.get('/courses?language=Түрік').text
    assert client.get('/courses/999').status_code == 404

def test_registration_persists_hashed_password_and_rotation(client):
    old = csrf(client)
    previous_cookie = client.cookies.get('tilalem_session')
    assert student(client).status_code == 303
    assert client.cookies.get('tilalem_session') != previous_cookie
    with database.db() as c:
        user = c.execute('SELECT * FROM users').fetchone()
        assert user['email'] == 'aida@example.test'
        assert user['role'] == 'student'
        assert user['password_hash'] != 'TestPass123!'
        assert verify_password('TestPass123!',user['password_hash'])
    assert client.post('/logout',data={'csrf':old}).status_code == 403

def test_duplicate_email_and_invalid_registration(client):
    student(client)
    assert student(client,'AIDA@example.test').status_code == 400
    token = csrf(client,'/register')
    assert client.post('/register',data={'name':'A','username':'bad','email':'bad','password':'123','csrf':token}).status_code == 400
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 1

def test_access_and_csrf(client):
    assert client.get('/dashboard').status_code == 401
    assert client.get('/admin').status_code == 401
    assert client.post('/courses/1/enroll',data={}).status_code == 403
    student(client)
    for path in ['/admin','/admin/users','/admin/courses/1']:
        assert client.get(path).status_code == 403
    assert client.get('/lessons/1').status_code == 403
    token = csrf(client,'/dashboard')
    assert client.post('/admin/courses/1',data={'csrf':token,'title':'Test','language':'Test','level':'A1','description':'Long description','price':1,'weeks':1}).status_code == 403

def test_enrollment_idempotence_and_quiz_persistence(client):
    student(client)
    token = csrf(client,'/dashboard')
    for _ in range(2):
        assert client.post('/courses/1/enroll',data={'csrf':token},follow_redirects=False).status_code == 303
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0] == 0
    assert client.get('/lessons/1').status_code == 403
    purchase(client)
    assert client.get('/lessons/1').status_code == 200
    quiz = client.get('/lessons/1/quiz')
    assert quiz.status_code == 200
    with database.db() as c:
        questions = c.execute('SELECT * FROM questions WHERE lesson_id=1').fetchall()
        assert c.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0] == 1
    data = {'csrf':token, **{'q_'+str(q['id']):str(q['answer']) for q in questions}}
    result = client.post('/lessons/1/quiz',data=data)
    assert result.status_code == 200 and '100%' in result.text
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM completions').fetchone()[0] == 1
        assert c.execute('SELECT score FROM attempts').fetchone()[0] == len(questions)
    # A later low score is retained without revoking completion.
    wrong = {'csrf':token, **{'q_'+str(q['id']):str((q['answer']+1)%4) for q in questions}}
    assert '0%' in client.post('/lessons/1/quiz',data=wrong).text
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM attempts').fetchone()[0] == 2
        assert c.execute('SELECT COUNT(*) FROM completions').fetchone()[0] == 1
    assert client.post('/lessons/1/quiz',data={'csrf':token}).status_code == 400

def test_quiz_answers_not_disclosed_on_form(client):
    student(client)
    token = csrf(client,'/dashboard')
    purchase(client)
    page = client.get('/lessons/1/quiz').text
    assert 'таңертең айтылатын сәлемдесу' not in page
    assert 'name="q_' in page

def test_admin_content_and_archiving(client):
    assert admin_login(client).status_code == 303
    for path in ['/admin','/admin/users','/admin/courses/1','/admin/courses/0']:
        assert client.get(path).status_code == 200
    token = csrf(client,'/admin')
    data = {'csrf':token,'title':'Француз тілі','language':'Француз','level':'A1','description':'Француз тіліне арналған бастапқы курс.','price':20000,'weeks':6,'active':1}
    created = client.post('/admin/courses/0',data=data,follow_redirects=False)
    assert created.status_code == 303
    cid = int(re.search(r'edit=(\d+)',created.headers['location']).group(1))
    assert client.get(f'/courses/{cid}').status_code == 200
    assert client.post(f'/admin/courses/{cid}/lessons',data={'csrf':token,'title':'Bonjour','content':'Bonjour — Сәлем. Merci — Рақмет.'},follow_redirects=False).status_code == 303
    with database.db() as c:
        lid = c.execute('SELECT id FROM lessons WHERE course_id=?',(cid,)).fetchone()[0]
    assert client.post(f'/admin/lessons/{lid}/questions',data={'csrf':token,'prompt':'Bonjour нені білдіреді?','option0':'Сәлем','option1':'Жоқ','option2':'Иә','option3':'Рақмет','answer':0,'explanation':'Bonjour — сәлемдесу сөзі.'},follow_redirects=False).status_code == 303
    data['price'] = -1
    assert client.post(f'/admin/courses/{cid}',data=data).status_code == 400
    data.update(price=21000,active=0)
    assert client.post(f'/admin/courses/{cid}',data=data,follow_redirects=False).status_code == 303
    assert client.get(f'/courses/{cid}').status_code == 404

def test_logout_login_and_rate_limit(client):
    student(client)
    token = csrf(client,'/dashboard')
    assert client.post('/logout',data={'csrf':token},follow_redirects=False).status_code == 303
    assert client.get('/dashboard').status_code == 401
    token = csrf(client)
    for _ in range(10):
        assert client.post('/login',data={'csrf':token,'email':'aida@example.test','password':'WrongPass'}).status_code == 400
    assert client.post('/login',data={'csrf':token,'email':'aida@example.test','password':'TestPass123!'}).status_code == 429

def test_cookie_and_html_escaping(client):
    response = client.get('/auth')
    assert 'HttpOnly' in response.headers.get('set-cookie','')
    assert response.headers['X-Frame-Options'] == 'DENY'
    token = csrf(client,'/register')
    client.post('/register',data={'csrf':token,'username':'safe_user','name':'<script>alert(1)</script>','email':'safe@example.test','password':'SafePass123!'})
    page = client.get('/dashboard').text
    assert '<script>alert(1)</script>' not in page
    assert '&lt;script&gt;' in page

def test_database_constraints(client):
    with database.db() as c:
        with pytest.raises(sqlite3.IntegrityError):
            c.execute('INSERT INTO enrollments VALUES(999,1,1,CURRENT_TIMESTAMP)')
        with pytest.raises(sqlite3.IntegrityError):
            c.execute('UPDATE courses SET price=-1 WHERE id=1')

def test_owner_setup_is_one_time_and_username_login(client):
    token=csrf(client,'/auth?mode=setup')
    data={'csrf':token,'name':'Сайт иесі','username':'owner_01','email':'owner@example.test','password':'OwnerPass123!'}
    response=client.post('/setup',data=data,follow_redirects=False)
    assert response.status_code==303 and response.headers['location']=='/admin'
    assert client.get('/admin').status_code==200
    token=csrf(client,'/admin')
    data.update(csrf=token,username='second_owner',email='second@example.test')
    assert client.post('/setup',data=data).status_code==403
    client.post('/logout',data={'csrf':token})
    token=csrf(client,'/auth')
    assert client.post('/login',data={'csrf':token,'login':'OWNER_01','password':'OwnerPass123!'},follow_redirects=False).status_code==303
    with database.db() as c:
        assert c.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0]==1

def test_registration_cannot_choose_admin_role(client):
    token=csrf(client,'/auth?mode=register')
    assert client.post('/register',data={'csrf':token,'name':'Студент','username':'normal_user','email':'normal@example.test','password':'NormalPass123!','role':'admin'},follow_redirects=False).status_code==303
    with database.db() as c:
        assert c.execute('SELECT role FROM users WHERE username=?',('normal_user',)).fetchone()[0]=='student'
    assert client.post('/setup',data={'csrf':csrf(client,'/dashboard'),'name':'Сайт иесі','username':'owner_02','email':'owner2@example.test','password':'OwnerPass123!'},follow_redirects=False).status_code==303
    # An initial admin requires the local host; normal registration never grants it.

def test_purchase_snapshot_authorization_and_confirmation(client):
    student(client)
    token=csrf(client,'/dashboard')
    for _ in range(2):
        client.post('/courses/1/order',data={'csrf':token,'price':1,'user_id':999})
    with database.db() as c:
        order=c.execute('SELECT * FROM orders').fetchone()
        oid=order['id']
        assert order['price_at_order']==14900 and order['status']=='new'
        assert c.execute('SELECT COUNT(*) FROM orders').fetchone()[0]==1
        assert c.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0]==0
    assert client.post(f'/admin/orders/{oid}/confirm',data={'csrf':token}).status_code==403
    assert client.get('/dashboard?lesson=1').status_code==403
    manager=TestClient(app)
    admin_login(manager)
    admin_token=csrf(manager,'/admin')
    with database.db() as c:
        c.execute('UPDATE courses SET price=22000 WHERE id=1')
    for _ in range(2):
        assert manager.post(f'/admin/orders/{oid}/confirm',data={'csrf':admin_token},follow_redirects=False).status_code==303
    assert client.get('/dashboard?lesson=1').status_code==200
    with database.db() as c:
        assert c.execute('SELECT price_at_enrollment FROM enrollments').fetchone()[0]==14900
        assert c.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0]==1
    manager.close()

def test_cancelled_order_can_be_reordered_and_remains_private(client):
    student(client)
    token=csrf(client,'/dashboard')
    client.post('/courses/1/order',data={'csrf':token})
    manager=TestClient(app)
    admin_login(manager)
    admin_token=csrf(manager,'/admin')
    with database.db() as c:
        oid=c.execute('SELECT id FROM orders').fetchone()[0]
    assert manager.post(f'/admin/orders/{oid}/cancel',data={'csrf':admin_token},follow_redirects=False).status_code==303
    assert manager.post(f'/admin/orders/{oid}/confirm',data={'csrf':admin_token}).status_code==400
    client.post('/courses/1/order',data={'csrf':token})
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM orders').fetchone()[0]==2
    another=TestClient(app)
    student(another,'other@example.test')
    assert 'Ағылшын тіліне алғашқы қадам' not in another.get('/dashboard').text
    assert another.get('/dashboard?lesson=1').status_code==403
    another.close()
    manager.close()

def test_admin_source_view_is_escaped_and_whitelisted(client):
    student(client)
    assert client.get('/admin?tab=code').status_code==403
    manager=TestClient(app)
    admin_login(manager)
    response=manager.get('/admin?tab=code&file=app/static/carousel.js')
    assert response.status_code==200
    assert 'function show(' in response.text
    assert manager.get('/admin?tab=code&file=../../work/preview.db').status_code==404
    assert '&lt;!doctype html&gt;' in manager.get('/admin?tab=code&file=app/templates/base.html').text
    manager.close()

def test_csrf_unicode_and_six_main_pages(client):
    assert client.post('/logout',data={'csrf':'қате'}).status_code==403
    assert 'data-carousel' in client.get('/').text
    assert client.get('/static/carousel.js').status_code==200
    assert client.get('/register',follow_redirects=False).status_code==303
    assert client.get('/about',follow_redirects=False).status_code==303
    assert client.get('/docs').status_code==200

def test_legacy_users_survive_schema_migration(tmp_path, monkeypatch):
    path=tmp_path/'legacy.db'
    monkeypatch.setattr(database,'DB_PATH',path)
    with sqlite3.connect(path) as c:
        c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,password_hash TEXT NOT NULL,role TEXT NOT NULL DEFAULT \'student\',created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
        c.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',('Ескі қолданушы','legacy@example.test',hash_password('LegacyPass123!')))
    database.init_db()
    database.init_db()
    with database.db() as c:
        user=c.execute('SELECT * FROM users').fetchone()
        assert user['username']=='legacy@example.test' and user['name']=='Ескі қолданушы'
        assert verify_password('LegacyPass123!',user['password_hash'])
        assert c.execute('SELECT COUNT(*) FROM courses').fetchone()[0]==3

def test_remote_client_cannot_bootstrap_admin(client):
    remote=TestClient(app,client=('203.0.113.10',12345))
    token=csrf(remote,'/auth?mode=setup')
    response=remote.post('/setup',data={'csrf':token,'name':'Қонақ','username':'remote_owner','email':'remote@example.test','password':'RemotePass123!'})
    assert response.status_code==403
    with database.db() as c:
        assert c.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0]==0
    remote.close()


def reset_link_for_student(client):
    student(client)
    with database.db() as c:
        uid = c.execute("SELECT id FROM users WHERE email='aida@example.test'").fetchone()[0]
    manager = TestClient(app)
    admin_login(manager)
    response = manager.post(f'/admin/users/{uid}/reset-link', data={'csrf': csrf(manager, '/admin?tab=users')})
    assert response.status_code == 200
    raw = re.search(r'token=([A-Za-z0-9_-]+)', response.text).group(1)
    manager.close()
    return raw, uid


def test_recovery_requests_are_private_and_visible_to_admin(client):
    student(client)
    token = csrf(client, '/forgot-password')
    known = client.post('/forgot-password', data={'csrf': token, 'email': 'AIDA@example.test'})
    unknown = client.post('/forgot-password', data={'csrf': token, 'email': 'missing@example.test'})
    assert known.status_code == unknown.status_code == 200
    assert known.text == unknown.text
    assert '/reset-password?token=' not in known.text
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM recovery_requests').fetchone()[0] == 1
        assert c.execute('SELECT COUNT(*) FROM password_resets').fetchone()[0] == 0
    admin_login(client)
    assert 'Сұрау түсті:' in client.get('/admin?tab=users').text


def test_reset_changes_password_once_and_invalidates_sessions(client):
    raw, uid = reset_link_for_student(client)
    from app.security import token_hash
    with database.db() as c:
        row = c.execute('SELECT * FROM password_resets').fetchone()
        assert row['token_hash'] == token_hash(raw) and row['token_hash'] != raw
    recovery = TestClient(app)
    page = '/reset-password?token=' + raw
    assert recovery.get(page).headers['referrer-policy'] == 'no-referrer'
    token = csrf(recovery, page)
    response = recovery.post('/reset-password', data={'csrf': token, 'token': raw, 'password': 'ChangedPass123!', 'password_confirm': 'ChangedPass123!'}, follow_redirects=False)
    assert response.status_code == 303 and response.headers['location'] == '/auth?reset=done'
    assert client.get('/dashboard').status_code == 401
    assert recovery.get('/dashboard').status_code == 401
    assert recovery.get(page).status_code == 400
    with database.db() as c:
        user = c.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
        assert verify_password('ChangedPass123!', user['password_hash'])
        assert not verify_password('TestPass123!', user['password_hash'])
        assert c.execute('SELECT COUNT(*) FROM password_resets WHERE user_id=?', (uid,)).fetchone()[0] == 0
    token = csrf(recovery)
    assert recovery.post('/login', data={'csrf': token, 'login': 'aida', 'password': 'ChangedPass123!'}, follow_redirects=False).status_code == 303
    assert recovery.post('/reset-password', data={'csrf': csrf(recovery, '/dashboard'), 'token': raw, 'password': 'AnotherPass123!', 'password_confirm': 'AnotherPass123!'}).status_code == 400
    recovery.close()


def test_invalid_expired_and_superseded_reset_links(client):
    from app.recovery import issue_reset
    first, uid = reset_link_for_student(client)
    with database.db() as c:
        second = issue_reset(c, uid)
    assert client.get('/reset-password?token=' + first).status_code == 400
    assert client.get('/reset-password?token=' + second).status_code == 200
    with database.db() as c:
        c.execute('UPDATE password_resets SET expires=0')
    for raw in (second, 'not-a-valid-token', ''):
        assert client.get('/reset-password?token=' + raw).status_code == 400


def test_reset_validation_does_not_consume_link_and_requires_csrf(client):
    raw, uid = reset_link_for_student(client)
    page = '/reset-password?token=' + raw
    assert client.post('/reset-password', data={'token': raw, 'password': 'ValidPass123!', 'password_confirm': 'ValidPass123!'}).status_code == 403
    for password, confirm in [('short', 'short'), ('x'*129, 'x'*129), ('ValidPass123!', 'DifferentPass123!')]:
        response = client.post('/reset-password', data={'csrf': csrf(client, page), 'token': raw, 'password': password, 'password_confirm': confirm})
        assert response.status_code == 400
        assert client.get(page).status_code == 200
    with database.db() as c:
        assert verify_password('TestPass123!', c.execute('SELECT password_hash FROM users WHERE id=?', (uid,)).fetchone()[0])


def test_only_admin_can_issue_student_reset_links(client):
    assert client.post('/admin/users/1/reset-link', data={'csrf': csrf(client)}).status_code == 401
    student(client)
    assert client.post('/admin/users/1/reset-link', data={'csrf': csrf(client, '/dashboard')}).status_code == 403
    admin_login(client)
    with database.db() as c:
        admin_id = c.execute("SELECT id FROM users WHERE role='admin'").fetchone()[0]
    assert client.post(f'/admin/users/{admin_id}/reset-link', data={'csrf': csrf(client, '/admin')}).status_code == 404


def test_recovery_rate_limit_and_input_validation(client):
    assert client.post('/forgot-password', data={'email': 'aida@example.test'}).status_code == 403
    token = csrf(client, '/forgot-password')
    assert client.post('/forgot-password', data={'csrf': token, 'email': 'bad'}).status_code == 400
    for _ in range(5):
        assert client.post('/forgot-password', data={'csrf': token, 'email': 'missing@example.test'}).status_code == 200
    assert client.post('/forgot-password', data={'csrf': token, 'email': 'another@example.test'}).status_code == 429


def test_configured_mail_delivers_only_to_registered_address(client, monkeypatch):
    import app.main as main
    delivered = []
    monkeypatch.setenv('SMTP_HOST', 'smtp.example.test')
    monkeypatch.setenv('SMTP_FROM', 'noreply@example.test')
    monkeypatch.setattr(main, 'deliver_reset', lambda email, raw, uid: delivered.append((email, raw, uid)))
    student(client)
    token = csrf(client, '/forgot-password')
    client.post('/forgot-password', data={'csrf': token, 'email': 'aida@example.test'}, headers={'host': 'malicious.example'})
    client.post('/forgot-password', data={'csrf': token, 'email': 'missing@example.test'})
    assert len(delivered) == 1 and delivered[0][0] == 'aida@example.test'
    from app.recovery import reset_url
    assert reset_url(delivered[0][1]).startswith('http://127.0.0.1:8000/reset-password?token=')
    assert client.get('/reset-password?token=' + delivered[0][1]).status_code == 200


@pytest.mark.parametrize('use_ssl', [False, True])
def test_smtp_reset_message_uses_encrypted_transport(monkeypatch, use_ssl):
    from app import recovery
    events = []
    class FakeSMTP:
        def __init__(self, host, port, **options):
            assert host == 'smtp.example.test' and port == (465 if use_ssl else 587)
            assert options['timeout'] == 10
            assert ('context' in options) == use_ssl
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def starttls(self, **options):
            assert options.get('context') is not None
            events.append('tls')
        def login(self, username, password):
            assert username == 'mail-demo' and password == 'test-only-mail-secret'
            events.append('login')
        def send_message(self, message):
            assert message['To'] == 'aida@example.test'
            assert message['From'] == 'noreply@example.test'
            assert 'http://127.0.0.1:8000/reset-password?token=test-only-reset-token' in message.get_content()
            events.append('sent')
    for name, value in {'SMTP_HOST':'smtp.example.test', 'SMTP_FROM':'noreply@example.test', 'SMTP_USER':'mail-demo', 'SMTP_PASSWORD':'test-only-mail-secret', 'SMTP_SSL':str(int(use_ssl))}.items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv('SMTP_PORT', raising=False)
    monkeypatch.delenv('TILALEM_BASE_URL', raising=False)
    monkeypatch.setattr(recovery.smtplib, 'SMTP_SSL' if use_ssl else 'SMTP', FakeSMTP)
    recovery.deliver_reset('aida@example.test', 'test-only-reset-token', 1)
    assert events == (['login','sent'] if use_ssl else ['tls','login','sent'])


def test_smtp_failure_keeps_admin_recovery_request(client, monkeypatch, caplog):
    from app import recovery
    def unavailable(*args, **kwargs):
        raise OSError('mail service unavailable')
    monkeypatch.setenv('SMTP_HOST', 'smtp.example.test')
    monkeypatch.setenv('SMTP_FROM', 'noreply@example.test')
    monkeypatch.setenv('SMTP_SSL', '0')
    monkeypatch.setattr(recovery.smtplib, 'SMTP', unavailable)
    student(client)
    response = client.post('/forgot-password', data={'csrf':csrf(client, '/forgot-password'), 'email':'aida@example.test'})
    assert response.status_code == 200
    assert '/reset-password?token=' not in response.text
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM recovery_requests').fetchone()[0] == 1
    assert 'email delivery failed' in caplog.text
    assert 'aida@example.test' not in caplog.text


def test_unknown_route_has_a_site_page(client):
    response = client.get('/missing-page')
    assert response.status_code == 404
    assert 'text/html' in response.headers['content-type']
    assert 'Бет табылмады' in response.text


def test_change_password_requires_current_password_and_rotates_sessions(client):
    from app.recovery import issue_reset
    student(client)
    with database.db() as c:
        uid=c.execute("SELECT id FROM users WHERE email='aida@example.test'").fetchone()[0]
        raw=issue_reset(c,uid)
    other = TestClient(app)
    assert other.post('/login',data={'csrf':csrf(other),'login':'aida','password':'TestPass123!'},follow_redirects=False).status_code==303
    token = csrf(client,'/change-password')
    assert client.post('/change-password',data={'password':'UpdatedPass123!'}).status_code==403
    assert client.post('/change-password',data={'csrf':token,'current_password':'wrong','password':'UpdatedPass123!','password_confirm':'UpdatedPass123!'}).status_code==400
    assert client.post('/change-password',data={'csrf':token,'current_password':'TestPass123!','password':'short','password_confirm':'different'}).status_code==400
    result = client.post('/change-password',data={'csrf':token,'current_password':'TestPass123!','password':'UpdatedPass123!','password_confirm':'UpdatedPass123!'},follow_redirects=False)
    assert result.status_code==303
    assert client.get('/dashboard').status_code==200
    assert other.get('/dashboard').status_code==401
    assert client.get('/reset-password?token='+raw).status_code==400
    with database.db() as c:
        assert verify_password('UpdatedPass123!',c.execute('SELECT password_hash FROM users WHERE id=?',(uid,)).fetchone()[0])
    other.close()


def test_change_password_requires_login(client):
    assert client.get('/change-password').status_code==401
    assert client.post('/change-password',data={'csrf':csrf(client),'current_password':'anything'}).status_code==401


def test_local_mail_settings_are_encrypted_and_loaded(monkeypatch,tmp_path):
    import os
    from app import mail_settings
    if os.name!='nt': pytest.skip('Windows protected storage')
    monkeypatch.delenv('SMTP_HOST',raising=False)
    monkeypatch.delenv('SMTP_FROM',raising=False)
    target=tmp_path/'mail-settings.json'
    monkeypatch.setattr(mail_settings,'SETTINGS_PATH',target)
    assert mail_settings.smtp_settings() is None
    mail_settings.save_gmail('sender@example.test','fake-test-secret')
    assert 'fake-test-secret' not in target.read_text()
    settings=mail_settings.smtp_settings()
    assert settings['password']=='fake-test-secret'
    assert settings['host']=='smtp.gmail.com' and settings['ssl'] is True


def api_headers(client):
    return {'X-CSRF-Token':client.get('/api/session').json()['csrf']}


API_COURSE = {'title':'Француз тіліне алғашқы қадам', 'language':'Француз', 'level':'A1',
              'description':'Француз тілін үйренуге арналған бастапқы курс.', 'price':15000, 'weeks':6, 'active':True}


def test_swagger_schema_and_local_assets(client):
    docs=client.get('/docs')
    assert docs.status_code==200 and '/static/vendor/swagger/swagger-ui-bundle.js' in docs.text
    assert 'https://cdn.' not in docs.text and 'https://unpkg.' not in docs.text
    for asset in ('swagger-ui-bundle.js','swagger-ui.css'):
        assert client.get('/static/vendor/swagger/'+asset).status_code==200
    paths=client.get('/openapi.json').json()['paths']
    assert all(path.startswith('/api/') for path in paths)
    assert set(paths['/api/courses/{course_id}'])=={'get','put','patch','delete'}
    assert 'post' in paths['/api/courses']
    assert 'password_hash' not in client.get('/api/session').text


def test_api_crud_is_persisted_and_matches_the_site(client):
    admin_login(client)
    created=client.post('/api/courses',json=API_COURSE,headers=api_headers(client))
    assert created.status_code==201
    course=created.json()
    course_id=course['id']
    assert course['active'] is True
    assert API_COURSE['title'] in client.get(f'/courses/{course_id}').text
    changed=client.patch(f'/api/courses/{course_id}',json={'price':17900},headers=api_headers(client))
    assert changed.status_code==200 and changed.json()['price']==17900
    assert changed.json()['title']==API_COURSE['title'] and changed.json()['weeks']==6
    replacement={**API_COURSE,'title':'Француз тілі A2 курсы','level':'A2','weeks':10}
    updated=client.put(f'/api/courses/{course_id}',json=replacement,headers=api_headers(client))
    assert updated.status_code==200 and updated.json()['price']==15000 and updated.json()['weeks']==10
    assert client.get(f'/api/courses/{course_id}').json()['title']==replacement['title']
    archived=client.delete(f'/api/courses/{course_id}',headers=api_headers(client))
    assert archived.status_code==200 and archived.json()['active'] is False
    assert all(row['id']!=course_id for row in client.get('/api/courses').json())
    assert client.get(f'/courses/{course_id}').status_code==404
    restored=client.patch(f'/api/courses/{course_id}',json={'active':True},headers=api_headers(client))
    assert restored.status_code==200 and client.get(f'/courses/{course_id}').status_code==200


def test_api_mutations_require_csrf_and_admin(client):
    for method,path,body in [('post','/api/courses',API_COURSE),('put','/api/courses/1',API_COURSE),('patch','/api/courses/1',{'price':1}),('delete','/api/courses/1',None)]:
        kwargs={'json':body} if body is not None else {}
        assert getattr(client,method)(path,**kwargs).status_code==403
        assert getattr(client,method)(path,headers=api_headers(client),**kwargs).status_code==401
    student(client)
    for method,path,body in [('post','/api/courses',API_COURSE),('put','/api/courses/1',API_COURSE),('patch','/api/courses/1',{'price':1}),('delete','/api/courses/1',None)]:
        kwargs={'json':body} if body is not None else {}
        response=getattr(client,method)(path,headers=api_headers(client),**kwargs)
        assert response.status_code==403 and 'detail' in response.json()


def test_api_patch_validation_does_not_write_invalid_data(client):
    admin_login(client)
    before=client.get('/api/courses/1').json()
    for changes in ({},{'price':None},{'price':-1},{'price':1.5},{'title':' '},{'weeks':0},{'active':'false'},{'role':'admin'},{'id':42}):
        assert client.patch('/api/courses/1',json=changes,headers=api_headers(client)).status_code==422
        assert client.get('/api/courses/1').json()==before
    assert client.put('/api/courses/1',json={'price':123},headers=api_headers(client)).status_code==422
    response=client.patch('/api/courses/99999',json={'price':123},headers=api_headers(client))
    assert response.status_code==404 and response.json()['detail']=='Курс табылмады.'


def test_api_login_uses_real_sessions_and_revokes_old_csrf(client):
    admin_login(client)
    client.post('/api/auth/logout',headers=api_headers(client))
    old=api_headers(client)
    bad=client.post('/api/auth/login',json={'identity':'site_admin','password':'WrongPass123!'},headers=old)
    assert bad.status_code==400 and 'password' not in bad.json()
    logged=client.post('/api/auth/login',json={'identity':'site_admin','password':'AdminPass123!'},headers=old)
    assert logged.status_code==200 and logged.json()['user']['role']=='admin'
    assert client.get('/admin').status_code==200
    assert client.patch('/api/courses/1',json={'price':14900},headers=old).status_code==403
    assert client.get('/api/session').json()['user']['username']=='site_admin'
    assert client.post('/api/auth/logout',headers=api_headers(client)).status_code==200
    assert client.get('/api/session').json()['user'] is None


def test_api_archive_keeps_orders_lessons_and_enrollment(client):
    student(client)
    purchase(client)
    manager=TestClient(app)
    admin_login(manager)
    assert manager.delete('/api/courses/1',headers=api_headers(manager)).status_code==200
    assert client.get('/api/courses/1').status_code==404
    assert client.get('/api/courses?include_archived=true').status_code==403
    assert any(row['id']==1 for row in manager.get('/api/courses?include_archived=true').json())
    with database.db() as c:
        assert c.execute('SELECT COUNT(*) FROM lessons WHERE course_id=1').fetchone()[0]>0
        assert c.execute('SELECT COUNT(*) FROM orders WHERE course_id=1').fetchone()[0]==1
        assert c.execute('SELECT COUNT(*) FROM enrollments WHERE course_id=1').fetchone()[0]==1
    assert manager.patch('/api/courses/1',json={'active':True},headers=api_headers(manager)).status_code==200
    assert client.get('/lessons/1').status_code==200
    manager.close()


def test_database_view_requires_admin_and_shows_real_tables(client):
    url='/admin?tab=database'
    assert client.get(url).status_code==401
    student(client)
    assert client.get(url).status_code==403
    admin_login(client)
    page=client.get(url)
    assert page.status_code==200 and 'Дерекқор · SQLite' in page.text
    assert 'aida@example.test' in page.text and 'Қолданушылар' in page.text
    assert str(database.DB_PATH.resolve()) in page.text
    assert 'CREATE TABLE users' in page.text and 'SELECT' in page.text
    assert 'password_hash' in page.text
    with database.db() as c:
        password_hashes=[row[0] for row in c.execute('SELECT password_hash FROM users')]
    assert all(value not in page.text for value in password_hashes)
    orders=client.get(url+'&table=orders')
    assert orders.status_code==200 and 'orders.user_id' in orders.text and 'users.id' in orders.text


def test_database_view_hides_security_rows_and_rejects_unknown_tables(client):
    admin_login(client)
    with database.db() as c:
        uid=c.execute("SELECT id FROM users WHERE role='admin'").fetchone()[0]
        c.execute('INSERT INTO password_resets VALUES(?,?,?)',('private-test-reset-hash',uid,2147483647))
        c.execute('INSERT INTO recovery_attempts VALUES(?,?,?)',('private-test-address','private-test-identity',2147483647))
    for table,secret in [('password_resets','private-test-reset-hash'),('recovery_attempts','private-test-address')]:
        page=client.get('/admin?tab=database&table='+table)
        assert page.status_code==200 and secret not in page.text
        assert 'Бұл қызметтік кесте' in page.text
    assert client.get('/admin?tab=database&table=users%3BDROP%20TABLE%20users').status_code==404
    assert client.get('/admin?tab=database&offset=-1').status_code==400
    assert client.get('/admin?tab=database&table=courses').status_code==200


def test_database_view_pagination_and_structure(client):
    admin_login(client)
    with database.db() as c:
        for index in range(55):
            c.execute('INSERT INTO courses(title,language,level,description,price,weeks) VALUES(?,?,?,?,?,?)',(f'Курс {index}','Француз','A1','Тіл үйренуге арналған курс.',1000,1))
    first=client.get('/admin?tab=database&table=courses').text
    second=client.get('/admin?tab=database&table=courses&offset=50').text
    assert 'Келесі жазбалар' in first and 'Алдыңғы жазбалар' in second
    assert 'OFFSET 50' in second and 'Курс 54' in second
    assert 'NOT NULL' in first and 'Бастапқы кілт (PK)' in first
