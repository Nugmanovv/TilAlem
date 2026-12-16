import json
import os
import re
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from .db import db, init_db
from .security import hash_password, token_hash, verify_password
from .recovery import deliver_reset, issue_reset, mail_enabled, reset_url
from .api_models import ApiLogin, CoursePatch, CourseRead, CourseWrite
from .database_view import inspect_database

ROOT = Path(__file__).resolve().parent
COOKIE_SECURE = os.getenv('COOKIE_SECURE', '0') == '1'
SESSION_SECONDS = 86400

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

async def protect(request: Request):
    if request.method in ('POST','PUT','PATCH','DELETE'):
        if request.url.path.startswith('/api/'):
            supplied = request.headers.get('X-CSRF-Token', '')
        else:
            form = await request.form()
            supplied = str(form.get('csrf', ''))
        if not secrets.compare_digest(supplied.encode(), request.state.session['csrf'].encode()):
            raise HTTPException(403, 'Сұрау расталмады. Бетті жаңартып, қайта көріңіз.')

app = FastAPI(title='TilÁlem — тіл үйрену API', version='1.0.0', description='FastAPI зертханасы: курстарға арналған GET, POST, PUT, PATCH, DELETE сұраулары. Өзгерту тек әкімшіге рұқсат.', lifespan=lifespan, dependencies=[Depends(protect)], docs_url=None, redoc_url=None)
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')
templates = Jinja2Templates(directory=ROOT / 'templates')
templates.env.filters['money'] = lambda n: f'{n:,}'.replace(',', ' ') + ' ₸'

def make_session(c, user_id=None):
    raw = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(32)
    expires = int(time.time()) + SESSION_SECONDS
    c.execute('INSERT INTO sessions VALUES(?,?,?,?)', (token_hash(raw), csrf, user_id, expires))
    return raw

def cookie(response, token):
    response.set_cookie('tilalem_session', token, max_age=SESSION_SECONDS,
                        httponly=True, secure=COOKIE_SECURE, samesite='lax')

@app.middleware('http')
async def session_middleware(request: Request, call_next):
    raw = request.cookies.get('tilalem_session', '')
    with db() as c:
        now = int(time.time())
        c.execute('DELETE FROM sessions WHERE expires<=?', (now,))
        row = c.execute('SELECT * FROM sessions WHERE token_hash=?', (token_hash(raw),)).fetchone()
        new_token = None
        if row is None:
            new_token = make_session(c)
            row = c.execute('SELECT * FROM sessions WHERE token_hash=?', (token_hash(new_token),)).fetchone()
        request.state.session = dict(row)
        user = c.execute('SELECT id,name,email,username,role FROM users WHERE id=?', (row['user_id'],)).fetchone()
        request.state.user = dict(user) if user else None
    response = await call_next(request)
    if new_token and 'set-cookie' not in response.headers:
        cookie(response, new_token)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers.setdefault('Referrer-Policy', 'same-origin')
    response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
    response.headers['Cache-Control'] = 'no-store'
    return response

def render(request, template_name, status=200, **context):
    return templates.TemplateResponse(request=request, name=template_name + '.html', context={
        'user': request.state.user, 'csrf': request.state.session['csrf'], **context}, status_code=status)

def admin_setup_method(request):
    key = os.getenv('TILALEM_ADMIN_SETUP_KEY')
    if key is not None:
        return 'key' if len(key.strip()) >= 32 else None
    if os.getenv('RENDER') != 'true' and request.client and request.client.host in ('127.0.0.1', '::1'):
        return 'local'
    return None

def auth_render(request, mode='login', status=200, **context):
    with db() as c:
        has_admin = c.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone() is not None
    setup_method = admin_setup_method(request)
    if mode == 'setup' and not has_admin and setup_method is None:
        mode = 'login'
        context['error'] = 'Бұл серверде әкімшіні веб-бет арқылы баптау жабық.'
    return render(request, 'auth', status=status, mode=mode, has_admin=has_admin,
                  setup_method=setup_method, **context)

def require_user(request):
    if not request.state.user:
        raise HTTPException(401, 'Бұл бөлімге кіру үшін тіркелгіңізге кіріңіз.')
    return request.state.user

def require_admin(request):
    user = require_user(request)
    if user['role'] != 'admin':
        raise HTTPException(403, 'Бұл бөлім тек әкімшіге арналған.')
    return user

