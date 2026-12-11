from django.urls import path

from . import views

app_name = 'resumes'

urlpatterns = [
    path('', views.resume_list_view, name='list'),
    path('upload/', views.resume_upload_view, name='upload'),
    path('<int:pk>/', views.resume_detail_view, name='detail'),
    path('<int:pk>/rename/', views.resume_rename_view, name='rename'),
    path('<int:pk>/delete/', views.resume_delete_view, name='delete'),
    path('<int:pk>/download/', views.resume_download_view, name='download'),
]
