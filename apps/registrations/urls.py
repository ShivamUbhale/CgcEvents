from django.urls import path
from . import views

app_name = 'registrations'

urlpatterns = [
    path('', views.MyRegistrationsView.as_view(), name='my_registrations'),
    path('event/<slug:slug>/', views.RegisterForEventView.as_view(), name='register'),
    path('cancel/<int:pk>/', views.cancel_registration, name='cancel'),
]
