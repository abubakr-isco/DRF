from rest_framework import serializers

from .models import Book


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Book
        fields = ("id", "title", "description", "author", "author_name", "year", "pages", "price", "created_at")
        read_only_fields = ("id", "created_at")