def get_course(c, course_id, active=True):
    row = c.execute('SELECT * FROM courses WHERE id=?' + (' AND active=1' if active else ''), (course_id,)).fetchone()
    if not row:
        raise HTTPException(404, 'Курс табылмады.')
    return row

def accessible_lesson(request, lesson_id):
    user = require_user(request)
    with db() as c:
        lesson = c.execute('SELECT l.*,c.title course_title,c.active FROM lessons l JOIN courses c ON c.id=l.course_id WHERE l.id=?', (lesson_id,)).fetchone()
        if not lesson:
            raise HTTPException(404, 'Сабақ табылмады.')
        enrolled = c.execute('SELECT 1 FROM enrollments WHERE user_id=? AND course_id=?', (user['id'], lesson['course_id'])).fetchone()
        if user['role'] != 'admin' and (not enrolled or not lesson['active']):
            raise HTTPException(403, 'Сабақты ашу үшін белсенді курсқа жазылыңыз.')
        return dict(lesson)

@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    message = 'Бет табылмады. Мәзірден қажетті бөлімді таңдаңыз.' if exc.status_code == 404 and exc.detail == 'Not Found' else exc.detail
    if request.url.path.startswith('/api/'):
        return JSONResponse({'detail':message}, status_code=exc.status_code)
    return render(request, 'error', status=exc.status_code, code=exc.status_code, message=message)

@app.get('/')
def home(request: Request):
    with db() as c:
        courses = c.execute('SELECT * FROM courses WHERE active=1 ORDER BY id').fetchall()
    return render(request, 'home', courses=courses)

@app.get('/courses')
def catalog(request: Request, q: str = '', language: str = ''):
    with db() as c:
        courses = c.execute('SELECT * FROM courses WHERE active=1 AND (title LIKE ? OR description LIKE ?) AND (?="" OR language=?)', ('%'+q+'%', '%'+q+'%', language, language)).fetchall()
        languages = c.execute('SELECT DISTINCT language FROM courses WHERE active=1').fetchall()
    return render(request, 'courses', courses=courses, q=q, language=language, languages=languages)

@app.get('/courses/{course_id}')
def course_detail(request: Request, course_id: int):
    with db() as c:
        course = get_course(c, course_id)
        lessons = c.execute('SELECT id,title,position FROM lessons WHERE course_id=? ORDER BY position,id', (course_id,)).fetchall()
        enrolled = request.state.user and c.execute('SELECT 1 FROM enrollments WHERE user_id=? AND course_id=?', (request.state.user['id'], course_id)).fetchone()
        pending = request.state.user and c.execute("SELECT id FROM orders WHERE user_id=? AND course_id=? AND status='new'", (request.state.user['id'],course_id)).fetchone()
    return render(request, 'course', course=course, lessons=lessons, enrolled=enrolled, pending=pending)

@app.post('/courses/{course_id}/enroll')
@app.post('/courses/{course_id}/order')
def enroll(request: Request, course_id: int):
    user = require_user(request)
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        course = get_course(c, course_id)
        if not c.execute('SELECT 1 FROM enrollments WHERE user_id=? AND course_id=?', (user['id'],course_id)).fetchone():
            c.execute('INSERT OR IGNORE INTO orders(user_id,course_id,price_at_order) VALUES(?,?,?)', (user['id'],course_id,course['price']))
    return RedirectResponse('/dashboard?ordered=1#orders', 303)

@app.get('/auth')
def auth_page(request: Request, mode: str = 'login'):
    if mode not in ('login','register','setup'):
        mode = 'login'
    return auth_render(request, mode, reset_done=request.query_params.get('reset') == 'done')

@app.get('/forgot-password')
def forgot_page(request: Request):
    return render(request, 'recovery', mode='forgot', mail_enabled=mail_enabled())

