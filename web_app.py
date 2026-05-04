"""
web_app.py — Веб-интерфейс библиотеки на CherryPy.
Запуск: python web_app.py
Затем открыть http://localhost:8080
"""

import cherrypy
import os
from datetime import date
from database import Database

DB_PATH = os.path.join(os.path.dirname(__file__), 'library.db')

# ─────────────────────────── HTML-шаблоны ────────────────────────

def html_page(title: str, body: str, active: str = '') -> str:
    nav_items = [
        ('/', '🏠 Главная', 'home'),
        ('/genres', '📚 Жанры', 'genres'),
        ('/books', '📖 Книги', 'books'),
        ('/readers', '👤 Читатели', 'readers'),
        ('/rentals', '📤 Выдачи', 'rentals'),
        ('/returns', '📥 Возвраты', 'returns'),
        ('/reports', '📊 Отчёты', 'reports'),
    ]
    nav_html = ''.join(
        f'<a href="{url}" class="{"active" if key == active else ""}">{label}</a>'
        for url, label, key in nav_items
    )
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Библиотека</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f0f2f5; color: #333; }}
  nav {{ background: #2c3e50; padding: 0 24px; display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }}
  nav a {{ color: #ecf0f1; text-decoration: none; padding: 14px 16px; display: inline-block; font-size: 0.9em; transition: background .2s; }}
  nav a:hover, nav a.active {{ background: #3498db; border-radius: 4px; }}
  h1 {{ color: #2c3e50; margin-bottom: 20px; font-size: 1.5em; }}
  h2 {{ color: #2c3e50; margin-bottom: 14px; font-size: 1.2em; }}
  .container {{ max-width: 1100px; margin: 30px auto; padding: 0 20px; }}
  .card {{ background: #fff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,.08); padding: 24px; margin-bottom: 24px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.9em; }}
  th {{ background: #2c3e50; color: #fff; padding: 10px 12px; text-align: left; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #ecf0f1; }}
  tr:hover td {{ background: #f8f9fa; }}
  tr:nth-child(even) td {{ background: #fafbfc; }}
  tr:nth-child(even):hover td {{ background: #f0f1f2; }}
  .btn {{ display: inline-block; padding: 7px 16px; border-radius: 5px; text-decoration: none;
          font-size: 0.85em; font-weight: 600; cursor: pointer; border: none; transition: .2s; }}
  .btn-primary {{ background: #3498db; color: #fff; }} .btn-primary:hover {{ background: #2980b9; }}
  .btn-success {{ background: #27ae60; color: #fff; }} .btn-success:hover {{ background: #219a52; }}
  .btn-danger  {{ background: #e74c3c; color: #fff; }} .btn-danger:hover  {{ background: #c0392b; }}
  .btn-warning {{ background: #f39c12; color: #fff; }} .btn-warning:hover {{ background: #d68910; }}
  .btn-sm {{ padding: 4px 10px; font-size: 0.8em; }}
  form label {{ display: block; font-weight: 600; margin: 12px 0 4px; color: #555; }}
  form input[type=text], form input[type=number], form input[type=date],
  form select, form textarea {{
    width: 100%; padding: 8px 10px; border: 1px solid #ccc; border-radius: 5px;
    font-size: 0.95em; transition: border .2s;
  }}
  form input:focus, form select:focus {{ outline: none; border-color: #3498db; }}
  .actions {{ display: flex; gap: 6px; align-items: center; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.78em; font-weight: 700; }}
  .badge-ok {{ background: #d5f5e3; color: #1e8449; }}
  .badge-warn {{ background: #fdebd0; color: #ca6f1e; }}
  .badge-danger {{ background: #fadbd8; color: #922b21; }}
  .stat-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px,1fr)); gap: 16px; margin-bottom: 24px; }}
  .stat {{ background: #fff; border-radius: 8px; padding: 20px 24px; box-shadow: 0 2px 8px rgba(0,0,0,.07);
           border-left: 4px solid #3498db; }}
  .stat .num {{ font-size: 2em; font-weight: 700; color: #2c3e50; }}
  .stat .lbl {{ color: #777; font-size: 0.9em; margin-top: 4px; }}
  .alert {{ padding: 12px 16px; border-radius: 6px; margin-bottom: 16px; }}
  .alert-success {{ background: #d5f5e3; color: #1e8449; border: 1px solid #a9dfbf; }}
  .alert-error {{ background: #fadbd8; color: #922b21; border: 1px solid #f1948a; }}
  .top-bar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }}
</style>
</head>
<body>
<nav>{nav_html}</nav>
<div class="container">
  {body}
</div>
</body>
</html>"""


def form_field(label: str, name: str, ftype: str = 'text', value: str = '',
               options: list = None, required: bool = True) -> str:
    req = 'required' if required else ''
    if ftype == 'select' and options:
        opts = ''.join(
            f'<option value="{v}" {"selected" if str(v) == str(value) else ""}>{t}</option>'
            for v, t in options
        )
        return f'<label>{label}</label><select name="{name}" {req}>{opts}</select>'
    if ftype == 'textarea':
        return f'<label>{label}</label><textarea name="{name}" rows="2">{value}</textarea>'
    return f'<label>{label}</label><input type="{ftype}" name="{name}" value="{value}" {req}>'


# ───────────────────────────── /genres ────────────────────────────

class GenresPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self, msg='', msg_type=''):
        rows = self.db.get_genres()
        alert = f'<div class="alert alert-{msg_type}">{msg}</div>' if msg else ''
        rows_html = ''.join(
            f'<tr><td>{r["id"]}</td><td>{r["name"]}</td>'
            f'<td class="actions">'
            f'<a class="btn btn-warning btn-sm" href="edit_form?gid={r["id"]}">✏️ Изменить</a>'
            f'<a class="btn btn-danger btn-sm" href="delete?gid={r["id"]}" '
            f'onclick="return confirm(\'Удалить?\')">🗑 Удалить</a>'
            f'</td></tr>'
            for r in rows
        )
        add_form = f'''
        <form method="post" action="add" style="display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;">
          <div style="flex:1;min-width:200px;">
            <label>Название нового жанра</label>
            <input type="text" name="name" required>
          </div>
          <button type="submit" class="btn btn-success">+ Добавить</button>
        </form>'''
        body = f'''
        <h1>📚 Жанры</h1>
        {alert}
        <div class="card">
          <div class="top-bar"><h2>Список жанров</h2></div>
          <table>
            <thead><tr><th>ID</th><th>Название</th><th>Действия</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>
        <div class="card">{add_form}</div>'''
        return html_page('Жанры', body, 'genres')

    @cherrypy.expose
    def add(self, name=''):
        if name.strip():
            self.db.add_genre(name.strip())
            raise cherrypy.HTTPRedirect('/genres?msg=Жанр+добавлен&msg_type=success')
        raise cherrypy.HTTPRedirect('/genres?msg=Введите+название&msg_type=error')

    @cherrypy.expose
    def edit_form(self, gid=0):
        gid = int(gid)
        genres = {g['id']: g['name'] for g in self.db.get_genres()}
        name = genres.get(gid, '')
        form = f'''
        <form method="post" action="update">
          <input type="hidden" name="gid" value="{gid}">
          {form_field("Название", "name", value=name)}
          <br><button type="submit" class="btn btn-primary">💾 Сохранить</button>
          <a class="btn btn-warning" href="/genres">Отмена</a>
        </form>'''
        return html_page('Изменить жанр', f'<h1>✏️ Изменить жанр</h1><div class="card">{form}</div>', 'genres')

    @cherrypy.expose
    def update(self, gid=0, name=''):
        self.db.update_genre(int(gid), name.strip())
        raise cherrypy.HTTPRedirect('/genres?msg=Жанр+обновлён&msg_type=success')

    @cherrypy.expose
    def delete(self, gid=0):
        self.db.delete_genre(int(gid))
        raise cherrypy.HTTPRedirect('/genres?msg=Жанр+удалён&msg_type=success')


# ───────────────────────────── /books ─────────────────────────────

class BooksPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self, msg='', msg_type=''):
        rows = self.db.get_books()
        alert = f'<div class="alert alert-{msg_type}">{msg}</div>' if msg else ''
        rows_html = ''
        for r in rows:
            avail = self.db.available_copies(r['id'])
            badge = (f'<span class="badge badge-ok">{avail}</span>' if avail > 0
                     else '<span class="badge badge-danger">0</span>')
            rows_html += (
                f'<tr><td>{r["id"]}</td><td><b>{r["title"]}</b></td><td>{r["author"]}</td>'
                f'<td>{r["genre_name"] or "—"}</td>'
                f'<td>{r["deposit"]:.2f} ₽</td><td>{r["rental_price"]:.2f} ₽</td>'
                f'<td>{r["total_copies"]}</td><td>{badge}</td>'
                f'<td class="actions">'
                f'<a class="btn btn-warning btn-sm" href="edit_form?bid={r["id"]}">✏️</a>'
                f'<a class="btn btn-danger btn-sm" href="delete?bid={r["id"]}" '
                f'onclick="return confirm(\'Удалить?\')">🗑</a>'
                f'</td></tr>'
            )
        body = f'''
        <h1>📖 Книги</h1>{alert}
        <div class="top-bar">
          <span></span>
          <a class="btn btn-success" href="add_form">+ Добавить книгу</a>
        </div>
        <div class="card">
          <table>
            <thead><tr><th>ID</th><th>Название</th><th>Автор</th><th>Жанр</th>
            <th>Залог</th><th>Прокат</th><th>Экз.</th><th>Доступно</th><th>Действия</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>'''
        return html_page('Книги', body, 'books')

    def _genre_options(self, selected_id=None):
        opts = [('', '— не выбрано —')]
        opts += [(g['id'], g['name']) for g in self.db.get_genres()]
        return opts

    @cherrypy.expose
    def add_form(self):
        genres = self._genre_options()
        form = f'''
        <form method="post" action="add">
          {form_field("Название", "title")}
          {form_field("Автор", "author")}
          {form_field("Жанр", "genre_id", "select", options=genres, required=False)}
          {form_field("Залоговая стоимость (₽)", "deposit", "number", "0")}
          {form_field("Стоимость проката (₽)", "rental_price", "number", "0")}
          {form_field("Количество экземпляров", "total_copies", "number", "1")}
          <br><button type="submit" class="btn btn-success">+ Добавить</button>
          <a class="btn btn-warning" href="/books">Отмена</a>
        </form>'''
        return html_page('Добавить книгу', f'<h1>📖 Добавить книгу</h1><div class="card">{form}</div>', 'books')

    @cherrypy.expose
    def add(self, title='', author='', genre_id='', deposit='0',
            rental_price='0', total_copies='1'):
        if title.strip() and author.strip():
            self.db.add_book(
                title.strip(), author.strip(),
                int(genre_id) if genre_id else None,
                float(deposit), float(rental_price), int(total_copies)
            )
            raise cherrypy.HTTPRedirect('/books?msg=Книга+добавлена&msg_type=success')
        raise cherrypy.HTTPRedirect('/books/add_form')

    @cherrypy.expose
    def edit_form(self, bid=0):
        bid = int(bid)
        b = self.db.get_book(bid)
        if not b:
            raise cherrypy.HTTPRedirect('/books')
        genres = self._genre_options(b['genre_id'])
        form = f'''
        <form method="post" action="update">
          <input type="hidden" name="bid" value="{bid}">
          {form_field("Название", "title", value=b["title"])}
          {form_field("Автор", "author", value=b["author"])}
          {form_field("Жанр", "genre_id", "select", str(b["genre_id"] or ''), options=genres, required=False)}
          {form_field("Залоговая стоимость (₽)", "deposit", "number", str(b["deposit"]))}
          {form_field("Стоимость проката (₽)", "rental_price", "number", str(b["rental_price"]))}
          {form_field("Количество экземпляров", "total_copies", "number", str(b["total_copies"]))}
          <br><button type="submit" class="btn btn-primary">💾 Сохранить</button>
          <a class="btn btn-warning" href="/books">Отмена</a>
        </form>'''
        return html_page('Изменить книгу', f'<h1>✏️ Изменить книгу</h1><div class="card">{form}</div>', 'books')

    @cherrypy.expose
    def update(self, bid=0, title='', author='', genre_id='', deposit='0',
               rental_price='0', total_copies='1'):
        self.db.update_book(
            int(bid), title.strip(), author.strip(),
            int(genre_id) if genre_id else None,
            float(deposit), float(rental_price), int(total_copies)
        )
        raise cherrypy.HTTPRedirect('/books?msg=Книга+обновлена&msg_type=success')

    @cherrypy.expose
    def delete(self, bid=0):
        self.db.delete_book(int(bid))
        raise cherrypy.HTTPRedirect('/books?msg=Книга+удалена&msg_type=success')


# ───────────────────────────── /readers ───────────────────────────

class ReadersPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self, msg='', msg_type=''):
        rows = self.db.get_readers()
        alert = f'<div class="alert alert-{msg_type}">{msg}</div>' if msg else ''
        rows_html = ''.join(
            f'<tr><td>{r["id"]}</td><td>{r["surname"]}</td><td>{r["name"]}</td>'
            f'<td>{r["patronymic"]}</td><td>{r["address"]}</td><td>{r["phone"]}</td>'
            f'<td class="actions">'
            f'<a class="btn btn-warning btn-sm" href="edit_form?rid={r["id"]}">✏️</a>'
            f'<a class="btn btn-danger btn-sm" href="delete?rid={r["id"]}" '
            f'onclick="return confirm(\'Удалить?\')">🗑</a>'
            f'</td></tr>'
            for r in rows
        )
        body = f'''
        <h1>👤 Читатели</h1>{alert}
        <div class="top-bar"><span></span>
          <a class="btn btn-success" href="add_form">+ Добавить читателя</a>
        </div>
        <div class="card">
          <table>
            <thead><tr><th>ID</th><th>Фамилия</th><th>Имя</th><th>Отчество</th>
            <th>Адрес</th><th>Телефон</th><th>Действия</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>'''
        return html_page('Читатели', body, 'readers')

    @cherrypy.expose
    def add_form(self):
        form = f'''
        <form method="post" action="add">
          {form_field("Фамилия", "surname")}
          {form_field("Имя", "name")}
          {form_field("Отчество", "patronymic", required=False)}
          {form_field("Адрес", "address", required=False)}
          {form_field("Телефон", "phone", required=False)}
          <br><button type="submit" class="btn btn-success">+ Добавить</button>
          <a class="btn btn-warning" href="/readers">Отмена</a>
        </form>'''
        return html_page('Добавить читателя',
                         f'<h1>👤 Добавить читателя</h1><div class="card">{form}</div>', 'readers')

    @cherrypy.expose
    def add(self, surname='', name='', patronymic='', address='', phone=''):
        if surname.strip() and name.strip():
            self.db.add_reader(surname.strip(), name.strip(), patronymic, address, phone)
            raise cherrypy.HTTPRedirect('/readers?msg=Читатель+добавлен&msg_type=success')
        raise cherrypy.HTTPRedirect('/readers/add_form')

    @cherrypy.expose
    def edit_form(self, rid=0):
        rid = int(rid)
        r = self.db.get_reader(rid)
        if not r:
            raise cherrypy.HTTPRedirect('/readers')
        form = f'''
        <form method="post" action="update">
          <input type="hidden" name="rid" value="{rid}">
          {form_field("Фамилия", "surname", value=r["surname"])}
          {form_field("Имя", "name", value=r["name"])}
          {form_field("Отчество", "patronymic", value=r["patronymic"], required=False)}
          {form_field("Адрес", "address", value=r["address"], required=False)}
          {form_field("Телефон", "phone", value=r["phone"], required=False)}
          <br><button type="submit" class="btn btn-primary">💾 Сохранить</button>
          <a class="btn btn-warning" href="/readers">Отмена</a>
        </form>'''
        return html_page('Изменить читателя',
                         f'<h1>✏️ Изменить читателя</h1><div class="card">{form}</div>', 'readers')

    @cherrypy.expose
    def update(self, rid=0, surname='', name='', patronymic='', address='', phone=''):
        self.db.update_reader(int(rid), surname, name, patronymic, address, phone)
        raise cherrypy.HTTPRedirect('/readers?msg=Читатель+обновлён&msg_type=success')

    @cherrypy.expose
    def delete(self, rid=0):
        self.db.delete_reader(int(rid))
        raise cherrypy.HTTPRedirect('/readers?msg=Читатель+удалён&msg_type=success')


# ───────────────────────────── /rentals ───────────────────────────

class RentalsPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self, msg='', msg_type=''):
        rows = self.db.get_rentals()
        alert = f'<div class="alert alert-{msg_type}">{msg}</div>' if msg else ''
        today = date.today().isoformat()
        rows_html = ''
        for r in rows:
            if r['returned']:
                badge = '<span class="badge badge-ok">Возвращена</span>'
                ret_btn = ''
            elif r['expected_return'] < today:
                badge = '<span class="badge badge-danger">⚠ Просрочена</span>'
                ret_btn = f'<a class="btn btn-success btn-sm" href="do_return?ren_id={r["id"]}" onclick="return confirm(\'Оформить возврат?\')">↩ Возврат</a>'
            else:
                badge = '<span class="badge badge-warn">На руках</span>'
                ret_btn = f'<a class="btn btn-success btn-sm" href="do_return?ren_id={r["id"]}" onclick="return confirm(\'Оформить возврат?\')">↩ Возврат</a>'

            rows_html += (
                f'<tr><td>{r["id"]}</td><td><b>{r["title"]}</b></td>'
                f'<td>{r["reader_name"]}</td>'
                f'<td>{r["issue_date"]}</td><td>{r["expected_return"]}</td>'
                f'<td>{badge}</td><td>{r["deposit"]:.2f} ₽</td>'
                f'<td class="actions">{ret_btn}'
                f'<a class="btn btn-danger btn-sm" href="delete?ren_id={r["id"]}" '
                f'onclick="return confirm(\'Удалить запись?\')">🗑</a>'
                f'</td></tr>'
            )
        body = f'''
        <h1>📤 Выдачи книг</h1>{alert}
        <div class="top-bar"><span></span>
          <a class="btn btn-success" href="add_form">+ Выдать книгу</a>
        </div>
        <div class="card">
          <table>
            <thead><tr><th>ID</th><th>Книга</th><th>Читатель</th><th>Дата выдачи</th>
            <th>Ожид. возврат</th><th>Статус</th><th>Залог</th><th>Действия</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>'''
        return html_page('Выдачи', body, 'rentals')

    @cherrypy.expose
    def add_form(self):
        books = [(b['id'], f"{b['title']} ({self.db.available_copies(b['id'])} дост.)")
                 for b in self.db.get_books() if self.db.available_copies(b['id']) > 0]
        readers = [(r['id'], f"{r['surname']} {r['name']} {r['patronymic']}")
                   for r in self.db.get_readers()]
        if not books:
            return html_page('Выдача', '<div class="card"><p>Нет доступных книг для выдачи.</p>'
                             '<a href="/rentals" class="btn btn-warning">Назад</a></div>', 'rentals')
        today = date.today().isoformat()
        in_two_weeks = date.today().replace(day=date.today().day).isoformat()
        form = f'''
        <form method="post" action="add">
          {form_field("Книга", "book_id", "select", options=books)}
          {form_field("Читатель", "reader_id", "select", options=readers)}
          {form_field("Дата выдачи", "issue_date", "date", today)}
          {form_field("Ожидаемая дата возврата", "expected_return", "date", today)}
          <br><button type="submit" class="btn btn-success">📤 Выдать</button>
          <a class="btn btn-warning" href="/rentals">Отмена</a>
        </form>'''
        return html_page('Выдать книгу',
                         f'<h1>📤 Выдать книгу</h1><div class="card">{form}</div>', 'rentals')

    @cherrypy.expose
    def add(self, book_id='', reader_id='', issue_date='', expected_return=''):
        if book_id and reader_id and issue_date and expected_return:
            self.db.add_rental(int(book_id), int(reader_id), issue_date, expected_return)
            raise cherrypy.HTTPRedirect('/rentals?msg=Книга+выдана&msg_type=success')
        raise cherrypy.HTTPRedirect('/rentals/add_form')

    @cherrypy.expose
    def do_return(self, ren_id=''):
        if ren_id:
            rental = self.db.get_rental(int(ren_id))
            if rental and not rental['returned']:
                amount = self.db.process_return(int(ren_id), date.today().isoformat())
                raise cherrypy.HTTPRedirect(
                    f'/rentals?msg=Возврат+оформлен.+Плата+за+прокат:+{amount:.2f}+руб.&msg_type=success')
            raise cherrypy.HTTPRedirect('/rentals?msg=Книга+уже+возвращена&msg_type=error')
        raise cherrypy.HTTPRedirect('/rentals')

    @cherrypy.expose
    def delete(self, ren_id=''):
        if ren_id:
            self.db.delete_rental(int(ren_id))
        raise cherrypy.HTTPRedirect('/rentals?msg=Запись+удалена&msg_type=success')


# ───────────────────────────── /returns ───────────────────────────

class ReturnsPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self):
        rows = self.db.get_returns()
        total = sum(r['amount_paid'] for r in rows)
        rows_html = ''.join(
            f'<tr><td>{r["id"]}</td><td><b>{r["title"]}</b></td><td>{r["reader_name"]}</td>'
            f'<td>{r["issue_date"]}</td><td>{r["return_date"]}</td>'
            f'<td><b>{r["amount_paid"]:.2f} ₽</b></td></tr>'
            for r in rows
        )
        body = f'''
        <h1>📥 История возвратов</h1>
        <div class="stat-grid">
          <div class="stat"><div class="num">{len(rows)}</div><div class="lbl">Всего возвратов</div></div>
          <div class="stat"><div class="num">{total:.2f} ₽</div><div class="lbl">Суммарная выручка</div></div>
        </div>
        <div class="card">
          <table>
            <thead><tr><th>ID</th><th>Книга</th><th>Читатель</th>
            <th>Дата выдачи</th><th>Дата возврата</th><th>Оплачено</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>'''
        return html_page('Возвраты', body, 'returns')


# ───────────────────────────── /reports ───────────────────────────

class ReportsPage:
    def __init__(self, db: Database):
        self.db = db

    @cherrypy.expose
    def index(self):
        active = self.db.report_active_rentals()
        revenue = self.db.report_revenue()
        today = date.today().isoformat()

        active_rows = ''
        overdue = 0
        for r in active:
            is_overdue = r['expected_return'] < today
            if is_overdue:
                overdue += 1
            badge = ('<span class="badge badge-danger">Просрочена</span>' if is_overdue
                     else '<span class="badge badge-warn">На руках</span>')
            active_rows += (
                f'<tr><td>{r["id"]}</td><td><b>{r["title"]}</b></td><td>{r["reader"]}</td>'
                f'<td>{r["issue_date"]}</td><td>{r["expected_return"]}</td>'
                f'<td>{badge}</td><td>{r["deposit"]:.2f} ₽</td></tr>'
            )

        rev_rows = ''
        total_rev = 0.0
        for r in revenue:
            total_rev += r['total_income']
            rev_rows += (
                f'<tr><td><b>{r["title"]}</b></td><td>{r["times_rented"]}</td>'
                f'<td><b>{r["total_income"]:.2f} ₽</b></td></tr>'
            )

        books_count = len(self.db.get_books())
        readers_count = len(self.db.get_readers())

        body = f'''
        <h1>📊 Отчёты</h1>
        <div class="stat-grid">
          <div class="stat"><div class="num">{books_count}</div><div class="lbl">Книг в фонде</div></div>
          <div class="stat"><div class="num">{readers_count}</div><div class="lbl">Читателей</div></div>
          <div class="stat"><div class="num">{len(active)}</div><div class="lbl">Книг на руках</div></div>
          <div class="stat"><div class="num">{overdue}</div><div class="lbl">Просроченных</div></div>
          <div class="stat"><div class="num">{total_rev:.2f} ₽</div><div class="lbl">Общая выручка</div></div>
        </div>

        <div class="card">
          <h2>📤 Текущие выдачи (книги не возвращены)</h2>
          <table>
            <thead><tr><th>ID</th><th>Книга</th><th>Читатель</th>
            <th>Дата выдачи</th><th>Ожид. возврат</th><th>Статус</th><th>Залог</th></tr></thead>
            <tbody>{active_rows if active_rows else "<tr><td colspan=7 style='text-align:center;color:#999'>Нет активных выдач</td></tr>"}</tbody>
          </table>
        </div>

        <div class="card">
          <h2>💰 Выручка по книгам</h2>
          <table>
            <thead><tr><th>Книга</th><th>Кол-во выдач</th><th>Итого выручка</th></tr></thead>
            <tbody>{rev_rows if rev_rows else "<tr><td colspan=3 style='text-align:center;color:#999'>Нет данных</td></tr>"}</tbody>
          </table>
        </div>'''
        return html_page('Отчёты', body, 'reports')


# ───────────────────────────── / (главная) ────────────────────────

class Root:
    def __init__(self, db: Database):
        self.db = db
        self.genres  = GenresPage(db)
        self.books   = BooksPage(db)
        self.readers = ReadersPage(db)
        self.rentals = RentalsPage(db)
        self.returns = ReturnsPage(db)
        self.reports = ReportsPage(db)

    @cherrypy.expose
    def index(self):
        books_count   = len(self.db.get_books())
        readers_count = len(self.db.get_readers())
        active        = self.db.report_active_rentals()
        returns_rows  = self.db.get_returns()
        total_rev     = sum(r['amount_paid'] for r in returns_rows)
        today         = date.today().isoformat()
        overdue       = sum(1 for r in active if r['expected_return'] < today)

        body = f'''
        <h1>🏛️ Библиотека — система учёта проката книг</h1>
        <div class="stat-grid">
          <div class="stat"><div class="num">{books_count}</div><div class="lbl">Книг в фонде</div></div>
          <div class="stat"><div class="num">{readers_count}</div><div class="lbl">Читателей</div></div>
          <div class="stat"><div class="num">{len(active)}</div><div class="lbl">Книг на руках</div></div>
          <div class="stat"><div class="num">{overdue}</div><div class="lbl">Просроченных выдач</div></div>
          <div class="stat"><div class="num">{total_rev:.2f} ₽</div><div class="lbl">Суммарная выручка</div></div>
        </div>
        <div class="card">
          <h2>Быстрые действия</h2>
          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:8px;">
            <a class="btn btn-success" href="/rentals/add_form">📤 Выдать книгу</a>
            <a class="btn btn-primary" href="/books/add_form">📖 Добавить книгу</a>
            <a class="btn btn-primary" href="/readers/add_form">👤 Добавить читателя</a>
            <a class="btn btn-warning" href="/reports">📊 Отчёты</a>
          </div>
        </div>'''
        return html_page('Главная', body, 'home')


# ─────────────────────────── Запуск ──────────────────────────────

def start_web():
    db = Database(DB_PATH)
    conf = {
        '/': {
            'tools.encode.on': True,
            'tools.encode.encoding': 'utf-8',
        }
    }
    cherrypy.config.update({
        'server.socket_host': '0.0.0.0',
        'server.socket_port': 8080,
        'engine.autoreload.on': False,
    })
    cherrypy.quickstart(Root(db), '/', conf)


if __name__ == '__main__':
    print("Запуск веб-сервера на http://localhost:8080")
    start_web()
