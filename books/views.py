from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Book, BorrowRequest, BorrowRecord


def _require_admin(request):
    """Internal helper to ensure only admin user 'smriti' can access."""
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.username != 'smriti':
        messages.error(request, 'You are not authorized to access this page.')
        return redirect('dashboard')
    return None


@login_required
def book_list(request):
    # Restrict to admin user only
    resp = _require_admin(request)
    if resp:
        return resp

    q = request.GET.get('q', '').strip()
    books = Book.objects.all()
    if q:
        books = books.filter(
            models.Q(title__icontains=q)
            | models.Q(author__icontains=q)
            | models.Q(category__icontains=q)
            | models.Q(isbn__icontains=q)
        )

    context = {
        'books': books,
        'query': q,
    }
    return render(request, 'books/book_list.html', context)


@login_required
def book_create(request):
    resp = _require_admin(request)
    if resp:
        return resp

    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        category = request.POST.get('category')
        isbn = request.POST.get('isbn')
        description = request.POST.get('description')
        status = request.POST.get('status') or Book.STATUS_AVAILABLE

        Book.objects.create(
            title=title,
            author=author,
            category=category,
            isbn=isbn,
            description=description,
            status=status,
        )
        messages.success(request, 'Book added successfully.')
        return redirect('book_list')

    context = {
        'book': None,
        'statuses': Book.STATUS_CHOICES,
        'form_action': 'Add Book',
    }
    return render(request, 'books/book_form.html', context)


@login_required
def book_update(request, pk):
    resp = _require_admin(request)
    if resp:
        return resp

    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.category = request.POST.get('category')
        book.isbn = request.POST.get('isbn')
        book.description = request.POST.get('description')
        book.status = request.POST.get('status') or Book.STATUS_AVAILABLE
        book.save()
        messages.success(request, 'Book updated successfully.')
        return redirect('book_list')

    context = {
        'book': book,
        'statuses': Book.STATUS_CHOICES,
        'form_action': 'Update Book',
    }
    return render(request, 'books/book_form.html', context)


@login_required
def book_delete(request, pk):
    resp = _require_admin(request)
    if resp:
        return resp

    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Book deleted successfully.')
        return redirect('book_list')

    context = {
        'book': book,
    }
    return render(request, 'books/book_confirm_delete.html', context)


@login_required
def user_book_list(request):
    """User-facing list of AVAILABLE books with search."""
    q = request.GET.get('q', '').strip()
    filters = {
        'title': request.GET.get('title', '').strip(),
        'author': request.GET.get('author', '').strip(),
        'isbn': request.GET.get('isbn', '').strip(),
        'category': request.GET.get('category', '').strip(),
        'publication': request.GET.get('publication', '').strip(),
    }
    books = Book.objects.filter(status=Book.STATUS_AVAILABLE)

    if filters['title']:
        books = books.filter(title__icontains=filters['title'])
    if filters['author']:
        books = books.filter(author__icontains=filters['author'])
    if filters['isbn']:
        books = books.filter(isbn__icontains=filters['isbn'])
    if filters['category']:
        books = books.filter(category__icontains=filters['category'])
    if filters['publication']:
        books = books.filter(description__icontains=filters['publication'])

    if q:
        books = books.filter(
            models.Q(title__icontains=q)
            | models.Q(author__icontains=q)
            | models.Q(category__icontains=q)
            | models.Q(isbn__icontains=q)
        )

    category_options = Book.objects.order_by('category').values_list('category', flat=True).distinct()

    context = {
        'books': books,
        'query': q,
        'filters': filters,
        'categories': category_options,
    }
    return render(request, 'books/user_book_list.html', context)


@login_required
def user_book_detail(request, pk):
    """Detail page for a single available book."""
    book = get_object_or_404(Book, pk=pk, status=Book.STATUS_AVAILABLE)

    # Check if user already has a pending request for this book
    existing_request = BorrowRequest.objects.filter(user=request.user, book=book, status=BorrowRequest.STATUS_PENDING).first()

    context = {
        'book': book,
        'existing_request': existing_request,
    }
    return render(request, 'books/user_book_detail.html', context)


@login_required
def request_borrow(request, pk):
    """Create a borrow request for the given book."""
    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        # Avoid duplicate pending requests for same user/book
        req, created = BorrowRequest.objects.get_or_create(
            user=request.user,
            book=book,
            status=BorrowRequest.STATUS_PENDING,
        )
        if created:
            if book.status == Book.STATUS_AVAILABLE:
                messages.success(request, 'Your request to borrow this book is in the queue.')
            else:
                messages.success(request, 'This title is currently issued. We will notify you once it becomes available.')
        else:
            messages.info(request, 'You already have a pending request for this book.')
        return redirect('user_book_detail', pk=book.pk)

    return redirect('user_book_detail', pk=book.pk)


@login_required
def admin_request_list(request):
    """Admin view: list borrow requests (pending/approved/rejected)."""
    resp = _require_admin(request)
    if resp:
        return resp

    status_filter = request.GET.get('status', BorrowRequest.STATUS_PENDING)
    requests_qs = BorrowRequest.objects.all()
    if status_filter in [BorrowRequest.STATUS_PENDING, BorrowRequest.STATUS_APPROVED, BorrowRequest.STATUS_REJECTED]:
        requests_qs = requests_qs.filter(status=status_filter)

    context = {
        'requests': requests_qs,
        'status_filter': status_filter,
    }
    return render(request, 'books/admin_request_list.html', context)