@app.post('/forgot-password')
def forgot_password(request: Request, background_tasks: BackgroundTasks, email: str = Form('')):
    identity = email.strip().lower()
    if len(identity) > 254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', identity):
        return render(request, 'recovery', status=400, mode='forgot', mail_enabled=mail_enabled(), error='Тіркелген электрондық поштаңызды дұрыс енгізіңіз.')
    now = int(time.time())
    ip = request.client.host if request.client else 'unknown'
    identity_digest = token_hash(identity)
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        c.execute('DELETE FROM recovery_attempts WHERE attempted<=?', (now - 900,))
        attempts = c.execute('SELECT COUNT(*) FROM recovery_attempts WHERE ip=? OR identity_hash=?', (ip, identity_digest)).fetchone()[0]
        if attempts >= 5:
            return render(request, 'recovery', status=429, mode='forgot', mail_enabled=mail_enabled(), error='Сұраулар тым көп. 15 минуттан кейін қайталаңыз.')
        c.execute('INSERT INTO recovery_attempts VALUES(?,?,?)', (ip, identity_digest, now))
        user = c.execute('SELECT id,email FROM users WHERE email=? COLLATE NOCASE', (identity,)).fetchone()
        if user:
            c.execute('INSERT INTO recovery_requests(user_id) VALUES(?) ON CONFLICT(user_id) DO UPDATE SET requested_at=CURRENT_TIMESTAMP', (user['id'],))
            if mail_enabled():
                raw = issue_reset(c, user['id'])
                background_tasks.add_task(deliver_reset, user['email'], raw, user['id'])
    # Same page for registered and unknown addresses; no reset link is disclosed.
    return render(request, 'recovery', mode='forgot', sent=True, mail_enabled=mail_enabled())

def valid_reset(c, token):
    if not 32 <= len(token) <= 128:
        return None
    return c.execute('SELECT user_id FROM password_resets WHERE token_hash=? AND expires>?', (token_hash(token), int(time.time()))).fetchone()

@app.get('/reset-password')
def reset_page(request: Request, token: str = ''):
    with db() as c:
        valid = valid_reset(c, token) is not None
    response = render(request, 'recovery', status=200 if valid else 400, mode='reset', token=token if valid else '', invalid=not valid)
    response.headers['Referrer-Policy'] = 'no-referrer'
    return response

@app.post('/reset-password')
def reset_password(request: Request, token: str = Form(''), password: str = Form(''), password_confirm: str = Form('')):
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        reset = valid_reset(c, token)
        if not reset:
            return render(request, 'recovery', status=400, mode='reset', invalid=True)
        error = None
        if not 8 <= len(password) <= 128:
            error = 'Жаңа құпиясөз 8–128 таңбадан тұруы керек.'
        elif password != password_confirm:
            error = 'Құпиясөздер сәйкес келмейді.'
        if error:
            return render(request, 'recovery', status=400, mode='reset', token=token, error=error)
        user_id = reset['user_id']
        c.execute('UPDATE users SET password_hash=? WHERE id=?', (hash_password(password), user_id))
        c.execute('DELETE FROM password_resets WHERE user_id=?', (user_id,))
        c.execute('DELETE FROM recovery_requests WHERE user_id=?', (user_id,))
        c.execute('DELETE FROM sessions WHERE user_id=? OR token_hash=?', (user_id, request.state.session['token_hash']))
        raw = make_session(c)
    response = RedirectResponse('/auth?reset=done', 303)
    cookie(response, raw)
    return response

@app.get('/register')
def register_page(request: Request):
    return RedirectResponse('/auth?mode=register',303)

@app.post('/register')
def register(request: Request, name: str = Form(...), email: str = Form(...), password: str = Form(...), username: str = Form(...)):
    return create_account(request,name,email,password,username,admin=False)

@app.post('/setup')
def setup(request: Request, name: str = Form(...), email: str = Form(...), password: str = Form(...),
          username: str = Form(...), setup_key: str = Form('')):
    method = admin_setup_method(request)
    if method is None:
        raise HTTPException(403, 'Бұл серверде әкімшіні веб-бет арқылы баптау жабық.')
    if method == 'key':
        expected = os.environ['TILALEM_ADMIN_SETUP_KEY'].strip()
        if not secrets.compare_digest(setup_key.strip().encode(), expected.encode()):
            return auth_render(request, 'setup', status=403, error='Баптау кілті дұрыс емес.',
                               name=name, email=email, username=username)
    return create_account(request,name,email,password,username,admin=True)

