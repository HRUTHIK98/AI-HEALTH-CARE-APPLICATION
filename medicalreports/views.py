from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import MedicalReport

from ai_service import generate_ai_report_analysis


# ============================================================
# UPLOAD MEDICAL REPORT
# ============================================================

@login_required
def medical_report(request):

    error = None

    if request.method == "POST":

        report_file = request.FILES.get("report_file")

        # ----------------------------------------------------
        # CHECK FILE EXISTS
        # ----------------------------------------------------

        if not report_file:

            error = "Please select a medical report file."

        else:

            # ------------------------------------------------
            # ALLOWED FILE TYPES
            # ------------------------------------------------

            allowed_types = [
                "application/pdf",
                "image/jpeg",
                "image/png",
            ]

            if report_file.content_type not in allowed_types:

                error = (
                    "Please upload a valid medical report "
                    "in PDF, JPG, or PNG format."
                )

            # ------------------------------------------------
            # FILE SIZE
            # ------------------------------------------------

            elif report_file.size > 10 * 1024 * 1024:

                error = "File size must be less than 10 MB."

            else:

                # --------------------------------------------
                # SAVE REPORT
                # --------------------------------------------

                report = MedicalReport.objects.create(
                    user=request.user,
                    report_file=report_file
                )

                return redirect(
                    "medical_report_result",
                    report_id=report.id
                )

    return render(
        request,
        "medicalreports/medical_report.html",
        {
            "error": error
        }
    )


# ============================================================
# MEDICAL REPORT RESULT + AI ANALYSIS
# ============================================================

@login_required
def medical_report_result(request, report_id):

    report = get_object_or_404(
        MedicalReport,
        id=report_id,
        user=request.user
    )

    # --------------------------------------------------------
    # VARIABLES
    # --------------------------------------------------------

    invalid_report = False
    analysis_done = False
    error = None

    # --------------------------------------------------------
    # IF ALREADY ANALYZED
    # --------------------------------------------------------

    if report.summary:

        if report.summary == "INVALID_MEDICAL_REPORT":

            invalid_report = True

        else:

            analysis_done = True

        return render(
            request,
            "medicalreports/medical_report_result.html",
            {
                "report": report,
                "invalid_report": invalid_report,
                "analysis_done": analysis_done,
                "error": error,
            }
        )

    # --------------------------------------------------------
    # AI ANALYSIS
    # --------------------------------------------------------

    try:

        # ====================================================
        # GET UPLOADED FILE PATH
        # ====================================================

        file_path = report.report_file.path

        # ====================================================
        # AI PROMPT
        # ====================================================

        prompt = """
You are an AI assistant inside an AI Healthcare application.

Analyze the uploaded file carefully.

IMPORTANT FIRST STEP:

Determine whether the uploaded file appears to be
a genuine medical or healthcare-related document.

Examples include:

- Blood test report
- Laboratory report
- Medical examination report
- Diagnostic report
- Prescription
- Scan report
- X-ray report
- MRI report
- CT scan report
- Ultrasound report
- Health checkup report
- Hospital report
- Doctor's report

If the uploaded file is NOT a medical or healthcare-related
document, respond EXACTLY with:

INVALID_MEDICAL_REPORT

Do not add anything else.

If the uploaded file IS a medical report, provide a clear
and simple analysis.

Use the following sections:

1. REPORT TYPE

Identify what type of medical report this appears to be.

2. IMPORTANT FINDINGS

List the important findings from the report.

3. TEST RESULTS

List important test names, measured values, units,
and reference ranges when they are clearly available.

Do NOT invent missing values.

4. POSSIBLE ABNORMAL RESULTS

Point out values that appear outside the reference
range shown in the report.

Do not diagnose the patient.

5. SIMPLE EXPLANATION

Explain important medical terms and findings
in simple language.

6. MEDICINES MENTIONED IN THE REPORT

List medicines ONLY if they are actually mentioned
in the uploaded report.

For every medicine mentioned, provide:

- Medicine name
- Strength or dosage if written in the report
- What the report says it is for, if stated

Do NOT invent medicines.

Do NOT prescribe new medicines.

Do NOT recommend starting, stopping, or changing
any medicine.

7. QUESTIONS TO ASK A DOCTOR

Give useful questions the patient could discuss
with a qualified healthcare professional.

8. IMPORTANT NOTICE

Clearly state that this is general health information,
not a medical diagnosis or treatment recommendation.

Do not claim to diagnose or cure a disease.

Do not prescribe medication.

Do not tell the user to change medication without
consulting a qualified healthcare professional.

Use clear headings and bullet points.

Do not use a markdown table.
"""

        # ====================================================
        # SEND ACTUAL FILE + PROMPT TO GEMINI
        # ====================================================

        ai_result, warning = generate_ai_report_analysis(
            file_path=file_path,
            prompt=prompt,
            fallback_text=(
                "The AI service is currently unavailable. "
                "The report could not be analyzed live right now. "
                "Please contact a qualified doctor for a proper "
                "clinical review."
            ),
            model="gemini-3.1-flash-lite",
        )

        # ----------------------------------------------------
        # WARNING
        # ----------------------------------------------------

        if warning:
            error = warning

        # ----------------------------------------------------
        # CLEAN RESPONSE
        # ----------------------------------------------------

        ai_result = (ai_result or "").strip()

        # ====================================================
        # INVALID MEDICAL REPORT
        # ====================================================

        if ai_result == "INVALID_MEDICAL_REPORT":

            report.summary = "INVALID_MEDICAL_REPORT"
            report.medicine_information = ""

            report.save()

            invalid_report = True
            analysis_done = False

        # ====================================================
        # VALID MEDICAL REPORT
        # ====================================================

        else:

            report.summary = ai_result

            report.medicine_information = (
                "Medicines mentioned in the uploaded "
                "medical report are shown in the "
                "AI Medical Report Analysis above."
            )

            report.save()

            analysis_done = True
            invalid_report = False

    # ========================================================
    # AI ERROR
    # ========================================================

    except Exception as e:

        print(
            "MEDICAL REPORT AI ERROR:",
            repr(e)
        )

        error = (
            "The medical report was uploaded successfully, "
            "but AI analysis could not be completed. "
            "Please check your Gemini API configuration "
            "and try again."
        )

        analysis_done = False
        invalid_report = False

    # ========================================================
    # SHOW RESULT PAGE
    # ========================================================

    return render(
        request,
        "medicalreports/medical_report_result.html",
        {
            "report": report,
            "invalid_report": invalid_report,
            "analysis_done": analysis_done,
            "error": error,
        }
    )