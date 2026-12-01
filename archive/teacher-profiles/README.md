# Архив: личные анкеты преподавателей

С 2 декабря 2026 года главная страница mus.kz — сайт курсов подготовки к ЕНТ, а тест — по адресу `/probnik/`.
Личные анкеты Санжара Руслановича (математика) и Айгуль Келдыбаевны (русский язык и начальная школа)
сняты с сайта, но сохранены здесь без изменений.

На главной в блоке «Преподаватели» осталась только анкета Санжара Руслановича (без ссылки на BUKI и с ценами курсов ЕНТ); его фото `app/static/teacher.jpg` используется там. Страницы `/math/` и `/russian/` перенаправляют на главную.

| Файл | Что это | Где был |
|---|---|---|
| `templates/landing.html` | старая главная с двумя карточками преподавателей | `app/templates/landing.html` |
| `templates/home.html` | страницы направлений `/math/` и `/russian/` | `app/templates/home.html` |
| `app/public_pages.py` | курсы, цены и WhatsApp-ссылки этих страниц | `app/public_pages.py` |
| `static/teacher.jpg`, `static/teacher-aigul.jpg` | фотографии преподавателей | `app/static/` |
| `archived_test_public_static.py` | тесты старых страниц (переименованы, чтобы pytest их не запускал) | `tests/test_public_static.py` |

Папка `archive/` не копируется в публичную сборку (`scripts/build_public.py` берёт только `app/static`
и `public/probnik`), поэтому эти файлы не видны посетителям.

## Как вернуть анкеты

1. Скопировать `templates/home.html` в `app/templates/`, фото — в `app/static/`.
2. Вернуть из `app/public_pages.py` словари `COURSES`, `OFFERS` и функции `offers`, `subject_context`.
3. В `app/main.py` снова отдавать `home.html` на `/math/` и `/russian/` вместо перенаправления на главную.
4. В `scripts/build_public.py` снова собирать страницы `math` и `russian` шаблоном `home.html`.
5. Вернуть ссылки «Математика» и «Русский язык» в меню `app/templates/base.html`.
