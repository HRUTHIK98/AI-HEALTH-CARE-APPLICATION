from django.urls import path
from . import views

urlpatterns = [
    path("", views.hospital_locator, name="hospital_locator"),
]