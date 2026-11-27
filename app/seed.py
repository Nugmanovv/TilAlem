import json

def seed(c):
    courses = [
      ('Ағылшын тіліне алғашқы қадам','Ағылшын','A1','Күнделікті қарым-қатынасқа қажетті сөздер мен қарапайым сөйлемдерді меңгеріңіз. Сәлемдесу, танысу және отбасы туралы сөйлесуге арналған бастапқы курс.',14900,8),
      ('Түрік тілінде сөйлесейік','Түрік','A1','Түрік тілінің алғашқы сөздерімен танысыңыз. Сәлемдесу мен күнделікті сұрақтарды қысқа сабақтар және тапсырмалар арқылы үйреніңіз.',12900,6),
      ('Неміс тілінің негіздері','Неміс','A1','Неміс тілінде танысу, есімдіктер мен қарапайым етістіктерді қолдану. Жаңа сөздерді тапсырмада бекітіңіз.',16900,8),
    ]
    for row in courses:
        c.execute('INSERT INTO courses(title,language,level,description,price,weeks) VALUES(?,?,?,?,?,?)', row)
    lessons = [
      (1,'Hello! Танысу','Hello — Сәлем!\nGood morning — Қайырлы таң!\nMy name is Aida — Менің атым Айда.\nWhat is your name? — Сенің атың кім?\n\nМысал диалог:\n— Hello! My name is Aida.\n— Hi, Aida! I am Sam. Nice to meet you.\n— Nice to meet you too.\n\nI am тіркесі «Мен ...» мағынасында қолданылады. Ауызекі тілде I’m деп қысқартуға болады.',1,
       [('«Қайырлы таң» ағылшынша қалай айтылады?',['Good morning','Good night','Thank you','Goodbye'],0,'Good morning — таңертең айтылатын сәлемдесу.'),('«Менің атым Айда» аудармасын таңдаңыз.',['My name is Aida','Your name is Aida','She is a teacher','I am fine'],0,'My name is ... тіркесі өз атыңызды таныстыруға қолданылады.'),('Nice to meet you тіркесінің мағынасы қандай?',['Кешіріңіз','Танысқаныма қуаныштымын','Сау болыңыз','Қайырлы түн'],1,'Бұл тіркес алғаш танысқанда айтылады.')]),
      (1,'My family Отбасым','Family — отбасы\nMother — ана\nFather — әке\nSister — әпке немесе қарындас\nBrother — аға немесе іні\n\nThis is my mother — Бұл менің анам.\nI have a brother — Менің ағам немесе інім бар.\n\nMy тәуелдік сөзі зат есімнің алдына қойылады: my family, my sister. I have тіркесі бір нәрсенің бар екенін білдіреді.',2,
       [('Mother сөзінің мағынасы қандай?',['Әке','Ана','Аға','Дос'],1,'Mother — ана.'),('«Менің отбасым» тіркесін таңдаңыз.',['My school','Your name','My family','His friend'],2,'My — менің, family — отбасы.')]),
      (2,'Merhaba Сәлемдесу','Merhaba — Сәлем!\nGünaydın — Қайырлы таң!\nİyi akşamlar — Қайырлы кеш!\nBenim adım Aida — Менің атым Айда.\nNasılsın? — Қалың қалай?\nİyiyim — Жақсымын.\n\nТүрік тіліндегі ı және i — екі бөлек әріп. Жаңа сөздерді жазғанда әріптердің нүктесіне назар аударыңыз.',1,
       [('Merhaba сөзі нені білдіреді?',['Рақмет','Сәлем','Иә','Жоқ'],1,'Merhaba — сәлемдесу сөзі.'),('«Қалың қалай?» аудармасын таңдаңыз.',['Nasılsın?','Günaydın','Hoşça kal','Teşekkürler'],0,'Nasılsın? — таныс адамнан халін сұрау.')]),
      (2,'Sayılar Сандар','Bir — бір\nİki — екі\nÜç — үш\nDört — төрт\nBeş — бес\n\nBir kitap — бір кітап. İki elma — екі алма. Түрік тілінде саннан кейінгі зат есім әдетте жекеше түрде қолданылады.',2,
       [('Үш саны түрікше қалай жазылады?',['Bir','İki','Üç','Beş'],2,'Üç — үш.'),('İki elma тіркесінің мағынасы қандай?',['Бір кітап','Екі алма','Бес күн','Үш үй'],1,'İki — екі, elma — алма.')]),
      (3,'Hallo Танысу','Hallo — Сәлем!\nGuten Morgen — Қайырлы таң!\nIch heiße Aida — Менің атым Айда.\nWie heißt du? — Сенің атың кім?\nDanke — Рақмет.\n\nНеміс тілінде зат есімдер бас әріппен жазылады. Мысалы: der Name, die Familie. Алғашқы сабақта сөздерді тіркес түрінде есте сақтаңыз.',1,
       [('«Қайырлы таң» тіркесін таңдаңыз.',['Danke','Guten Morgen','Gute Nacht','Bitte'],1,'Guten Morgen — таңғы сәлемдесу.'),('Ich heiße Aida нені білдіреді?',['Мен мұғаліммін','Менің атым Айда','Менде кітап бар','Сәлем'],1,'Ich heiße ... арқылы атыңызды айтасыз.')]),
      (3,'Zahlen Сандар','Eins — бір\nZwei — екі\nDrei — үш\nVier — төрт\nFünf — бес\n\nIch habe zwei Bücher — Менде екі кітап бар. Сан мен зат есімді бірге айтып жаттығыңыз.',2,
       [('Zwei санының мәні қандай?',['Бір','Екі','Үш','Бес'],1,'Zwei — екі.'),('Бес саны немісше қалай айтылады?',['Vier','Drei','Eins','Fünf'],3,'Fünf — бес.')]),
    ]
    for course_id,title,content,pos,questions in lessons:
        lesson_id = c.execute('INSERT INTO lessons(course_id,title,content,position) VALUES(?,?,?,?)',(course_id,title,content,pos)).lastrowid
        for prompt,options,answer,explanation in questions:
            c.execute('INSERT INTO questions(lesson_id,prompt,options,answer,explanation) VALUES(?,?,?,?,?)',(lesson_id,prompt,json.dumps(options,ensure_ascii=False),answer,explanation))
