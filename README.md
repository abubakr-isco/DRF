# Урок 55: фильтрация, поиск и пагинация в DRF

API библиотеки с 30 демонстрационными книгами. Список `/api/books/` использует пагинацию по страницам (по 5 книг), `/api/books-offset/` — `LimitOffsetPagination` (по умолчанию тоже 5 книг). Оба списка поддерживают одинаковые фильтры, поиск и сортировку.

Главная страница `/` перенаправляет на `/api/books/`.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_books
python manage.py runserver
```

Повторный запуск `seed_books` не дублирует записи. Проверки: `python manage.py test` и `python verify_urls.py`. Последняя команда проверяет статус и количество результатов всех десяти URL. Для сдачи откройте эти URL в браузере и сохраните скриншоты ответов.

## Параметры

| Параметр | Назначение |
| --- | --- |
| `author` | ID автора (1–5 в пустой базе после `seed_books`) |
| `year` | Точный год |
| `year_min`, `year_max` | Границы года включительно |
| `price_min`, `price_max` | Границы цены включительно |
| `search` | Поиск подстроки в названии |
| `ordering` | `year`, `-year`, `pages`, `-pages` |
| `page` | Номер страницы для `/api/books/` |
| `limit`, `offset` | Размер и смещение для `/api/books-offset/` |

## 10 URL для проверки

Откройте адреса после запуска сервера. Указанные количества относятся к чистой базе после `seed_books`.

1. [Первая страница](http://127.0.0.1:8000/api/books/) — `count: 30`, `total_pages: 6`, `current_page: 1`, 5 результатов.
2. [Вторая страница](http://127.0.0.1:8000/api/books/?page=2) — `current_page: 2`, книги 6–10.
3. [Автор 1](http://127.0.0.1:8000/api/books/?author=1) — 6 книг.
4. [Год 2010](http://127.0.0.1:8000/api/books/?year=2010) — 1 книга.
5. [Диапазон лет](http://127.0.0.1:8000/api/books/?year_min=2000&year_max=2020) — 21 книга.
6. [Диапазон цен](http://127.0.0.1:8000/api/books/?price_min=200&price_max=300) — 11 книг.
7. [Поиск Python](http://127.0.0.1:8000/api/books/?search=Python) — 10 книг.
8. [Сортировка по году убыванию](http://127.0.0.1:8000/api/books/?ordering=-year) — первая книга за 2025 год.
9. [Совместная фильтрация и вторая страница](http://127.0.0.1:8000/api/books/?year_min=2000&year_max=2020&ordering=-year&page=2) — `count: 21`, 5 результатов.
10. [Смещение и лимит](http://127.0.0.1:8000/api/books-offset/?limit=3&offset=6) — 3 книги, начиная с седьмой.

Пример ответа `/api/books/?page=2` (остальные поля книг опущены):

```json
{
  "count": 30,
  "total_pages": 6,
  "current_page": 2,
  "next": "http://127.0.0.1:8000/api/books/?page=3",
  "previous": "http://127.0.0.1:8000/api/books/",
  "results": [{"id": 6}, {"id": 7}, {"id": 8}, {"id": 9}, {"id": 10}]
}
```

## Разница между способами пагинации

`PageNumberPagination` принимает `page=2` и считает страницы. В этом проекте ответ дополнен `total_pages` и `current_page`. `LimitOffsetPagination` принимает `limit=3&offset=6`: клиент выбирает размер порции и число пропущенных записей, а ответ содержит `count`, `next`, `previous` и `results`.

## Оптимизация SQL

Сериализатор читает `author.name`. Без `select_related("author")` список из пяти книг делает 6 SQL-запросов: один для книг и по одному для каждого автора. С ним — 1 запрос на книги вместе с авторами. Пагинация отдельно выполняет `COUNT(*)`, поэтому полный HTTP-запрос списка обычно делает 2 SQL-запроса вместо 7. Разницу проверяет `test_select_related_avoids_n_plus_one` через `CaptureQueriesContext`.
