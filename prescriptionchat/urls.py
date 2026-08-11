from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.prescription_chat,
        name="prescription_chat"
    ),

    path(
        "result/<int:prescription_id>/",
        views.prescription_result,
        name="prescription_result"
    ),

    path(
        "question/<int:prescription_id>/",
        views.prescription_question,
        name="prescription_question"
    ),

     path("history/",views.prescription_history,name="prescription_history"
    ),

]