from django.contrib import admin
from django.urls import path
from resumes import views

urlpatterns = [
    path("", views.home, name="home"),
    path("admin/", admin.site.urls),
    path("upload/", views.upload_resume, name="upload_resume"),
    path("resumes/", views.resume_list, name="resume_list"),
    path("<int:pk>/", views.resume_detail, name="resume_detail"),
    path('resumes/<int:pk>/delete/', views.delete_resume, name='delete_resume'), 
    path("dashboard/", views.dashboard, name="dashboard"),
]
