from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from .filters import BookFilter
from .models import Book
from .pagination import BookLimitOffsetPagination, BookPageNumberPagination
from .serializers import BookSerializer


class BaseBookViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Book.objects.select_related("author").all()
    serializer_class = BookSerializer
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_class = BookFilter
    search_fields = ("title",)
    ordering_fields = ("year", "pages")
    ordering = ("id",)


class BookViewSet(BaseBookViewSet):
    pagination_class = BookPageNumberPagination


class BookOffsetViewSet(BaseBookViewSet):
    pagination_class = BookLimitOffsetPagination
