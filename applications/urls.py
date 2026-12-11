from django.urls import path

from . import views

app_name = 'applications'

urlpatterns = [
    path('', views.application_list_view, name='list'),
    path('add/', views.application_add_view, name='add'),
    path('<int:pk>/update/', views.application_update_view, name='update'),
    path('<int:pk>/delete/', views.application_delete_view, name='delete'),
]
