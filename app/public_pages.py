"""Public content of the MUS.KZ ENT preparation school.

Courses, prices and teachers live here, not in the cabinet database, so the public
site always shows exactly these offers. Events still come from the cabinet export.
The previous personal teacher pages are kept in archive/teacher-profiles/.
"""
from urllib.parse import quote

TELEGRAM_URL = 'https://t.me/+iMzbFj1piQcwMTBi'
SIGNUP_FORM_URL = 'https://forms.gle/sQU8Ba7ngVowuxZM9'
PROBNIK_URL = '/probnik/'
# Prices are not shown on the site: visitors ask in Telegram or WhatsApp.
WHATSAPP_PHONE = '+7 777 110 25 85'
WHATSAPP_URL = 'https://wa.me/77771102585?text=' + quote('Здравствуйте! Хочу узнать цены на курсы MUS.KZ')
REVIEW_DISCOUNT = 2000
SITE_URL = 'https://mus-kz-public.onrender.com'

# Free tools on the public site: the main reason to visit, return and share.
FREE_TOOLS = (
    dict(href='/probnik/', sym='140', title='Пробник ЕНТ', text='Полный вариант в формате 2026 года: 5 предметов, таймер, баллы и слабые темы сразу после теста.'),
    dict(href='/trenazher/', sym='✓', title='Тренажёр по темам', text='Выберите тему — например, логарифмы — и решайте только её, с проверкой и объяснением.'),
    dict(href='/kalkulyator/', sym='Σ', title='Калькулятор баллов', text='Введите баллы по предметам и узнайте сумму и пройдены ли пороги ЕНТ.'),
    dict(href='/predmety/', sym='8', title='Предметы ЕНТ', text='Формат, темы и задания с решениями по каждому предмету.'),
    dict(href='/zadacha-dnya/', sym='!', title='Задача дня', text='Каждый день новая задача ЕНТ с решением и разбором типичных ошибок.'),
)

FAQ = (
    ('Как проходят занятия?', 'Живые онлайн-уроки по 1 часу в небольших группах в Google Meet. Записи всех уроков остаются у учеников, домашние задания проверяет преподаватель.'),
    ('Для кого курсы?', 'Для учеников 10–11 классов, которые готовятся к ЕНТ. Профили: математика и физика, математика и география, математика и информатика, география и английский язык. Историю Казахстана, математическую грамотность и грамотность чтения сдают все.'),
    ('На каком языке обучение?', 'На русском языке.'),
    ('Сколько стоит обучение?', 'Цены и скидки зависят от набора предметов. Напишите нам в WhatsApp +7 777 110 25 85 или в Telegram-канал — ответим и подберём курс. Первый урок бесплатный.'),
    ('Пробник ЕНТ платный?', 'Нет, пробник бесплатный для всех. Он в формате ЕНТ 2026 года, баллы и разбор ошибок появляются сразу после теста.'),
    ('Как записаться на пробный урок?', 'Заполните форму записи или напишите в WhatsApp. Преподаватель свяжется с вами и подберёт время.'),
)


def price_label(value):
    return f'{value:,}'.replace(',', ' ') + ' ₸'


COURSES = [
    dict(title='Профильная математика', symbol='∑', lessons='12 уроков по 1 часу в месяц', price=20000, tutors=('sanzhar', 'islam', 'akhmetbek'),
         text='Алгебра, функции, производная, геометрия и стереометрия. Разбираем задания всех типов ЕНТ, включая соответствие и несколько ответов.'),
    dict(title='Физика', symbol='F', lessons='12 уроков по 1 часу в месяц', price=20000, tutors=('sanzhar', 'islam'),
         text='Механика, термодинамика, электричество, оптика и атомная физика. Учимся читать графики и схемы, как на экзамене.'),
    dict(title='Информатика', symbol='</>', lessons='12 уроков по 1 часу в месяц', price=20000, tutors=('aiym',),
         text='Системы счисления, логика, алгоритмы и блок-схемы, Python, электронные таблицы и сети. Решаем задачи в формате ЕНТ.'),
    dict(title='Английский язык', symbol='En', lessons='12 уроков по 1 часу в месяц', price=20000, tutors=('aiym',),
         text='Грамматика, лексика и работа с текстом: времена, Passive, Reported speech, Conditionals. Задания с таблицами и диаграммами, как на экзамене.'),
    dict(title='Пакет из двух профильных', symbol='2', lessons='24 урока по 1 часу в месяц', price=37000, tutors=('sanzhar', 'islam', 'aiym', 'akhmetbek'),
         text='Математика и физика, математика и география, математика и информатика или география и английский. Выгоднее, чем два предмета по отдельности.'),
    dict(title='Всё в одном', symbol='ЕНТ', lessons='40 уроков по 1 часу в месяц', price=55000, tutors=(),
         text='Два профильных предмета, математическая грамотность и история Казахстана — вся подготовка к ЕНТ. Выгоднее, чем брать предметы по отдельности.', featured=True),
    dict(title='История Казахстана', symbol='KZ', lessons='8 уроков по 1 часу в месяц', price=12000, tutors=('aiym',),
         text='Обязательный предмет для всех: периоды, даты, личности и работа с историческим текстом. 20 заданий на ЕНТ.'),
    dict(title='Математическая грамотность', symbol='%', lessons='8 уроков по 1 часу в месяц', price=12000, tutors=('sanzhar', 'islam', 'akhmetbek'),
         text='Проценты, диаграммы, таблицы и задачи из жизни. Обязательный предмет для всех профилей.'),
]

