from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Prescription

from ai_service import (
    generate_ai_text,
    generate_ai_prescription_analysis,
)


# ============================================================
# PRESCRIPTION UPLOAD
# ============================================================

@login_required
def prescription_chat(request):

    error = None

    if request.method == "POST":

        prescription_file = request.FILES.get(
            "prescription_file"
        )

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not prescription_file:

            error = "Please select a prescription file."

        else:

            # ------------------------------------------------
            # ALLOWED FILE TYPES
            # ------------------------------------------------

            allowed_types = [
                "application/pdf",
                "image/jpeg",
                "image/png",
                "image/jpg",
            ]

            if prescription_file.content_type not in allowed_types:

                error = (
                    "Please upload a valid prescription "
                    "in PDF, JPG, or PNG format."
                )

            # ------------------------------------------------
            # FILE SIZE
            # ------------------------------------------------

            elif prescription_file.size > 10 * 1024 * 1024:

                error = "File size must be less than 10 MB."

            else:

                # ------------------------------------------------
                # SAVE PRESCRIPTION
                # ------------------------------------------------

                prescription = Prescription.objects.create(
                    user=request.user,
                    prescription_file=prescription_file
                )

                return redirect(
                    "prescription_result",
                    prescription_id=prescription.id
                )

    return render(
        request,
        "prescriptionchat/prescription_chat.html",
        {
            "error": error
        }
    )


# ============================================================
# PRESCRIPTION RESULT + GEMINI AI ANALYSIS
# ============================================================

@login_required
def prescription_result(request, prescription_id):

    prescription = get_object_or_404(
        Prescription,
        id=prescription_id,
        user=request.user
    )

    # ========================================================
    # IF ALREADY ANALYZED
    # ========================================================

    if prescription.analysis:

        return render(
            request,
            "prescriptionchat/prescription_result.html",
            {
                "prescription": prescription
            }
        )

    # ========================================================
    # GEMINI AI ANALYSIS
    # ========================================================

    try:

        # ====================================================
        # AI PROMPT
        # ====================================================

        prompt = """
You are an AI assistant inside an AI Healthcare application.

Carefully analyze the uploaded prescription or healthcare
document.

FIRST determine whether the uploaded document appears to be
a genuine prescription or healthcare-related medical
document.

If it is NOT a prescription or healthcare-related document,
respond ONLY with:

INVALID_PRESCRIPTION

If it IS a valid prescription or healthcare-related document,
provide a patient-friendly explanation.

IMPORTANT:

Use ONLY information that can reasonably be obtained from
the uploaded document.

Do not invent medicine names.

Do not invent dosage.

Do not invent duration.

Do not invent diagnosis.

Do not prescribe new medicines.

Do not tell the patient to stop or change prescribed
medication.

Use these EXACT sections:

1. PRESCRIPTION SUMMARY

Explain briefly what the prescription is generally about.

2. MEDICINE EXPLANATION

For every medicine actually mentioned in the prescription,
provide:

- Medicine name
- Strength, if written
- Dosage, if written
- Frequency, if written
- Duration, if written
- Purpose/use, if stated or reasonably clear

If something is not visible in the prescription, say:

"Not clearly mentioned in the prescription."

3. FOOD AND LIFESTYLE GUIDANCE

Give general and safe food, hydration, rest and lifestyle
suggestions relevant to the information visible in the
prescription.

Do NOT claim that food can cure a disease.

Do NOT give dangerous or highly restrictive diets.

If the medical condition is unclear, provide only general
healthy lifestyle guidance.

4. SIMPLE EXPLANATION

Explain the prescription in simple language.

Explain important medical terms in a way that a normal
patient can understand.

5. QUESTIONS TO ASK A DOCTOR OR PHARMACIST

Give useful questions such as:

- What is each medicine for?
- When should I take each medicine?
- Should I take it with food or after food?
- How long should I take it?
- Are there any common side effects?
- Are there any foods or medicines I should avoid?
- What should I do if I miss a dose?

6. MEDICATION SAFETY

Clearly explain:

- This AI does not prescribe medicines.
- Follow the prescription provided by the doctor.
- Do not start a new medicine based only on AI advice.
- Do not stop prescribed medicine without speaking with
  the prescribing doctor or pharmacist.
- Do not increase or decrease the dosage without medical
  advice.
- Medication changes should be discussed with a qualified
  doctor or pharmacist.

Do not diagnose diseases.

Do not claim to cure diseases.

Do not recommend replacing prescribed medicines.

Do not use markdown tables.

Use clear headings and bullet points.
"""

        # ====================================================
        # GET ACTUAL UPLOADED FILE PATH
        # ====================================================

        file_path = prescription.prescription_file.path

        # ====================================================
        # SEND FILE + PROMPT TO GEMINI
        # ====================================================

        ai_result, warning = generate_ai_prescription_analysis(
            file_path=file_path,
            prompt=prompt,
            fallback_text=(
                "The AI service is currently unavailable, "
                "so the prescription could not be analyzed "
                "live right now. Please review the document "
                "with a qualified pharmacist or doctor."
            ),
            model="gemini-3.1-flash-lite",
        )

        # ----------------------------------------------------
        # WARNING
        # ----------------------------------------------------

        if warning:
            print(
                "PRESCRIPTION AI WARNING:",
                warning
            )

        # ----------------------------------------------------
        # CLEAN RESPONSE
        # ----------------------------------------------------

        ai_result = (ai_result or "").strip()

        # ====================================================
        # INVALID PRESCRIPTION
        # ====================================================

        if ai_result == "INVALID_PRESCRIPTION":

            prescription.analysis = (
                "INVALID_PRESCRIPTION"
            )

        # ====================================================
        # VALID PRESCRIPTION
        # ====================================================

        else:

            prescription.analysis = ai_result

        prescription.save()

    # ========================================================
    # AI ERROR
    # ========================================================

    except Exception as e:

        print(
            "PRESCRIPTION AI ERROR:",
            repr(e)
        )

        prescription.analysis = (
            "The prescription was uploaded successfully, "
            "but AI analysis could not be completed.\n\n"
            "Please check your Gemini API configuration "
            "and try again."
        )

        prescription.save()

    # ========================================================
    # SHOW RESULT
    # ========================================================

    return render(
        request,
        "prescriptionchat/prescription_result.html",
        {
            "prescription": prescription
        }
    )


