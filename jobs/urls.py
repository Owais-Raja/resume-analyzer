from django.urls import path

from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.job_list_view, name='list'),
    path('match/', views.job_match_view, name='match'),
    path('recommended/', views.job_recommended_view, name='recommended'),
    path('<int:pk>/', views.job_detail_view, name='detail'),
]
