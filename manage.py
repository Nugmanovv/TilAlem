"""Create an administrator with an interactive password prompt."""
import getpass
import re
import sys
from app.db import db, init_db
from app.security import hash_password
from app.recovery import issue_reset, reset_url

if __name__ == '__main__':
    init_db()
    if sys.argv[1:] == ['reset-link']:
        identity = input('Қалпына келтірілетін логин немесе пошта: ').strip().lower()
        with db() as c:
            user = c.execute('SELECT id FROM users WHERE username=? COLLATE NOCASE OR email=? COLLATE NOCASE', (identity, identity)).fetchone()
            if not user:
                raise SystemExit('Тіркелгі табылмады.')
            raw = issue_reset(c, user['id'])
        print('Бір рет қолданылатын сілтеме, 30 минут жарамды:')
        print(reset_url(raw))
        raise SystemExit(0)
    name = input('Әкімшінің аты: ').strip()
    username = input('Өзіңіз таңдаған логин: ').strip().lower()
    email = input('Электрондық пошта: ').strip().lower()
    password = getpass.getpass('Құпиясөз (кемінде 8 таңба): ')
    if not 2<=len(name)<=80 or not re.fullmatch(r'[a-z0-9_.-]{3,32}',username) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or not 8<=len(password)<=128:
        raise SystemExit('Енгізілген деректер талапқа сай емес.')
    if password != getpass.getpass('Құпиясөзді қайталаңыз: '):
        raise SystemExit('Құпиясөздер сәйкес келмейді.')
    with db() as c:
        if c.execute('SELECT 1 FROM users WHERE email=? OR username=?',(email,username)).fetchone():
            raise SystemExit('Бұл пошта немесе логин тіркелген. Басқа мән қолданыңыз.')
        c.execute("INSERT INTO users(name,email,password_hash,role,username) VALUES(?,?,?,'admin',?)",(name,email,hash_password(password),username))
    print('Әкімші жасалды. /login бетіне кіріңіз.')
