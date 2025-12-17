from django.urls import path
from . import views
from .views import logout_view
from .views import admin_summary

urlpatterns = [
    path('logout/', logout_view, name='logout'),
    path('login/', views.custom_login, name='login'),       # 👈 login URL
    path('list/', views.bill_list, name='bill_list'),
    path('create/', views.create_bill, name='create_bill'),
    path('edit/<int:id>/', views.edit_bill, name='edit_bill'),
    path('admin-summary/', admin_summary, name='admin_summary'),
]