def create_account(request, name, email, password, username, admin=False):
    name, email, username = name.strip(), email.strip().lower(), username.strip().lower()
    mode = 'setup' if admin else 'register'
    error = None
    if not 2 <= len(name) <= 80:
        error = 'Аты-жөніңіз 2–80 таңбадан тұруы керек.'
    elif not re.fullmatch(r'[a-z0-9_.-]{3,32}',username):
        error = 'Логин: 3–32 латын әрпі, сан, нүкте, сызықша немесе төменгі сызық.'
    elif len(email)>254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        error = 'Электрондық поштаңызды дұрыс енгізіңіз.'
    elif not 8 <= len(password) <= 128:
        error = 'Құпиясөз 8–128 таңбадан тұруы керек.'
    if error:
        return auth_render(request,mode,status=400,error=error,name=name,email=email,username=username)
    with db() as c:
        import sqlite3
        c.execute('BEGIN IMMEDIATE')
        if admin and c.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
            raise HTTPException(403,'Әкімші тіркелгісі бұрын жасалған. Өз логиніңізбен кіріңіз.')
        try:
            uid = c.execute('INSERT INTO users(name,email,password_hash,username,role) VALUES(?,?,?,?,?)', (name,email,hash_password(password),username,'admin' if admin else 'student')).lastrowid
        except sqlite3.IntegrityError:
            return auth_render(request,mode,status=400,error='Бұл логин немесе электрондық пошта тіркелген.',name=name,email=email,username=username)
        c.execute('DELETE FROM sessions WHERE token_hash=?', (request.state.session['token_hash'],))
        raw = make_session(c, uid)
    response = RedirectResponse('/admin' if admin else '/dashboard', 303)
    cookie(response, raw)
    return response

@app.get('/login')
def login_page(request: Request):
    return RedirectResponse('/auth',303)

@app.post('/login')
def login(request: Request, password: str = Form(...), login: str = Form(''), email: str = Form('')):
    identity = (login or email).strip().lower()
    ip = request.client.host if request.client else 'unknown'
    now = int(time.time())
    with db() as c:
        c.execute('DELETE FROM login_attempts WHERE attempted<?', (now-900,))
        if c.execute('SELECT COUNT(*) FROM login_attempts WHERE ip=?', (ip,)).fetchone()[0]>=10:
            return auth_render(request,status=429,error='Тым көп қате әрекет. 15 минуттан кейін қайталаңыз.')
        user = c.execute('SELECT * FROM users WHERE username=? COLLATE NOCASE OR email=? COLLATE NOCASE', (identity,identity)).fetchone()
        # Equal-cost hashing when an email is unknown reduces timing differences.
        valid = verify_password(password[:129], user['password_hash'] if user else DUMMY_HASH)
        if not user or len(password)>128 or not valid:
            c.execute('INSERT INTO login_attempts VALUES(?,?)', (ip,now))
            return auth_render(request,status=400,error='Логин немесе құпиясөз қате.',login=identity)
        c.execute('DELETE FROM login_attempts WHERE ip=?', (ip,))
        c.execute('DELETE FROM sessions WHERE token_hash=?', (request.state.session['token_hash'],))
        raw = make_session(c, user['id'])
    response = RedirectResponse('/admin' if user['role']=='admin' else '/dashboard', 303)
    cookie(response, raw)
    return response

DUMMY_HASH = hash_password('unused-dummy-account')

@app.get('/change-password')
def change_password_page(request: Request):
    require_user(request)
    return render(request, 'recovery', mode='change')

@app.post('/change-password')
def change_password(request: Request, current_password: str = Form(''), password: str = Form(''), password_confirm: str = Form('')):
    user = require_user(request)
    ip = request.client.host if request.client else 'unknown'
    now = int(time.time())
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        c.execute('DELETE FROM login_attempts WHERE attempted<?', (now - 900,))
        if c.execute('SELECT COUNT(*) FROM login_attempts WHERE ip=?', (ip,)).fetchone()[0] >= 10:
            return render(request, 'recovery', status=429, mode='change', error='Әрекеттер тым көп. 15 минуттан кейін қайталаңыз.')
        saved = c.execute('SELECT password_hash FROM users WHERE id=?', (user['id'],)).fetchone()[0]
        if len(current_password) > 128 or not verify_password(current_password[:129], saved):
            c.execute('INSERT INTO login_attempts VALUES(?,?)', (ip, now))
            return render(request, 'recovery', status=400, mode='change', error='Қазіргі құпиясөз қате.')
        if not 8 <= len(password) <= 128 or password != password_confirm:
            return render(request, 'recovery', status=400, mode='change', error='Жаңа құпиясөз 8–128 таңба болуы және екі өрісте бірдей жазылуы керек.')
        c.execute('UPDATE users SET password_hash=? WHERE id=?', (hash_password(password), user['id']))
        c.execute('DELETE FROM sessions WHERE user_id=?', (user['id'],))
        c.execute('DELETE FROM password_resets WHERE user_id=?', (user['id'],))
        c.execute('DELETE FROM recovery_requests WHERE user_id=?', (user['id'],))
        c.execute('DELETE FROM login_attempts WHERE ip=?', (ip,))
        raw = make_session(c, user['id'])
    response = RedirectResponse('/dashboard?password=changed', 303)
    cookie(response, raw)
    return response

