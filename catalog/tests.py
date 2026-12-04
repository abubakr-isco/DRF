from decimal import Decimal

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from .models import Author, Book
from .serializers import BookSerializer


class BookApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        authors = [Author.objects.create(name=f"Автор {i}") for i in range(3)]
        for i in range(1, 31):
            Book.objects.create(
                title=f"Python {i}" if i % 2 else f"Книга {i}",
                author=authors[(i - 1) % 3],
                year=2000 + i,
                pages=100 + i,
                price=Decimal(i * 10),
            )

    def setUp(self):
        self.client = APIClient()

    def test_page_pagination_and_combined_filters(self):
        response = self.client.get(
            "/api/books/",
            {"author": 1, "year_min": 2005, "year_max": 2029,
             "price_min": 50, "price_max": 290, "search": "Python",
             "ordering": "-year", "page": 1},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 4)
        self.assertEqual(response.data["total_pages"], 1)
        self.assertEqual(response.data["current_page"], 1)
        self.assertEqual([item["year"] for item in response.data["results"]], [2025, 2019, 2013, 2007])

    def test_filter_search_order_and_page_two(self):
        response = self.client.get("/api/books/", {"search": "Python", "ordering": "-pages", "page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 15)
        self.assertEqual(response.data["total_pages"], 3)
        self.assertEqual(response.data["current_page"], 2)
        self.assertEqual([item["pages"] for item in response.data["results"]], [119, 117, 115, 113, 111])

    def test_limit_offset_with_filter(self):
        response = self.client.get("/api/books-offset/", {"year_min": 2020, "limit": 3, "offset": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual([item["year"] for item in response.data["results"]], [2022, 2023, 2024])

    def test_select_related_avoids_n_plus_one(self):
        with CaptureQueriesContext(connection) as plain_queries:
            BookSerializer(list(Book.objects.all()[:5]), many=True).data
        with CaptureQueriesContext(connection) as optimized_queries:
            BookSerializer(list(Book.objects.select_related("author")[:5]), many=True).data
        self.assertEqual(len(plain_queries), 6)
        self.assertEqual(len(optimized_queries), 1)
