from django.urls import path
from detector import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/predict', views.predict, name='predict'),
    path('api/health', views.health, name='health'),
]
