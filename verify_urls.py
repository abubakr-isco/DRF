"""Check the ten documented examples against a seeded local database."""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "library_project.settings")

import django

django.setup()

from django.test import Client

from catalog.models import Book


EXAMPLES = (
    ("/api/books/", 30, 5),
    ("/api/books/?page=2", 30, 5),
    ("/api/books/?author=1", 6, 5),
    ("/api/books/?year=2010", 1, 1),
    ("/api/books/?year_min=2000&year_max=2020", 21, 5),
    ("/api/books/?price_min=200&price_max=300", 11, 5),
    ("/api/books/?search=Python", 10, 5),
    ("/api/books/?ordering=-year", 30, 5),
    ("/api/books/?year_min=2000&year_max=2020&ordering=-year&page=2", 21, 5),
    ("/api/books-offset/?limit=3&offset=6", 30, 3),
)

if Book.objects.count() != 30:
    raise SystemExit("Сначала выполните: python manage.py migrate && python manage.py seed_books")

client = Client()
for path, count, result_count in EXAMPLES:
    response = client.get(path)
    data = response.json()
    assert response.status_code == 200, (path, response.status_code)
    assert data["count"] == count, (path, data["count"])
    assert len(data["results"]) == result_count, (path, len(data["results"]))
    print(f"200 | count={count:2} | results={result_count} | http://127.0.0.1:8000{path}")

print("Все 10 URL проверены.")
