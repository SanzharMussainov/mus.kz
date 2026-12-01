"""Public content of the MUS.KZ ENT preparation school.

Courses, prices and teachers live here, not in the cabinet database, so the public
site always shows exactly these offers. Events still come from the cabinet export.
The previous personal teacher pages are kept in archive/teacher-profiles/.
"""

TELEGRAM_URL = 'https://t.me/+XStYs5VgwLRmOTcy'
SIGNUP_FORM_URL = 'https://forms.gle/sQU8Ba7ngVowuxZM9'
PROBNIK_URL = '/probnik/'
REVIEW_DISCOUNT = 2000


def price_label(value):
    return f'{value:,}'.replace(',', ' ') + ' ₸'


COURSES = [
    dict(title='Профильная математика', symbol='∑', lessons='12 уроков в месяц', price=20000,
         text='Алгебра, функции, производная, геометрия и стереометрия. Разбираем задания всех типов ЕНТ, включая соответствие и несколько ответов.'),
    dict(title='Физика', symbol='F', lessons='12 уроков в месяц', price=20000,
         text='Механика, термодинамика, электричество, оптика и атомная физика. Учимся читать графики и схемы, как на экзамене.'),
    dict(title='Пакет из двух профильных', symbol='2', lessons='24 урока в месяц', price=37000,
         text='Математика и физика или математика и география. Выгоднее, чем два предмета по отдельности.', featured=True),
    dict(title='Математическая грамотность', symbol='%', lessons='8 уроков в месяц', price=12000,
         text='Проценты, диаграммы, таблицы и задачи из жизни. Обязательный предмет для всех профилей.'),
]

TEACHERS = [
    dict(name='Санжар', initial='С', subjects='Математика и физика'),
    dict(name='Ислам', initial='И', subjects='Математика'),
    dict(name='Ахметбек', initial='А', subjects='Математика, математическая грамотность, география'),
]

STEPS = [
    dict(title='Бесплатный пробник', text='Пройдите пробник ЕНТ онлайн: баллы и разбор ошибок появятся сразу.'),
    dict(title='Пробный урок', text='Бесплатное занятие с преподавателем: посмотрим ваши слабые темы и подберём группу.'),
    dict(title='Занятия в группе', text='Живые онлайн-уроки 2–3 раза в неделю по каждому предмету, записи всех уроков и домашние задания.'),
    dict(title='Пробник каждую неделю', text='По воскресеньям — пробник ЕНТ, по понедельникам — разбор. Видно, как растут баллы.'),
]


def courses():
    return [dict(c, price_label=price_label(c['price']),
                 review_label=price_label(c['price'] - REVIEW_DISCOUNT)) for c in COURSES]


def landing_context():
    return dict(courses=courses(), teachers=TEACHERS, steps=STEPS,
                telegram_url=TELEGRAM_URL, signup_url=SIGNUP_FORM_URL, probnik_url=PROBNIK_URL,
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
