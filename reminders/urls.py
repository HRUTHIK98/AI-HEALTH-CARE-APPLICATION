from django.urls import path

from . import views


urlpatterns = [

    path(
        "",
        views.reminder_list,
        name="reminder_list"
    ),

    path(
        "add/",
        views.add_reminder,
        name="add_reminder"
    ),

    path(
        "taken/<int:reminder_id>/",
        views.mark_taken,
        name="mark_taken"
    ),

    path(
        "delete/<int:reminder_id>/",
        views.delete_reminder,
        name="delete_reminder"
    ),

]