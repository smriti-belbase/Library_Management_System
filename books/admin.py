from django.contrib import admin
from .models import Book, BorrowRequest, BorrowRecord


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "isbn", "status", "added_date")
    list_filter = ("status", "category")
    search_fields = ("title", "author", "category", "isbn")


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__username", "book__title", "book__isbn")


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "status", "issue_date", "return_date")
    list_filter = ("status",)
    search_fields = ("user__username", "book__title", "book__isbn")
