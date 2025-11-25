import csv
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from books.models import Book, BorrowRequest, BorrowRecord

User = get_user_model()


@login_required
def dashboard_router(request):
    """Redirects to admin or user dashboard based on username."""
    if request.user.username == "smriti":
        return redirect('admin_dashboard')
    return redirect('user_dashboard')


@login_required
def admin_dashboard(request):
    """Rich admin overview covering books, members, operations, and reports."""
    now = timezone.now()
    overdue_threshold = now - timedelta(days=BorrowRecord.BORROW_WINDOW_DAYS)

    stats = {
        'total_books': Book.objects.count(),
        'books_available': Book.objects.filter(status=Book.STATUS_AVAILABLE).count(),
        'books_issued': Book.objects.filter(status=Book.STATUS_ISSUED).count(),
        'books_returned': BorrowRecord.objects.filter(status=BorrowRecord.STATUS_RETURNED).count(),
        'overdue_books': BorrowRecord.objects.filter(
            status=BorrowRecord.STATUS_ISSUED,
            issue_date__lt=overdue_threshold,
        ).count(),
        'pending_requests': BorrowRequest.objects.filter(status=BorrowRequest.STATUS_PENDING).count(),
        'users_registered': User.objects.count(),
        'fine_collected': BorrowRecord.objects.filter(fine_paid=True).aggregate(
            total=Sum('fine_amount')
        )['total'] or 0,
        'fine_outstanding': BorrowRecord.objects.filter(
            fine_amount__gt=0,
            fine_paid=False,
        ).aggregate(total=Sum('fine_amount'))['total'] or 0,
    }

    category_breakdown = Book.objects.values('category').annotate(total=Count('id')).order_by('-total')[:6]
    recent_books = Book.objects.order_by('-added_date')[:5]
    pending_borrow_requests = BorrowRequest.objects.filter(status=BorrowRequest.STATUS_PENDING).select_related('book', 'user')[:5]
    reservation_qs = BorrowRequest.objects.filter(
        status=BorrowRequest.STATUS_PENDING,
        book__status=Book.STATUS_ISSUED,
    )
    reservation_queue = reservation_qs.select_related('book', 'user')[:5]
    active_borrows = BorrowRecord.objects.filter(status=BorrowRecord.STATUS_ISSUED).select_related('book', 'user')[:5]
    overdue_records = BorrowRecord.objects.filter(
        status=BorrowRecord.STATUS_ISSUED,
        issue_date__lt=overdue_threshold,
    ).select_related('book', 'user')[:5]
    fine_history = BorrowRecord.objects.filter(fine_amount__gt=0).select_related('book', 'user').order_by('-return_date', '-issue_date')[:6]
    recent_users_qs = User.objects.all()
    if hasattr(User, 'date_joined'):
        recent_users_qs = recent_users_qs.order_by('-date_joined')
    else:
        recent_users_qs = recent_users_qs.order_by('-id')
    recent_users = recent_users_qs[:6]

    reports_summary = {
        'issues_today': BorrowRecord.objects.filter(issue_date__date=now.date()).count(),
        'returns_today': BorrowRecord.objects.filter(return_date__date=now.date()).count(),
        'pending_reservations': reservation_qs.count(),
        'fines_outstanding': stats['fine_outstanding'],
        'reports_generated': 3,
    }

    context = {
        'stats': stats,
        'category_breakdown': category_breakdown,
        'recent_books': recent_books,
        'pending_borrow_requests': pending_borrow_requests,
        'reservation_queue': reservation_queue,
        'active_borrows': active_borrows,
        'overdue_records': overdue_records,
        'fine_history': fine_history,
        'recent_users': recent_users,
        'reports_summary': reports_summary,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def user_dashboard(request):
    """Personal dashboard for members to search, borrow, and manage fines."""
    active_borrows_qs = BorrowRecord.objects.filter(
        user=request.user,
        status=BorrowRecord.STATUS_ISSUED,
    ).select_related('book')
    active_borrows = list(active_borrows_qs)
    history_records = list(BorrowRecord.objects.filter(
        user=request.user,
        status=BorrowRecord.STATUS_RETURNED,
    ).select_related('book').order_by('-return_date', '-issue_date')[:6])
    pending_requests_qs = BorrowRequest.objects.filter(
        user=request.user,
        status=BorrowRequest.STATUS_PENDING,
    ).select_related('book')
    pending_requests = list(pending_requests_qs[:5])
    fine_history = list(BorrowRecord.objects.filter(
        user=request.user,
        fine_amount__gt=0,
    ).select_related('book').order_by('-return_date', '-issue_date')[:6])
    outstanding_fines = BorrowRecord.objects.filter(
        user=request.user,
        fine_amount__gt=0,
        fine_paid=False,
    ).aggregate(total=Sum('fine_amount'))['total'] or 0
    available_books = Book.objects.filter(status=Book.STATUS_AVAILABLE).order_by('-added_date')[:5]
    categories = Book.objects.order_by('category').values_list('category', flat=True).distinct()

    notifications = {
        'overdue': [record for record in active_borrows if record.is_overdue],
        'return_requested': [record for record in active_borrows if record.return_requested],
        'extension_requested': [record for record in active_borrows if record.extension_requested],
    }

    context = {
        'borrowed_count': len(active_borrows),
        'pending_requests_count': pending_requests_qs.count(),
        'returned_count': BorrowRecord.objects.filter(
            user=request.user,
            status=BorrowRecord.STATUS_RETURNED,
        ).count(),
        'outstanding_fines': outstanding_fines,
        'active_borrows': active_borrows,
        'pending_requests': pending_requests,
        'history_records': history_records,
        'fine_history': fine_history,
        'notifications': notifications,
        'available_books': available_books,
        'categories': categories,
    }
    return render(request, 'dashboard/user_dashboard.html', context)


@login_required
def export_report(request, report_type):
    """Download CSV reports for admins."""
    if request.user.username != 'smriti':
        messages.error(request, 'Only administrators can export reports.')
        return redirect('user_dashboard')

    report_type = report_type.lower()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename={report_type}_report.csv'
    writer = csv.writer(response)

    if report_type == 'issues':
        writer.writerow(['Book', 'Member', 'Issued On', 'Due Date'])
        for record in BorrowRecord.objects.filter(status=BorrowRecord.STATUS_ISSUED).select_related('book', 'user'):
            writer.writerow([
                record.book.title,
                record.user.username,
                record.issue_date.strftime('%Y-%m-%d %H:%M') if record.issue_date else '-',
                record.due_date.strftime('%Y-%m-%d') if record.due_date else '-',
            ])
    elif report_type == 'returns':
        writer.writerow(['Book', 'Member', 'Issued On', 'Returned On', 'Fine'])
        returned = BorrowRecord.objects.filter(status=BorrowRecord.STATUS_RETURNED).select_related('book', 'user')
        for record in returned:
            writer.writerow([
                record.book.title,
                record.user.username,
                record.issue_date.strftime('%Y-%m-%d %H:%M') if record.issue_date else '-',
                record.return_date.strftime('%Y-%m-%d %H:%M') if record.return_date else '-',
                record.fine_amount,
            ])
    elif report_type == 'overdue':
        writer.writerow(['Book', 'Member', 'Issued On', 'Due Date', 'Days Overdue'])
        now = timezone.now()
        for record in BorrowRecord.objects.filter(status=BorrowRecord.STATUS_ISSUED).select_related('book', 'user'):
            if record.due_date and record.due_date < now:
                overdue_days = (now.date() - record.due_date.date()).days
                writer.writerow([
                    record.book.title,
                    record.user.username,
                    record.issue_date.strftime('%Y-%m-%d') if record.issue_date else '-',
                    record.due_date.strftime('%Y-%m-%d'),
                    overdue_days,
                ])
    elif report_type == 'fines':
        writer.writerow(['Book', 'Member', 'Fine Amount', 'Paid'])
        for record in BorrowRecord.objects.filter(fine_amount__gt=0).select_related('book', 'user'):
            writer.writerow([
                record.book.title,
                record.user.username,
                record.fine_amount,
                'Yes' if record.fine_paid else 'No',
            ])
    else:
        messages.error(request, 'Unsupported report type.')
        return redirect('admin_dashboard')

    return response