@login_required
def admin_request_approve(request, pk):
    resp = _require_admin(request)
    if resp:
        return resp

    br = get_object_or_404(BorrowRequest, pk=pk)

    if br.status != BorrowRequest.STATUS_PENDING:
        messages.info(request, 'This request is not pending.')
        return redirect('admin_request_list')

    book = br.book
    if book.status != Book.STATUS_AVAILABLE:
        messages.error(request, 'Book is not available to issue.')
        return redirect('admin_request_list')

    # Mark request as approved
    br.status = BorrowRequest.STATUS_APPROVED
    br.save()

    # Create a borrow record with status Issued
    BorrowRecord.objects.create(
        user=br.user,
        book=book,
        status=BorrowRecord.STATUS_ISSUED,
        issue_date=timezone.now(),
    )

    # Update book status
    book.status = Book.STATUS_ISSUED
    book.save()

    messages.success(request, 'Borrow request approved and book issued.')
    return redirect('admin_request_list')


@login_required
def admin_request_reject(request, pk):
    resp = _require_admin(request)
    if resp:
        return resp

    br = get_object_or_404(BorrowRequest, pk=pk)

    if br.status != BorrowRequest.STATUS_PENDING:
        messages.info(request, 'This request is not pending.')
        return redirect('admin_request_list')

    br.status = BorrowRequest.STATUS_REJECTED
    br.save()
    messages.success(request, 'Borrow request rejected.')
    return redirect('admin_request_list')


@login_required
def admin_borrow_list(request):
    """Admin view: list borrow records (issued/returned)."""
    resp = _require_admin(request)
    if resp:
        return resp

    status_filter = request.GET.get('status', BorrowRecord.STATUS_ISSUED)
    records = BorrowRecord.objects.all()
    if status_filter in [BorrowRecord.STATUS_REQUESTED, BorrowRecord.STATUS_ISSUED, BorrowRecord.STATUS_RETURNED]:
        records = records.filter(status=status_filter)

    context = {
        'records': records,
        'status_filter': status_filter,
    }
    return render(request, 'books/admin_borrow_list.html', context)


@login_required
def admin_mark_returned(request, pk):
    """Admin action: mark an issued book as returned."""
    resp = _require_admin(request)
    if resp:
        return resp

    record = get_object_or_404(BorrowRecord, pk=pk)

    if record.status != BorrowRecord.STATUS_ISSUED:
        messages.info(request, 'This record is not currently issued.')
        return redirect('admin_borrow_list')

    if request.method == 'POST':
        # Mark as returned and compute any fine (optional simple rule)
        record.return_date = timezone.now()

        # Simple fine rule: 7 days free, then 10 units per extra day
        if record.issue_date:
            days = (record.return_date.date() - record.issue_date.date()).days
            overdue_days = max(0, days - BorrowRecord.BORROW_WINDOW_DAYS)
            record.fine_amount = overdue_days * 10
        else:
            record.fine_amount = 0

        record.status = BorrowRecord.STATUS_RETURNED
        record.fine_paid = (record.fine_amount == 0)
        record.extension_requested = False
        record.return_requested = False
        record.save()

        book = record.book
        book.status = Book.STATUS_AVAILABLE
        book.save()

        messages.success(request, 'Book marked as returned.')
        return redirect('admin_borrow_list')

    # Fallback: simple redirect if accessed via GET
    return redirect('admin_borrow_list')


@login_required
def user_my_borrows(request):
    """User view: see own borrow records."""
    records = BorrowRecord.objects.filter(user=request.user).select_related('book').order_by('-issue_date', '-id')
    context = {
        'records': records,
    }
    return render(request, 'books/user_my_borrows.html', context)


@login_required
def user_request_return(request, pk):
    """Allow a user to request a book return pickup."""
    record = get_object_or_404(BorrowRecord, pk=pk, user=request.user)

    if request.method != 'POST':
        return redirect(request.GET.get('next') or 'user_dashboard')

    if record.status != BorrowRecord.STATUS_ISSUED:
        messages.info(request, 'Only active borrows can be scheduled for return.')
    else:
        if not record.return_requested:
            record.return_requested = True
            record.save(update_fields=['return_requested'])
            messages.success(request, f'Return scheduled for "{record.book.title}". The library team will confirm shortly.')
        else:
            messages.info(request, 'You already requested a return for this book.')

    return redirect(request.GET.get('next') or 'user_dashboard')


@login_required
def user_request_extension(request, pk):
    """Allow a user to request due date extension."""
    record = get_object_or_404(BorrowRecord, pk=pk, user=request.user)

    if request.method != 'POST':
        return redirect(request.GET.get('next') or 'user_dashboard')

    if record.status != BorrowRecord.STATUS_ISSUED:
        messages.info(request, 'Extensions can only be requested for active borrows.')
    else:
        if not record.extension_requested:
            record.extension_requested = True
            record.save(update_fields=['extension_requested'])
            messages.success(request, f'Extension requested for "{record.book.title}". We will notify you once processed.')
        else:
            messages.info(request, 'You already have an extension request in review for this title.')

    return redirect(request.GET.get('next') or 'user_dashboard')


@login_required
def user_pay_fine(request, pk):
    """Mark a fine as paid for the user (simulated online payment)."""
    record = get_object_or_404(BorrowRecord, pk=pk, user=request.user)

    if request.method != 'POST':
        return redirect(request.GET.get('next') or 'user_dashboard')

    if record.fine_amount <= 0:
        messages.info(request, 'There is no outstanding fine for this record.')
    elif record.fine_paid:
        messages.info(request, 'This fine was already marked as paid.')
    else:
        record.fine_paid = True
        record.save(update_fields=['fine_paid'])
        messages.success(request, f'Thank you! Fine for "{record.book.title}" has been marked as paid.')

    return redirect(request.GET.get('next') or 'user_dashboard')