@app.post('/logout')
def logout(request: Request):
    with db() as c:
        c.execute('DELETE FROM sessions WHERE token_hash=?', (request.state.session['token_hash'],))
    response = RedirectResponse('/', 303)
    response.delete_cookie('tilalem_session')
    return response

@app.get('/dashboard')
def dashboard(request: Request, lesson: int = 0):
    return dashboard_view(request,lesson)

def dashboard_view(request, lesson_id=0, result=None):
    user = require_user(request)
    selected_lesson = accessible_lesson(request,lesson_id) if lesson_id else None
    with db() as c:
        courses = c.execute('''SELECT c.*,e.price_at_enrollment,
          (SELECT COUNT(*) FROM lessons l WHERE l.course_id=c.id) total,
          (SELECT COUNT(*) FROM completions x JOIN lessons l ON l.id=x.lesson_id WHERE x.user_id=? AND l.course_id=c.id) done
          FROM courses c JOIN enrollments e ON e.course_id=c.id WHERE e.user_id=?''', (user['id'],user['id'])).fetchall()
        attempts = c.execute('SELECT a.*,l.title FROM attempts a JOIN lessons l ON l.id=a.lesson_id WHERE a.user_id=? ORDER BY a.id DESC LIMIT 10', (user['id'],)).fetchall()
        orders = c.execute('SELECT o.*,c.title FROM orders o JOIN courses c ON c.id=o.course_id WHERE o.user_id=? ORDER BY o.id DESC',(user['id'],)).fetchall()
        lessons = c.execute('''SELECT l.id,l.title,l.course_id,c.title course_title,c.language FROM lessons l JOIN courses c ON c.id=l.course_id JOIN enrollments e ON e.course_id=c.id WHERE e.user_id=? AND c.active=1 ORDER BY c.id,l.position,l.id''',(user['id'],)).fetchall()
        questions = [dict(q) for q in c.execute('SELECT id,prompt,options FROM questions WHERE lesson_id=? ORDER BY id',(lesson_id,))] if lesson_id else []
    for question in questions:
        question['options'] = json.loads(question['options'])
    return render(request, 'dashboard', courses=courses, attempts=attempts, orders=orders, lessons=lessons, selected_lesson=selected_lesson, questions=questions, result=result)

@app.get('/lessons/{lesson_id}')
def lesson_page(request: Request, lesson_id: int):
    accessible_lesson(request, lesson_id)
    return RedirectResponse(f'/dashboard?lesson={lesson_id}#learning',303)

@app.get('/lessons/{lesson_id}/quiz')
def quiz_page(request: Request, lesson_id: int):
    accessible_lesson(request, lesson_id)
    return RedirectResponse(f'/dashboard?lesson={lesson_id}#quiz',303)

@app.post('/lessons/{lesson_id}/quiz')
async def quiz_submit(request: Request, lesson_id: int):
    lesson = accessible_lesson(request, lesson_id)
    form = await request.form()
    with db() as c:
        questions = c.execute('SELECT * FROM questions WHERE lesson_id=? ORDER BY id', (lesson_id,)).fetchall()
        if not questions:
            raise HTTPException(400, 'Бұл сабақта тест әлі дайын емес.')
        feedback, score = [], 0
        for q in questions:
            selected = str(form.get('q_'+str(q['id']), ''))
            if selected not in ('0','1','2','3'):
                raise HTTPException(400, 'Барлық сұраққа жауап беріңіз.')
            correct = int(selected) == q['answer']
            score += int(correct)
            feedback.append({'prompt':q['prompt'], 'correct':correct, 'explanation':q['explanation'], 'answer':json.loads(q['options'])[q['answer']]})
        total = len(questions)
        c.execute('INSERT INTO attempts(user_id,lesson_id,score,total) VALUES(?,?,?,?)', (request.state.user['id'],lesson_id,score,total))
        passed = score / total >= .7
        if passed:
            c.execute('INSERT OR IGNORE INTO completions VALUES(?,?)', (request.state.user['id'],lesson_id))
    return dashboard_view(request,lesson_id,result={'score':score,'total':total,'passed':passed,'feedback':feedback})