# ============================================================
# ASK QUESTION ABOUT PRESCRIPTION
# ============================================================

@login_required
def prescription_question(request, prescription_id):

    prescription = get_object_or_404(
        Prescription,
        id=prescription_id,
        user=request.user,
    )

    question = ""
    ai_answer = ""

    if request.method == "POST":

        question = request.POST.get(
            "question",
            ""
        ).strip()

        if question:

            try:

                prompt = f"""
You are an AI assistant helping a patient understand their prescription.

Use only the prescription analysis provided below.

If the information is not mentioned, say so clearly.

Do not diagnose diseases.

Do not prescribe medication.

Do not recommend starting, stopping, increasing,
or decreasing medication.

Prescription analysis:

{prescription.analysis}

Patient question:

{question}
"""

                ai_answer, warning = generate_ai_text(
                    prompt,
                    (
                        "The AI service is currently unavailable, "
                        "so I cannot answer this question live "
                        "right now. Please contact a qualified "
                        "pharmacist or doctor for guidance."
                    ),
                    model="gemini-3.1-flash-lite",
                )

                ai_answer = (ai_answer or "").strip()

                if warning:

                    print(
                        "PRESCRIPTION QUESTION WARNING:",
                        warning
                    )

            except Exception as e:

                print(
                    "PRESCRIPTION QUESTION ERROR:",
                    repr(e)
                )

                ai_answer = (
                    "The AI could not answer that question "
                    "right now. Please try again later."
                )

    return render(
        request,
        "prescriptionchat/prescription_result.html",
        {
            "prescription": prescription,
            "question": question,
            "ai_answer": ai_answer,
        }
    )


# ============================================================
# PRESCRIPTION HISTORY
# ============================================================

@login_required
def prescription_history(request):

    prescriptions = Prescription.objects.filter(
        user=request.user
    ).order_by("-uploaded_at")

    return render(
        request,
        "prescriptionchat/prescription_history.html",
        {
            "prescriptions": prescriptions
        }
    )