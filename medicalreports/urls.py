from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.medical_report,
        name="medical_report"
    ),

    path(
        "result/<int:report_id>/",
        views.medical_report_result,
        name="medical_report_result"
    ),

]