@app.get('/practice')
def practice(request: Request):
    require_user(request)
    return RedirectResponse('/dashboard#learning',303)

@app.get('/about')
def about(request: Request):
    return RedirectResponse('/#about',303)

@app.get('/admin')
def admin(request: Request, tab: str = 'courses', edit: int = -1, file: str = 'app/main.py', table: str = 'users', offset: int = 0):
    require_admin(request)
    if tab not in ('courses','orders','users','database','code'):
        tab = 'courses'
    with db() as c:
        courses = c.execute('SELECT * FROM courses ORDER BY id').fetchall()
        counts = {name:c.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0] for name in ('users','courses','orders','attempts')}
        users = c.execute('SELECT u.id,u.name,u.username,u.email,u.role,u.created_at,r.requested_at FROM users u LEFT JOIN recovery_requests r ON r.user_id=u.id ORDER BY r.requested_at IS NOT NULL DESC,u.id DESC').fetchall() if tab=='users' else []
        orders = c.execute('SELECT o.*,u.name,u.username,c.title FROM orders o JOIN users u ON u.id=o.user_id JOIN courses c ON c.id=o.course_id ORDER BY o.id DESC').fetchall() if tab=='orders' else []
        course = get_course(c,edit,False) if edit>0 else None
        lessons = c.execute('SELECT * FROM lessons WHERE course_id=? ORDER BY position,id',(edit,)).fetchall() if edit>0 else []
    files = sorted(p.relative_to(ROOT.parent).as_posix() for p in ROOT.rglob('*') if p.suffix in ('.py','.html','.css','.js') and p.is_file()) + ['manage.py','README.md']
    source = ''
    if tab=='code':
        if file not in files:
            raise HTTPException(404,'Бұл файлды көрсетуге рұқсат жоқ.')
        source = (ROOT.parent/file).read_text(encoding='utf-8')
    database = inspect_database(table,offset) if tab=='database' else None
    return render(request,'admin',tab=tab,edit=edit,courses=courses,counts=counts,users=users,orders=orders,course=course,lessons=lessons,files=files,selected_file=file,source=source,database=database)

@app.get('/admin/users')
def admin_users(request: Request):
    require_admin(request)
    return RedirectResponse('/admin?tab=users',303)

@app.post('/admin/users/{user_id}/reset-link')
def admin_reset_link(request: Request, user_id: int):
    require_admin(request)
    with db() as c:
        user = c.execute("SELECT id,name,email FROM users WHERE id=? AND role='student'", (user_id,)).fetchone()
        if not user:
            raise HTTPException(404, 'Қолданушы табылмады. Әкімші өз құпиясөзін пошта немесе сайт иесі арқылы қалпына келтіреді.')
        raw = issue_reset(c, user_id)
    return render(request, 'recovery', mode='issued', account=user, recovery_url=reset_url(raw))

@app.get('/admin/courses/{course_id}')
def course_edit_page(request: Request, course_id: int):
    require_admin(request)
    with db() as c:
        if course_id:
            get_course(c,course_id,False)
    return RedirectResponse(f'/admin?edit={course_id}',303)

@app.post('/admin/courses/{course_id}')
def course_save(request: Request, course_id: int, title: str = Form(...), language: str = Form(...),
                level: str = Form(...), description: str = Form(...), price: int = Form(...),
                weeks: int = Form(...), active: int = Form(0), hero_badge: str = Form(''),
                hero_title: str = Form(''), hero_caption: str = Form('')):
    require_admin(request)
    if not 2<=len(title.strip())<=120 or not 2<=len(language.strip())<=40 or not 10<=len(description.strip())<=5000 or not 0<=price<=10000000 or not 1<=weeks<=104 or active not in (0,1) or level not in ('A1','A2','B1','B2','C1','C2') or len(hero_badge.strip())>80 or len(hero_title.strip())>60 or len(hero_caption.strip())>160:
        raise HTTPException(400, 'Курс деректерін тексеріңіз: атауы, тілі, сипаттамасы, бағасы және ұзақтығы.')
    values = (title.strip(),language.strip(),level,description.strip(),price,weeks,active,hero_badge.strip(),hero_title.strip(),hero_caption.strip())
    with db() as c:
        if course_id:
            get_course(c,course_id,False)
            c.execute('UPDATE courses SET title=?,language=?,level=?,description=?,price=?,weeks=?,active=?,hero_badge=?,hero_title=?,hero_caption=? WHERE id=?', values+(course_id,))
        else:
            course_id = c.execute('INSERT INTO courses(title,language,level,description,price,weeks,active,hero_badge,hero_title,hero_caption) VALUES(?,?,?,?,?,?,?,?,?,?)', values).lastrowid
    return RedirectResponse(f'/admin?edit={course_id}&saved=1',303)

