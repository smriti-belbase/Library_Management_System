from django.urls import path
from . import views

urlpatterns = [
    # Admin-side book management
    path('', views.book_list, name='book_list'),
    path('add/', views.book_create, name='book_create'),
    path('<int:pk>/edit/', views.book_update, name='book_update'),
    path('<int:pk>/delete/', views.book_delete, name='book_delete'),

    # Admin-side borrow request / record management
    path('requests/', views.admin_request_list, name='admin_request_list'),
    path('requests/<int:pk>/approve/', views.admin_request_approve, name='admin_request_approve'),
    path('requests/<int:pk>/reject/', views.admin_request_reject, name='admin_request_reject'),
    path('borrows/', views.admin_borrow_list, name='admin_borrow_list'),
    path('borrows/<int:pk>/return/', views.admin_mark_returned, name='admin_mark_returned'),

    # User-side browsing/searching books
    path('browse/', views.user_book_list, name='user_book_list'),
    path('browse/<int:pk>/', views.user_book_detail, name='user_book_detail'),
    path('browse/<int:pk>/request/', views.request_borrow, name='request_borrow'),
    path('my/borrows/', views.user_my_borrows, name='user_my_borrows'),
    path('my/borrows/<int:pk>/return-request/', views.user_request_return, name='user_request_return'),
    path('my/borrows/<int:pk>/extend/', views.user_request_extension, name='user_request_extension'),
    path('my/borrows/<int:pk>/pay-fine/', views.user_pay_fine, name='user_pay_fine'),
]
