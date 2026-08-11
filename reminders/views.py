from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date

from .models import MedicineReminder


# ============================================================
# REMINDER LIST
# ============================================================

@login_required
def reminder_list(request):

    reminders = MedicineReminder.objects.filter(
        user=request.user
    ).order_by("reminder_time")

    today = date.today()

    for reminder in reminders:

        # Total number of days
        reminder.total_days = (
            reminder.end_date - reminder.start_date
        ).days + 1

        # Before the medicine course starts
        if today < reminder.start_date:

            reminder.current_day = 0

        # After the medicine course has finished
        elif today > reminder.end_date:

            reminder.current_day = reminder.total_days

        # Currently taking medicine
        else:

            reminder.current_day = (
                today - reminder.start_date
            ).days + 1

    return render(
        request,
        "reminders/reminder_list.html",
        {
            "reminders": reminders
        }
    )


# ============================================================
# ADD REMINDER
# ============================================================

@login_required
def add_reminder(request):

    error = None

    if request.method == "POST":

        medicine_name = request.POST.get(
            "medicine_name",
            ""
        ).strip()

        dosage = request.POST.get(
            "dosage",
            ""
        ).strip()

        reminder_time = request.POST.get(
            "reminder_time",
            ""
        )

        start_date = request.POST.get(
            "start_date",
            ""
        )

        end_date = request.POST.get(
            "end_date",
            ""
        )

        notes = request.POST.get(
            "notes",
            ""
        ).strip()

        # ----------------------------------------
        # VALIDATION
        # ----------------------------------------

        if not medicine_name:

            error = "Please enter the medicine name."

        elif not reminder_time:

            error = "Please select a reminder time."

        elif not start_date:

            error = "Please select the start date."

        elif not end_date:

            error = "Please select the end date."

        elif end_date < start_date:

            error = "End date cannot be before start date."

        else:

            # ----------------------------------------
            # SAVE REMINDER
            # ----------------------------------------

            MedicineReminder.objects.create(
                user=request.user,
                medicine_name=medicine_name,
                dosage=dosage,
                reminder_time=reminder_time,
                start_date=start_date,
                end_date=end_date,
                notes=notes
            )

            return redirect("reminder_list")

    # ----------------------------------------
    # SHOW ADD REMINDER PAGE
    # ----------------------------------------

    return render(
        request,
        "reminders/addreminders.html",
        {
            "error": error
        }
    )


# ============================================================
# MARK MEDICINE AS TAKEN / NOT TAKEN
# ============================================================

@login_required
def mark_taken(request, reminder_id):

    reminder = get_object_or_404(
        MedicineReminder,
        id=reminder_id,
        user=request.user
    )

    reminder.is_taken = not reminder.is_taken

    reminder.save()

    return redirect("reminder_list")


# ============================================================
# DELETE REMINDER
# ============================================================

@login_required
def delete_reminder(request, reminder_id):

    reminder = get_object_or_404(
        MedicineReminder,
        id=reminder_id,
        user=request.user
    )

    if request.method == "POST":

        reminder.delete()

    return redirect("reminder_list")