@app.post('/admin/courses/{course_id}/lessons')
def lesson_add(request: Request, course_id: int, title: str = Form(...), content: str = Form(...)):
    require_admin(request)
    if not 2<=len(title.strip())<=150 or not 20<=len(content.strip())<=20000:
        raise HTTPException(400, 'Сабақ атауы 2–150, мәтіні 20–20000 таңбадан тұруы керек.')
    with db() as c:
        get_course(c,course_id,False)
        pos = c.execute('SELECT COALESCE(MAX(position),0)+1 FROM lessons WHERE course_id=?', (course_id,)).fetchone()[0]
        c.execute('INSERT INTO lessons(course_id,title,content,position) VALUES(?,?,?,?)', (course_id,title.strip(),content.strip(),pos))
    return RedirectResponse(f'/admin?edit={course_id}&saved=1',303)

@app.post('/admin/lessons/{lesson_id}/questions')
def question_add(request: Request, lesson_id: int, prompt: str = Form(...), option0: str = Form(...),
                 option1: str = Form(...), option2: str = Form(...), option3: str = Form(...),
                 answer: int = Form(...), explanation: str = Form(...)):
    require_admin(request)
    options = [v.strip() for v in (option0,option1,option2,option3)]
    if not 5<=len(prompt.strip())<=1000 or any(not 1<=len(v)<=500 for v in options) or answer not in range(4) or not 2<=len(explanation.strip())<=2000:
        raise HTTPException(400, 'Сұрақты, төрт жауапты және түсіндірмені дұрыс толтырыңыз.')
    with db() as c:
        lesson = c.execute('SELECT course_id FROM lessons WHERE id=?', (lesson_id,)).fetchone()
        if not lesson:
            raise HTTPException(404, 'Сабақ табылмады.')
        c.execute('INSERT INTO questions(lesson_id,prompt,options,answer,explanation) VALUES(?,?,?,?,?)', (lesson_id,prompt.strip(),json.dumps(options,ensure_ascii=False),answer,explanation.strip()))
    return RedirectResponse(f'/admin?edit={lesson[0]}&saved=1',303)

