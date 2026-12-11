from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('admin-panel/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-panel/users/', views.admin_users_view, name='admin_users'),
    path('admin-panel/users/<int:user_id>/toggle/', views.admin_user_toggle_active_view, name='admin_user_toggle'),
    path('admin-panel/jobs/', views.admin_jobs_view, name='admin_jobs'),
    path('admin-panel/jobs/<int:job_id>/delete/', views.admin_job_delete_view, name='admin_job_delete'),
    path('admin-panel/analytics/', views.admin_analytics_view, name='admin_analytics'),
]
