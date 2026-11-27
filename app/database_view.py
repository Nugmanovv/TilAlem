"""Read-only database inspection for an authenticated site administrator."""
from fastapi import HTTPException
from . import db as database

TABLES = {
    'users':'Қолданушылар', 'courses':'Курс өнімдері', 'lessons':'Сабақтар',
    'questions':'Тест сұрақтары', 'orders':'Сатып алу тапсырыстары',
    'enrollments':'Курсқа қолжетімділік', 'attempts':'Тест нәтижелері',
    'completions':'Аяқталған сабақтар', 'sessions':'Кіру сессиялары',
    'login_attempts':'Кіру әрекеттері', 'password_resets':'Құпиясөзді қалпына келтіру',
    'recovery_requests':'Қалпына келтіру сұраулары', 'recovery_attempts':'Қалпына келтіру әрекеттері',
}
BUSINESS_TABLES = {'users','courses','lessons','questions','orders','enrollments','attempts','completions'}


def inspect_database(table='users', offset=0):
    if table not in TABLES:
        raise HTTPException(404, 'Кесте табылмады.')
    if not 0 <= offset <= 100000:
        raise HTTPException(400, 'Жазбаның бастапқы нөмірі дұрыс емес.')
    with database.db() as c:
        summaries = [{'name':name,'label':label,'count':c.execute('SELECT COUNT(*) FROM '+name).fetchone()[0]} for name,label in TABLES.items()]
        columns = [dict(row) for row in c.execute('PRAGMA table_info('+table+')')]
        foreign_keys = [dict(row) for row in c.execute('PRAGMA foreign_key_list('+table+')')]
        schema = c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()['sql']
        visible = [column['name'] for column in columns if column['name'] != 'password_hash'] if table in BUSINESS_TABLES else []
        # Names come from the fixed table allowlist and its actual SQLite schema.
        quoted = ', '.join('"'+name.replace('"','""')+'"' for name in visible)
        sql = 'SELECT '+quoted+' FROM "'+table+'" LIMIT 50 OFFSET '+str(offset)+';' if visible else ''
        rows = [dict(row) for row in c.execute(sql)] if sql else []
    count = next(item['count'] for item in summaries if item['name']==table)
    path = database.DB_PATH.resolve()
    return {'path':str(path),'size':path.stat().st_size,'tables':summaries,'table':table,'label':TABLES[table],
            'columns':columns,'foreign_keys':foreign_keys,'schema':schema,'visible':visible,'rows':rows,
            'query':sql,'offset':offset,'count':count,'has_next':offset+50<count,'service':not visible}
