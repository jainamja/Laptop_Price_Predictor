from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('predict/', views.predict, name='predict'),
    path('history/', views.history, name='history'),
    path('history/delete/<int:pk>/', views.delete_history, name='delete_history'),
    path('analytics/', views.analytics, name='analytics'),
    path('about/', views.about, name='about'),
    path('api/predict/', views.api_predict, name='api_predict'),
    path('digital-twin/', views.digital_twin, name='digital_twin'),
    path('api/digital-twin/simulate/', views.api_digital_twin_simulate, name='api_digital_twin_simulate'),
]
