"""Public content of the MUS.KZ ENT preparation school.

Courses, prices and teachers live here, not in the cabinet database, so the public
site always shows exactly these offers. Events still come from the cabinet export.
The previous personal teacher pages are kept in archive/teacher-profiles/.
"""
from urllib.parse import quote

TELEGRAM_URL = 'https://t.me/+XStYs5VgwLRmOTcy'
SIGNUP_FORM_URL = 'https://forms.gle/sQU8Ba7ngVowuxZM9'
PROBNIK_URL = '/probnik/'
REVIEW_DISCOUNT = 2000

# Sanzhar's personal teacher page (/math/) and his card on the home page.
# Aigul's page stays archived in archive/teacher-profiles/.
SANZHAR_WA = '77771102585'

SANZHAR_COURSES = [
    dict(title='Школьная математика', direction='Математика', symbol='∑', unit='5–11 класс',
         level='Школьная программа',
         description='Закрываем пробелы, разбираем текущие темы и готовимся к СОР и СОЧ. Алгебра, геометрия и текстовые задачи — понятно и по шагам.'),
    dict(title='Подготовка к ЕНТ', direction='Математика', symbol='ЕНТ', unit='10–11 класс',
         level='Профильная математика и грамотность',
         description='Разбираем все разделы ЕНТ, решаем задания в формате экзамена и пробные тесты на время с разбором ошибок.'),
]

SANZHAR_OFFERS = [
    dict(title='Занятия в группе', price=2500, place='Онлайн · Google Meet',
         text='Небольшая группа учеников с похожим уровнем: школьная математика или подготовка к ЕНТ.',
         wa=(SANZHAR_WA, 'Здравствуйте! Хочу записаться на групповые занятия по математике (2500 ₸/час).')),
    dict(title='Индивидуальные занятия', price=7000, place='Онлайн · Google Meet',
         text='Один на один, по личному плану: школьная программа, СОР/СОЧ или ЕНТ.',
         wa=(SANZHAR_WA, 'Здравствуйте! Хочу индивидуальные занятия по математике (7000 ₸/час).')),
]


def whatsapp(number, text):
    return f'https://wa.me/{number}?text={quote(text)}'


def sanzhar_offers():
    return [dict(o, price_label=price_label(o['price']), wa_url=whatsapp(*o['wa'])) for o in SANZHAR_OFFERS]


def subject_context(subject='math'):
    if subject != 'math':
        raise ValueError('Only the math page is published; the russian page is archived.')
    return dict(courses=SANZHAR_COURSES, offers=sanzhar_offers(), events=[], subject='math')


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
    return dict(courses=courses(), steps=STEPS, prices={'math': sanzhar_offers()},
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
