from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    path('reset-password/<int:user_id>/', views.reset_password, name='reset_password'),
    path('dashboard/', views.users_dashboard, name='dashboard'),
    path('add/', views.add_user, name='add_user'),
    path('<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('<int:user_id>/delete/', views.delete_user, name='delete_user'),
]