"""
seed_data.py — Заполнение базы данных реалистичными русскими данными.
Запуск: python seed_data.py
"""

import sqlite3
import os
import random
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), 'library.db')

# ─── Жанры (8) ────────────────────────────────────────────────────
GENRES = [
    'Роман', 'Фантастика', 'Детектив', 'История',
    'Поэзия', 'Повесть', 'Приключения', 'Классика',
]

# ─── Книги (20) ───────────────────────────────────────────────────
# (title, author, genre_name, deposit, rental_price, total_copies)
BOOKS = [
    ('Мастер и Маргарита',                  'Булгаков М.А.',       'Роман',        500, 50, 3),
    ('Преступление и наказание',            'Достоевский Ф.М.',    'Классика',     600, 60, 2),
    ('Война и мир',                         'Толстой Л.Н.',        'Роман',        800, 80, 2),
    ('Анна Каренина',                       'Толстой Л.Н.',        'Роман',        700, 70, 2),
    ('Идиот',                               'Достоевский Ф.М.',    'Классика',     550, 55, 1),
    ('Евгений Онегин',                      'Пушкин А.С.',         'Поэзия',       400, 40, 3),
    ('Мёртвые души',                        'Гоголь Н.В.',         'Классика',     450, 45, 2),
    ('Тихий Дон',                           'Шолохов М.А.',        'Роман',        650, 65, 2),
    ('Двенадцать стульев',                  'Ильф И., Петров Е.',  'Роман',        350, 35, 3),
    ('Пикник на обочине',                   'Стругацкий А., Стругацкий Б.', 'Фантастика', 400, 40, 2),
    ('Солярис',                             'Лем С.',              'Фантастика',   380, 38, 2),
    ('Детство. Отрочество. Юность',         'Толстой Л.Н.',        'Повесть',      420, 42, 1),
    ('Записки охотника',                    'Тургенев И.С.',       'Классика',     430, 43, 1),
    ('Капитанская дочка',                   'Пушкин А.С.',         'История',      360, 36, 2),
    ('Ревизор',                             'Гоголь Н.В.',         'Классика',     300, 30, 2),
    ('Белая гвардия',                       'Булгаков М.А.',       'Роман',        480, 48, 2),
    ('Дети Арбата',                         'Рыбаков А.Н.',        'История',      500, 50, 1),
    ('Угрюм-река',                          'Шишков В.Я.',         'Роман',        520, 52, 1),
    ('Три мушкетёра',                       'Дюма А.',             'Приключения',  450, 45, 3),
    ('Граф Монте-Кристо',                   'Дюма А.',             'Приключения',  600, 60, 2),
]

# ─── Читатели (18) ────────────────────────────────────────────────
# (surname, name, patronymic, address, phone)
READERS = [
    ('Иванов',      'Иван',       'Иванович',   'ул. Ленина, д. 12, кв. 5',         '+7 (495) 123-45-67'),
    ('Петрова',     'Мария',      'Сергеевна',  'пр. Мира, д. 8, кв. 14',           '+7 (495) 234-56-78'),
    ('Сидоров',     'Алексей',    'Петрович',   'ул. Садовая, д. 3, кв. 22',        '+7 (812) 345-67-89'),
    ('Кузнецова',   'Елена',      'Владимировна','ул. Пушкина, д. 7, кв. 1',        '+7 (495) 456-78-90'),
    ('Смирнов',     'Дмитрий',    'Андреевич',  'пр. Ленина, д. 45, кв. 3',        '+7 (812) 567-89-01'),
    ('Попова',      'Ольга',      'Николаевна', 'ул. Гагарина, д. 19, кв. 8',      '+7 (495) 678-90-12'),
    ('Козлов',      'Андрей',     'Викторович', 'ул. Советская, д. 2, кв. 17',     '+7 (495) 789-01-23'),
    ('Новикова',    'Татьяна',    'Александровна','пер. Тихий, д. 6, кв. 4',       '+7 (812) 890-12-34'),
    ('Морозов',     'Сергей',     'Геннадьевич','ул. Рабочая, д. 34, кв. 12',      '+7 (495) 901-23-45'),
    ('Волкова',     'Наталья',    'Игоревна',   'ул. Цветочная, д. 11, кв. 6',     '+7 (495) 012-34-56'),
    ('Лебедев',     'Михаил',     'Романович',  'бул. Комсомольский, д. 15, кв. 9','+7 (812) 123-45-60'),
    ('Соколова',    'Анастасия',  'Дмитриевна', 'ул. Молодёжная, д. 5, кв. 2',    '+7 (495) 234-56-71'),
    ('Зайцев',      'Павел',      'Олегович',   'пр. Победы, д. 27, кв. 18',       '+7 (495) 345-67-82'),
    ('Орлова',      'Светлана',   'Васильевна', 'ул. Лесная, д. 9, кв. 7',        '+7 (812) 456-78-93'),
    ('Яковлев',     'Николай',    'Борисович',  'ул. Октябрьская, д. 1, кв. 11',   '+7 (495) 567-89-04'),
    ('Макарова',    'Ирина',      'Юрьевна',    'ул. Первомайская, д. 23, кв. 5',  '+7 (495) 678-90-15'),
    ('Захаров',     'Роман',      'Степанович', 'ул. Красная, д. 16, кв. 3',       '+7 (812) 789-01-26'),
    ('Фёдорова',    'Валерия',    'Михайловна', 'ул. Заречная, д. 4, кв. 20',      '+7 (495) 890-12-37'),
]


def random_date(start_days_ago: int, end_days_ago: int = 0) -> str:
    delta = random.randint(end_days_ago, start_days_ago)
    return (date.today() - timedelta(days=delta)).isoformat()


