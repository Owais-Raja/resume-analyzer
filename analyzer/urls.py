from django.urls import path

from . import views

app_name = 'analyzer'

urlpatterns = [
    path('', views.analyzer_index_view, name='index'),
    path('start/<int:resume_id>/', views.analyzer_start_view, name='start'),
    path('report/<int:pk>/', views.analyzer_report_view, name='report'),
    path('report/<int:pk>/pdf/', views.analyzer_report_pdf_view, name='report_pdf'),
    path('history/', views.analyzer_history_view, name='history'),
    path('compare/', views.analyzer_compare_view, name='compare'),
]