@app.post('/admin/orders/{order_id}/{action}')
def order_status(request: Request, order_id: int, action: str):
    require_admin(request)
    if action not in ('confirm','cancel'):
        raise HTTPException(400,'Белгісіз әрекет.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        order = c.execute('SELECT o.*,c.active FROM orders o JOIN courses c ON c.id=o.course_id WHERE o.id=?',(order_id,)).fetchone()
        if not order:
            raise HTTPException(404,'Тапсырыс табылмады.')
        if order['status']=='confirmed' and action=='confirm':
            return RedirectResponse('/admin?tab=orders',303)
        if order['status']!='new':
            raise HTTPException(400,'Бұл тапсырыс бұрын өңделген.')
        if action=='confirm':
            if not order['active']:
                raise HTTPException(400,'Курс мұрағатта. Алдымен оны белсенді етіңіз.')
            c.execute('UPDATE orders SET status=\'confirmed\' WHERE id=?',(order_id,))
            c.execute('INSERT OR IGNORE INTO enrollments(user_id,course_id,price_at_enrollment) VALUES(?,?,?)',(order['user_id'],order['course_id'],order['price_at_order']))
        else:
            c.execute('UPDATE orders SET status=\'cancelled\' WHERE id=?',(order_id,))
    return RedirectResponse('/admin?tab=orders',303)


# HTML form routes stay available on the site; Swagger shows the JSON API.
for route in app.routes:
    if hasattr(route, 'include_in_schema'):
        route.include_in_schema = False


@app.get('/docs', include_in_schema=False)
def swagger_page(request: Request):
    return render(request, 'swagger')


@app.get('/api/session', tags=['Тіркелгі'], summary='Ағымдағы тіркелгі және CSRF кілті')
def api_session(request: Request):
    return {'user':request.state.user, 'csrf':request.state.session['csrf']}


@app.post('/api/auth/login', tags=['Тіркелгі'], summary='Өз логиніңізбен жүйеге кіру')
def api_login(request: Request, credentials: ApiLogin):
    result = login(request, password=credentials.password.get_secret_value(), login=credentials.identity)
    if result.status_code != 303:
        raise HTTPException(result.status_code, 'Әрекеттер тым көп. 15 минут күтіңіз.' if result.status_code == 429 else 'Логин немесе құпиясөз қате.')
    identity = credentials.identity.strip().lower()
    with db() as c:
        user = dict(c.execute('SELECT id,name,username,email,role FROM users WHERE username=? COLLATE NOCASE OR email=? COLLATE NOCASE', (identity,identity)).fetchone())
    response = JSONResponse({'message':'Жүйеге кірдіңіз.', 'user':user})
    response.headers['set-cookie'] = result.headers['set-cookie']
    return response


@app.post('/api/auth/logout', tags=['Тіркелгі'], summary='Тіркелгіден шығу')
def api_logout(request: Request):
    result = logout(request)
    response = JSONResponse({'message':'Тіркелгіден шықтыңыз.'})
    response.headers['set-cookie'] = result.headers['set-cookie']
    return response


@app.get('/api/courses', response_model=list[CourseRead], tags=['Курстар · CRUD'], summary='GET — курстар тізімін алу')
def api_courses(request: Request, q: str = '', include_archived: bool = False, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    if include_archived:
        require_admin(request)
    with db() as c:
        return [dict(row) for row in c.execute('SELECT * FROM courses WHERE (active=1 OR ?) AND (title LIKE ? OR description LIKE ?) ORDER BY id LIMIT ? OFFSET ?', (include_archived,'%'+q+'%','%'+q+'%',limit,offset))]


@app.get('/api/courses/{course_id}', response_model=CourseRead, tags=['Курстар · CRUD'], summary='GET — бір курсты алу')
def api_course(request: Request, course_id: int):
    is_admin = bool(request.state.user and request.state.user['role'] == 'admin')
    with db() as c:
        return dict(get_course(c, course_id, active=not is_admin))


@app.post('/api/courses', response_model=CourseRead, status_code=201, tags=['Курстар · CRUD'], summary='POST — жаңа курс қосу (әкімші)')
def api_create_course(request: Request, course: CourseWrite):
    require_admin(request)
    values = course.model_dump()
    with db() as c:
        course_id = c.execute('INSERT INTO courses(title,language,level,description,price,weeks,active) VALUES(?,?,?,?,?,?,?)', tuple(values[key] for key in ('title','language','level','description','price','weeks','active'))).lastrowid
        return dict(get_course(c, course_id, active=False))


@app.put('/api/courses/{course_id}', response_model=CourseRead, tags=['Курстар · CRUD'], summary='PUT — курсты толық жаңарту (әкімші)')
def api_replace_course(request: Request, course_id: int, course: CourseWrite):
    require_admin(request)
    values = course.model_dump()
    with db() as c:
        get_course(c, course_id, active=False)
        c.execute('UPDATE courses SET title=?,language=?,level=?,description=?,price=?,weeks=?,active=? WHERE id=?', tuple(values[key] for key in ('title','language','level','description','price','weeks','active')) + (course_id,))
        return dict(get_course(c, course_id, active=False))


@app.patch('/api/courses/{course_id}', response_model=CourseRead, tags=['Курстар · CRUD'], summary='PATCH — таңдалған өрістерді өзгерту (әкімші)')
def api_patch_course(request: Request, course_id: int, changes: CoursePatch):
    require_admin(request)
    values = changes.model_dump(exclude_unset=True)
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        get_course(c, course_id, active=False)
        # Keys come exclusively from the extra-forbid Pydantic model.
        assignments = ','.join(key+'=?' for key in values)
        c.execute('UPDATE courses SET '+assignments+' WHERE id=?', tuple(values.values())+(course_id,))
        return dict(get_course(c, course_id, active=False))


@app.delete('/api/courses/{course_id}', response_model=CourseRead, tags=['Курстар · CRUD'], summary='DELETE — курсты мұрағаттау (әкімші)', description='Өнім каталогтан алынады (active=false). Бұрынғы тапсырыстар, сабақтар және оқу нәтижелері сақталады. Қайта қосу: PATCH сұрауында active=true.')
def api_archive_course(request: Request, course_id: int):
    require_admin(request)
    with db() as c:
        get_course(c, course_id, active=False)
        c.execute('UPDATE courses SET active=0 WHERE id=?', (course_id,))
        return dict(get_course(c, course_id, active=False))