STEPS = [
    dict(title='Бесплатный пробник', text='Пройдите пробник ЕНТ онлайн: баллы и разбор ошибок появятся сразу.'),
    dict(title='Пробный урок', text='Бесплатное занятие с преподавателем: посмотрим ваши слабые темы и подберём группу.'),
    dict(title='Занятия в группе', text='Живые онлайн-уроки по 1 часу 2–3 раза в неделю по каждому предмету, записи всех уроков и домашние задания.'),
    dict(title='Пробник каждую неделю', text='По воскресеньям — пробник ЕНТ, по понедельникам — разбор. Видно, как растут баллы.'),
]


def courses():
    return [dict(c, price_label=price_label(c['price']),
                 review_label=price_label(c['price'] - REVIEW_DISCOUNT)) for c in COURSES]


# Compact catalogue on the home page: courses grouped, one short line each.
COURSE_GROUPS = [
    dict(title='Профильные предметы', meta='12 уроков в месяц',
         items=('Профильная математика', 'Физика', 'Информатика', 'Английский язык')),
    dict(title='Для всех профилей', meta='8 уроков в месяц',
         items=('История Казахстана', 'Математическая грамотность')),
    dict(title='Пакеты', meta='выгоднее', dark=True,
         note='В любой курс входят пробник ЕНТ каждую неделю, записи уроков и проверка домашки.',
         items=('Пакет из двух профильных', 'Всё в одном')),
]
COURSE_SHORT = {
    'Профильная математика': ('Математика', 'Алгебра, функции, производная, геометрия'),
    'Физика': ('Физика', 'Механика, электричество, оптика, графики'),
    'Информатика': ('Информатика', 'Python, логика, системы счисления'),
    'Английский язык': ('Английский язык', 'Грамматика, лексика, тексты и диаграммы'),
    'История Казахстана': ('История Казахстана', 'Периоды, даты, личности, источники'),
    'Математическая грамотность': ('Мат. грамотность', 'Проценты, диаграммы, задачи из жизни'),
    'Пакет из двух профильных': ('Два профильных', 'Мат+физ, мат+гео, мат+инф или гео+англ · 24 урока'),
    'Всё в одном': ('Всё в одном', '2 профильных + мат. грамотность + история · 40 уроков'),
}


def course_groups():
    by_title = {c['title']: c for c in courses()}
    return [dict(g, courses=[dict(by_title[t], name=COURSE_SHORT[t][0], short=COURSE_SHORT[t][1]) for t in g['items']])
            for g in COURSE_GROUPS]


def teacher_courses(tutor):
    return [c for c in courses() if tutor in c['tutors']]


def jsonld():
    """Structured data for search engines: the school and its FAQ. Safe to embed in <script>."""
    import json
    org = {'@context': 'https://schema.org', '@type': 'EducationalOrganization', 'name': 'MUS.KZ',
           'description': 'Онлайн-школа подготовки к ЕНТ: живые уроки в небольших группах, пробник ЕНТ каждую неделю.',
           'url': SITE_URL + '/', 'logo': SITE_URL + '/static/logo.svg', 'telephone': WHATSAPP_PHONE,
           'areaServed': 'KZ', 'sameAs': [TELEGRAM_URL]}
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    # Escape "<" so the JSON can never close the surrounding <script> element.
    return [json.dumps(x, ensure_ascii=False).replace('<', '\\u003c') for x in (org, faq)]


def landing_context():
    return dict(courses=courses(), course_groups=course_groups(), steps=STEPS,
                sanzhar_courses=teacher_courses('sanzhar'), aiym_courses=teacher_courses('aiym'),
                telegram_url=TELEGRAM_URL, signup_url=SIGNUP_FORM_URL, probnik_url=PROBNIK_URL,
                whatsapp_url=WHATSAPP_URL, whatsapp_phone=WHATSAPP_PHONE,
                site_url=SITE_URL, free_tools=FREE_TOOLS, faq=FAQ, jsonld=jsonld(),
                review_discount=price_label(REVIEW_DISCOUNT), subject='ent')


# Kept for compatibility with the cabinet export (courses/groups by direction).
def matches(direction, subject):
    value = (direction or '').casefold()
    words = ('русск', 'литератур', 'начальн', 'подготовка к школе', 'памят', 'чтен') if subject == 'russian' else ('математ', 'программ', 'python', 'java', 'информат', 'алгебр', 'геометр')
    return any(word in value for word in words)


def page_data(data, subject):
    return dict(courses=[c for c in data['courses'] if matches(c['direction'], subject)],
                groups=[g for g in data['groups'] if matches(g.get('direction', ''), subject)],
                events=[], subject=subject)
