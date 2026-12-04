from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from catalog.views import BookOffsetViewSet, BookViewSet

router = DefaultRouter()
router.register("books", BookViewSet, basename="book")
router.register("books-offset", BookOffsetViewSet, basename="book-offset")

urlpatterns = [
    path("", lambda request: redirect("/api/books/")),
    path("favicon.ico", lambda request: HttpResponse(status=204)),
    path("api/", include(router.urls)),
]
