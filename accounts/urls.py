from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/update/', views.profile_update, name='profile_update'),
    path('password/change/', views.change_password, name='change_password'),
    # Legacy URLs still work but delegate to dashboard app
    path('admin/dashboard/', views.admin_dashboard, name='legacy_admin_dashboard'),
    path('user/dashboard/', views.user_dashboard, name='legacy_user_dashboard'),
]