def seed(db_path: str = DB_PATH):
    # Гарантируем что схема создана
    from database import Database
    Database(db_path)
    print(f"База данных: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row

    # ── Очищаем все таблицы ──────────────────────────────────────
    print("Очищаем таблицы...")
    conn.executescript("""
        DELETE FROM returns;
        DELETE FROM rentals;
        DELETE FROM readers;
        DELETE FROM books;
        DELETE FROM genres;
        DELETE FROM sqlite_sequence WHERE name IN
            ('returns','rentals','readers','books','genres');
    """)
    conn.commit()

    # ── Жанры ────────────────────────────────────────────────────
    print("Вставляем жанры...")
    genre_ids = {}
    for name in GENRES:
        cur = conn.execute("INSERT INTO genres(name) VALUES (?)", (name,))
        genre_ids[name] = cur.lastrowid
    conn.commit()
    print(f"  Жанров: {len(genre_ids)}")

    # ── Книги ─────────────────────────────────────────────────────
    print("Вставляем книги...")
    book_ids = []
    for title, author, genre_name, deposit, rental_price, copies in BOOKS:
        gid = genre_ids.get(genre_name)
        cur = conn.execute(
            "INSERT INTO books(title,author,genre_id,deposit,rental_price,total_copies) VALUES (?,?,?,?,?,?)",
            (title, author, gid, deposit, rental_price, copies)
        )
        book_ids.append(cur.lastrowid)
    conn.commit()
    print(f"  Книг: {len(book_ids)}")

    # ── Читатели ──────────────────────────────────────────────────
    print("Вставляем читателей...")
    reader_ids = []
    for surname, name, patronymic, address, phone in READERS:
        cur = conn.execute(
            "INSERT INTO readers(surname,name,patronymic,address,phone) VALUES (?,?,?,?,?)",
            (surname, name, patronymic, address, phone)
        )
        reader_ids.append(cur.lastrowid)
    conn.commit()
    print(f"  Читателей: {len(reader_ids)}")

    # ── Выдачи (rentals) ─────────────────────────────────────────
    # Генерируем ~20 выдач: часть уже возвращена, часть на руках, часть просрочена
    print("Вставляем выдачи...")
    rental_ids = []
    used = set()  # (book_id, reader_id) чтобы не дублировать активные выдачи

    scenarios = [
        # (issue_days_ago, duration_days, returned)
        (90, 14, True),   # давно возвращена
        (80, 14, True),
        (70, 10, True),
        (65, 21, True),
        (60, 14, True),
        (55, 14, True),
        (50, 10, True),
        (45, 14, True),
        (40, 7,  True),
        (35, 14, True),
        (30, 14, True),
        (25, 14, True),
        (20, 14, True),   # возвращена
        (15, 30, False),  # на руках, ещё не просрочена
        (12, 30, False),
        (10, 30, False),
        (7,  30, False),
        (5,  30, False),
        (40, 14, False),  # просрочена (выдана 40 дней назад, срок 14 дней)
        (35, 7,  False),  # просрочена
    ]

    for i, (issue_ago, duration, returned) in enumerate(scenarios):
        bid = random.choice(book_ids)
        rid = random.choice(reader_ids)

        issue_date = (date.today() - timedelta(days=issue_ago)).isoformat()
        expected   = (date.today() - timedelta(days=issue_ago - duration)).isoformat()

        cur = conn.execute(
            "INSERT INTO rentals(book_id,reader_id,issue_date,expected_return,returned) VALUES (?,?,?,?,?)",
            (bid, rid, issue_date, expected, 1 if returned else 0)
        )
        rental_ids.append((cur.lastrowid, returned, issue_ago, duration, bid))

    conn.commit()
    print(f"  Выдач: {len(rental_ids)}")

    # ── Возвраты (returns) ────────────────────────────────────────
    print("Вставляем возвраты...")
    returns_count = 0
    for rental_id, returned, issue_ago, duration, bid in rental_ids:
        if returned:
            # Реальная дата возврата — issue_date + duration + небольшой случайный сдвиг
            actual_delta = duration + random.randint(0, 3)
            return_date = (date.today() - timedelta(days=issue_ago - actual_delta)).isoformat()
            # Берём rental_price из БД
            row = conn.execute("SELECT rental_price FROM books WHERE id=?", (bid,)).fetchone()
            amount = row['rental_price'] if row else 0.0
            conn.execute(
                "INSERT INTO returns(rental_id, return_date, amount_paid) VALUES (?,?,?)",
                (rental_id, return_date, amount)
            )
            returns_count += 1

    conn.commit()
    print(f"  Возвратов: {returns_count}")

    # ── Итоговая статистика ───────────────────────────────────────
    print()
    print("─" * 40)
    print("Итоговая статистика:")
    for table in ('genres', 'books', 'readers', 'rentals', 'returns'):
        cnt = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:10s}: {cnt} записей")

    total_rev = conn.execute("SELECT COALESCE(SUM(amount_paid),0) FROM returns").fetchone()[0]
    active    = conn.execute("SELECT COUNT(*) FROM rentals WHERE returned=0").fetchone()[0]
    overdue   = conn.execute(
        "SELECT COUNT(*) FROM rentals WHERE returned=0 AND expected_return < ?",
        (date.today().isoformat(),)
    ).fetchone()[0]
    print(f"  Выручка   : {total_rev:.2f} ₽")
    print(f"  На руках  : {active} книг")
    print(f"  Просрочено: {overdue} выдач")
    print("─" * 40)
    print("✅ База данных успешно заполнена!")

    conn.close()


if __name__ == '__main__':
    seed()
