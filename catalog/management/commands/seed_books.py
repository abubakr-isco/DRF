from decimal import Decimal

from django.core.management.base import BaseCommand

from catalog.models import Author, Book


class Command(BaseCommand):
    help = "Create 30 deterministic sample books (safe to run repeatedly)."

    def handle(self, *args, **options):
        author_names = ("Анна Петрова", "Борис Иванов", "Вера Соколова", "Глеб Орлов", "Дина Морозова")
        authors = [Author.objects.get_or_create(name=name)[0] for name in author_names]
        subjects = ("Python", "Алгоритмы", "История", "Дизайн", "Python", "Наука")
        created = 0
        for number in range(1, 31):
            _, was_created = Book.objects.get_or_create(
                title=f"{subjects[(number - 1) % len(subjects)]}: книга {number:02d}",
                defaults={
                    "description": f"Учебная книга номер {number}",
                    "author": authors[(number - 1) % len(authors)],
                    "year": 1995 + number,
                    "pages": 120 + number * 15,
                    "price": Decimal(100 + number * 10),
                },
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f"Добавлено книг: {created}; всего: {Book.objects.count()}"))
