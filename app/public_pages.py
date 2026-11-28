"""Curated public courses and prices for the subject pages.

Courses and prices live here, not in the cabinet database, so the public site
always shows exactly these offers. Events still come from the cabinet export.
"""
from urllib.parse import quote

SANZHAR_WA = '77771102585'
AIGUL_WA = '77012562010'


def whatsapp(number, text):
    return f'https://wa.me/{number}?text={quote(text)}'


def price_label(value):
    return f'{value:,}'.replace(',', ' ') + ' ₸'


COURSES = {
    'math': [
        dict(title='Школьная математика', direction='Математика', symbol='∑', unit='5–11 класс',
             level='Школьная программа',
             description='Закрываем пробелы, разбираем текущие темы и готовимся к СОР и СОЧ. Алгебра, геометрия и текстовые задачи — понятно и по шагам.'),
        dict(title='Подготовка к ЕНТ', direction='Математика', symbol='ЕНТ', unit='10–11 класс',
             level='Профильная математика и грамотность',
             description='Разбираем все разделы ЕНТ, решаем задания в формате экзамена и пробные тесты на время с разбором ошибок.'),
    ],
    'russian': [
        dict(title='Русский язык и литература', direction='Русский язык', symbol='Аа', unit='дети и взрослые',
             level='Грамматика и чтение',
             description='Орфография и пунктуация, развитие речи, сочинения и читательская грамотность. Занятия и для иностранцев, изучающих русский язык.'),
        dict(title='Начальная школа', direction='Начальная школа', symbol='1–4', unit='класс',
             level='Чтение, письмо, счёт',
             description='Помогаем младшим школьникам уверенно читать, грамотно писать и не отставать от программы.'),
        dict(title='Подготовка к школе', direction='Подготовка к школе', symbol='5–6', unit='лет',
             level='Дошкольникам',
             description='Буквы и звуки, первое чтение, развитие речи и внимания — чтобы ребёнок пришёл в первый класс готовым.'),
    ],
}

OFFERS = {
    'math': [
        dict(title='Занятия в группе', price=2500, place='Онлайн · Google Meet',
             text='Небольшая группа учеников с похожим уровнем: школьная математика или подготовка к ЕНТ.',
             wa=(SANZHAR_WA, 'Здравствуйте! Хочу записаться на групповые занятия по математике (2500 ₸/час).')),
        dict(title='Индивидуальные занятия', price=7000, place='Онлайн · Google Meet',
             text='Один на один, по личному плану: школьная программа, СОР/СОЧ или ЕНТ.',
             wa=(SANZHAR_WA, 'Здравствуйте! Хочу индивидуальные занятия по математике (7000 ₸/час).')),
    ],
    'russian': [
        dict(title='Офлайн-занятия в Астане', price=8000, place='Очно · Астана',
             text='Индивидуальное занятие лицом к лицу. Место и время согласуем в WhatsApp.',
             wa=(AIGUL_WA, 'Здравствуйте, Айгуль Келдыбаевна! Хочу записаться на офлайн-занятия в Астане (8000 ₸/час).')),
        dict(title='Онлайн-занятия', price=7000, place='Онлайн · Google Meet',
             text='Индивидуальное занятие из дома — для любого города, для детей и взрослых.',
             wa=(AIGUL_WA, 'Здравствуйте, Айгуль Келдыбаевна! Хочу записаться на онлайн-занятия (7000 ₸/час).')),
    ],
}


def offers(subject):
    return [dict(o, price_label=price_label(o['price']), wa_url=whatsapp(*o['wa'])) for o in OFFERS[subject]]


def subject_context(subject):
    return dict(courses=COURSES[subject], offers=offers(subject), events=[], subject=subject)


def landing_context():
    return dict(prices={s: offers(s) for s in OFFERS})


# Kept for compatibility with the cabinet export (courses/groups by direction).
def matches(direction, subject):
    value = (direction or '').casefold()
    words = ('русск', 'литератур', 'начальн', 'подготовка к школе', 'памят', 'чтен') if subject == 'russian' else ('математ', 'программ', 'python', 'java', 'информат', 'алгебр', 'геометр')
    return any(word in value for word in words)


def page_data(data, subject):
    return dict(courses=[c for c in data['courses'] if matches(c['direction'], subject)],
                groups=[g for g in data['groups'] if matches(g.get('direction', ''), subject)],
                events=[], subject=subject)
