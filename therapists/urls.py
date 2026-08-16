from django.urls import path
from . import views

app_name = 'therapists'

urlpatterns = [
    path('', views.therapist_list, name='list'),
    path('<int:pk>/', views.therapist_detail, name='detail'),
]
