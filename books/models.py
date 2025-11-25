from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Book(models.Model):
    STATUS_AVAILABLE = 'available'
    STATUS_ISSUED = 'issued'

    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_ISSUED, 'Issued'),
    ]

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    category = models.CharField(max_length=255)
    isbn = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    added_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-added_date']

    def __str__(self):
        return f"{self.title} by {self.author}"


class BorrowRequest(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrow_requests')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_requests')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} → {self.book} ({self.status})"


class BorrowRecord(models.Model):
    STATUS_REQUESTED = 'requested'
    STATUS_ISSUED = 'issued'
    STATUS_RETURNED = 'returned'

    STATUS_CHOICES = [
        (STATUS_REQUESTED, 'Requested'),
        (STATUS_ISSUED, 'Issued'),
        (STATUS_RETURNED, 'Returned'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrow_records')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_records')
    issue_date = models.DateTimeField(null=True, blank=True)
    return_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REQUESTED)
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fine_paid = models.BooleanField(default=False)
    extension_requested = models.BooleanField(default=False)
    return_requested = models.BooleanField(default=False)

    class Meta:
        ordering = ['-issue_date', '-id']

    BORROW_WINDOW_DAYS = 14

    @property
    def due_date(self):
        """Return the expected due date based on the configured borrow window."""
        if not self.issue_date:
            return None
        return self.issue_date + timedelta(days=self.BORROW_WINDOW_DAYS)

    @property
    def is_overdue(self):
        """Helper flag to identify overdue borrow records."""
        due = self.due_date
        if not due:
            return False
        return self.status == self.STATUS_ISSUED and timezone.now() > due

    def __str__(self):
        return f"{self.user} / {self.book} ({self.status})"
