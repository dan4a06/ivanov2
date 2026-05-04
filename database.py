"""
database.py — Модуль для работы с базой данных SQLite.
5 таблиц:
  1. genres   — Жанры
  2. books    — Книги (залог, стоимость проката)
  3. readers  — Читатели
  4. rentals  — Выданные книги
  5. returns  — Факты возврата (финансовая история)
"""

import sqlite3

DB_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS genres (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS books (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    author          TEXT NOT NULL,
    genre_id        INTEGER REFERENCES genres(id) ON UPDATE CASCADE ON DELETE SET NULL,
    deposit         REAL NOT NULL DEFAULT 0,
    rental_price    REAL NOT NULL DEFAULT 0,
    total_copies    INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS readers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    surname     TEXT NOT NULL,
    name        TEXT NOT NULL,
    patronymic  TEXT NOT NULL DEFAULT '',
    address     TEXT NOT NULL DEFAULT '',
    phone       TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS rentals (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id         INTEGER NOT NULL REFERENCES books(id) ON UPDATE CASCADE ON DELETE CASCADE,
    reader_id       INTEGER NOT NULL REFERENCES readers(id) ON UPDATE CASCADE ON DELETE CASCADE,
    issue_date      TEXT NOT NULL,
    expected_return TEXT NOT NULL,
    returned        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS returns (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    rental_id   INTEGER NOT NULL REFERENCES rentals(id) ON UPDATE CASCADE ON DELETE CASCADE,
    return_date TEXT NOT NULL,
    amount_paid REAL NOT NULL DEFAULT 0
);
"""

SAMPLE_DATA = """
INSERT OR IGNORE INTO genres(name) VALUES ('Роман'),('Фантастика'),('Детектив'),('История'),('Поэзия');

INSERT OR IGNORE INTO books(title, author, genre_id, deposit, rental_price, total_copies) VALUES
  ('Мастер и Маргарита',               'Булгаков М.А.',   1, 500.0, 50.0, 2),
  ('Война и мир',                      'Толстой Л.Н.',    1, 800.0, 80.0, 1),
  ('1984',                             'Оруэлл Дж.',      2, 400.0, 40.0, 3),
  ('Убийство в Восточном экспрессе',   'Кристи А.',       3, 350.0, 35.0, 2),
  ('История государства Российского',  'Карамзин Н.М.',   4, 600.0, 60.0, 1);

INSERT OR IGNORE INTO readers(surname, name, patronymic, address, phone) VALUES
  ('Иванов',  'Иван',    'Иванович',  'ул. Ленина, 1',  '555-0001'),
  ('Петрова', 'Мария',   'Сергеевна', 'ул. Мира, 5',    '555-0002'),
  ('Сидоров', 'Алексей', 'Петрович',  'пр. Победы, 12', '555-0003');
"""


class Database:
    def __init__(self, db_path: str = 'library.db'):
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self._init_db()

    # ─────────────────────── соединение ───────────────────────────

    def _get_conn(self) -> sqlite3.Connection:
        """
        Для файловой БД каждый раз создаём новое соединение.
        Для :memory: держим одно живое соединение на весь lifetime объекта.
        """
        if self.db_path == ':memory:':
            if self._conn is None:
                self._conn = sqlite3.connect(':memory:', check_same_thread=False)
                self._conn.execute("PRAGMA foreign_keys = ON")
                self._conn.row_factory = sqlite3.Row
            return self._conn
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_conn()
        conn.executescript(DB_SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM genres").fetchone()[0] == 0:
            conn.executescript(SAMPLE_DATA)
        conn.commit()
        if self.db_path != ':memory:':
            conn.close()

    def _fetch_all(self, sql: str, params: tuple = ()) -> list:
        """SELECT → список строк (все данные читаем до закрытия соединения)."""
        conn = self._get_conn()
        try:
            rows = conn.execute(sql, params).fetchall()
        finally:
            if self.db_path != ':memory:':
                conn.close()
        return rows

    def _fetch_one(self, sql: str, params: tuple = ()):
        """SELECT → одна строка или None."""
        conn = self._get_conn()
        try:
            row = conn.execute(sql, params).fetchone()
        finally:
            if self.db_path != ':memory:':
                conn.close()
        return row

    def _write(self, sql: str, params: tuple = ()) -> int:
        """INSERT / UPDATE / DELETE → lastrowid."""
        conn = self._get_conn()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.lastrowid or 0
        finally:
            if self.db_path != ':memory:':
                conn.close()

    # ─────────────────────────── GENRES ───────────────────────────

    def get_genres(self) -> list:
        return self._fetch_all("SELECT * FROM genres ORDER BY name")

    def add_genre(self, name: str) -> int:
        return self._write("INSERT INTO genres(name) VALUES (?)", (name,))

    def update_genre(self, genre_id: int, name: str):
        self._write("UPDATE genres SET name=? WHERE id=?", (name, genre_id))

    def delete_genre(self, genre_id: int):
        self._write("DELETE FROM genres WHERE id=?", (genre_id,))

    # ─────────────────────────── BOOKS ────────────────────────────

    def get_books(self) -> list:
        return self._fetch_all("""
            SELECT b.*, g.name AS genre_name
            FROM books b
            LEFT JOIN genres g ON b.genre_id = g.id
            ORDER BY b.title
        """)

    def get_book(self, book_id: int):
        return self._fetch_one("""
            SELECT b.*, g.name AS genre_name
            FROM books b
            LEFT JOIN genres g ON b.genre_id = g.id
            WHERE b.id = ?
        """, (book_id,))

    def add_book(self, title: str, author: str, genre_id, deposit: float,
                 rental_price: float, total_copies: int = 1) -> int:
        return self._write(
            "INSERT INTO books(title,author,genre_id,deposit,rental_price,total_copies) VALUES (?,?,?,?,?,?)",
            (title, author, genre_id, deposit, rental_price, total_copies)
        )

    def update_book(self, book_id: int, title: str, author: str, genre_id,
                    deposit: float, rental_price: float, total_copies: int):
        self._write(
            "UPDATE books SET title=?,author=?,genre_id=?,deposit=?,rental_price=?,total_copies=? WHERE id=?",
            (title, author, genre_id, deposit, rental_price, total_copies, book_id)
        )

    def delete_book(self, book_id: int):
        self._write("DELETE FROM books WHERE id=?", (book_id,))

    def available_copies(self, book_id: int) -> int:
        """Количество доступных (не выданных) экземпляров."""
        row = self._fetch_one("SELECT total_copies FROM books WHERE id=?", (book_id,))
        if not row:
            return 0
        rented = self._fetch_one(
            "SELECT COUNT(*) AS cnt FROM rentals WHERE book_id=? AND returned=0",
            (book_id,)
        )
        return row['total_copies'] - (rented['cnt'] if rented else 0)

    # ─────────────────────────── READERS ──────────────────────────

    def get_readers(self) -> list:
        return self._fetch_all("SELECT * FROM readers ORDER BY surname, name")

    def get_reader(self, reader_id: int):
        return self._fetch_one("SELECT * FROM readers WHERE id=?", (reader_id,))

    def add_reader(self, surname: str, name: str, patronymic: str,
                   address: str, phone: str) -> int:
        return self._write(
            "INSERT INTO readers(surname,name,patronymic,address,phone) VALUES (?,?,?,?,?)",
            (surname, name, patronymic, address, phone)
        )

    def update_reader(self, reader_id: int, surname: str, name: str,
                      patronymic: str, address: str, phone: str):
        self._write(
            "UPDATE readers SET surname=?,name=?,patronymic=?,address=?,phone=? WHERE id=?",
            (surname, name, patronymic, address, phone, reader_id)
        )

    def delete_reader(self, reader_id: int):
        self._write("DELETE FROM readers WHERE id=?", (reader_id,))

    # ─────────────────────────── RENTALS ──────────────────────────

    def get_rentals(self) -> list:
        return self._fetch_all("""
            SELECT r.id,
                   b.title,
                   rd.surname || ' ' || rd.name || ' ' || rd.patronymic AS reader_name,
                   r.issue_date,
                   r.expected_return,
                   r.returned,
                   b.deposit,
                   b.rental_price,
                   r.book_id,
                   r.reader_id
            FROM rentals r
            JOIN books   b  ON r.book_id   = b.id
            JOIN readers rd ON r.reader_id = rd.id
            ORDER BY r.issue_date DESC
        """)

    def get_rental(self, rental_id: int):
        return self._fetch_one("""
            SELECT r.*,
                   b.title,
                   b.deposit,
                   b.rental_price,
                   rd.surname || ' ' || rd.name || ' ' || rd.patronymic AS reader_name
            FROM rentals r
            JOIN books   b  ON r.book_id   = b.id
            JOIN readers rd ON r.reader_id = rd.id
            WHERE r.id = ?
        """, (rental_id,))

    def add_rental(self, book_id: int, reader_id: int,
                   issue_date: str, expected_return: str) -> int:
        return self._write(
            "INSERT INTO rentals(book_id,reader_id,issue_date,expected_return,returned) VALUES (?,?,?,?,0)",
            (book_id, reader_id, issue_date, expected_return)
        )

    def delete_rental(self, rental_id: int):
        self._write("DELETE FROM rentals WHERE id=?", (rental_id,))

    # ─────────────────────────── RETURNS ──────────────────────────

    def get_returns(self) -> list:
        return self._fetch_all("""
            SELECT ret.id,
                   b.title,
                   rd.surname || ' ' || rd.name AS reader_name,
                   ren.issue_date,
                   ret.return_date,
                   ret.amount_paid
            FROM returns  ret
            JOIN rentals  ren ON ret.rental_id = ren.id
            JOIN books    b   ON ren.book_id   = b.id
            JOIN readers  rd  ON ren.reader_id = rd.id
            ORDER BY ret.return_date DESC
        """)

    def process_return(self, rental_id: int, return_date: str) -> float:
        """Фиксирует возврат книги и записывает оплату. Возвращает сумму."""
        rental = self._fetch_one("SELECT * FROM rentals WHERE id=?", (rental_id,))
        if not rental or rental['returned']:
            return 0.0
        book = self._fetch_one("SELECT rental_price FROM books WHERE id=?", (rental['book_id'],))
        amount = book['rental_price'] if book else 0.0
        self._write(
            "INSERT INTO returns(rental_id, return_date, amount_paid) VALUES (?,?,?)",
            (rental_id, return_date, amount)
        )
        self._write("UPDATE rentals SET returned=1 WHERE id=?", (rental_id,))
        return amount

    # ─────────────────────────── REPORTS ──────────────────────────

    def report_revenue(self) -> list:
        """Суммарная выручка и количество выдач по каждой книге."""
        return self._fetch_all("""
            SELECT b.title,
                   COUNT(ret.id)        AS times_rented,
                   SUM(ret.amount_paid) AS total_income
            FROM returns  ret
            JOIN rentals  ren ON ret.rental_id = ren.id
            JOIN books    b   ON ren.book_id   = b.id
            GROUP BY b.id
            ORDER BY total_income DESC
        """)

    def report_active_rentals(self) -> list:
        """Все выдачи, по которым книга ещё не возвращена."""
        return self._fetch_all("""
            SELECT r.id,
                   b.title,
                   rd.surname || ' ' || rd.name AS reader,
                   r.issue_date,
                   r.expected_return,
                   b.deposit
            FROM rentals r
            JOIN books   b  ON r.book_id   = b.id
            JOIN readers rd ON r.reader_id = rd.id
            WHERE r.returned = 0
            ORDER BY r.expected_return
        """)