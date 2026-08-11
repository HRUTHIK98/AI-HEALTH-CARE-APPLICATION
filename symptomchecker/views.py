from django.shortcuts import render

from ai_service import generate_ai_text


def symptom_checker(request):

    result = None
    error = None
    ai_response = None

    if request.method == "POST":

        try:

            # ==========================================
            # GET USER INPUT
            # ==========================================

            symptoms = request.POST.get(
                "symptoms",
                ""
            ).strip()

            severity = request.POST.get(
                "severity",
                ""
            )

            duration = request.POST.get(
                "duration",
                ""
            ).strip()


            # ==========================================
            # VALIDATION
            # ==========================================

            if not symptoms:

                error = (
                    "Please enter at least one symptom."
                )

            elif severity not in [
                "mild",
                "moderate",
                "severe"
            ]:

                error = (
                    "Please select a valid severity."
                )

            elif not duration:

                error = (
                    "Please enter how long you "
                    "have had the symptoms."
                )


            else:

                # ======================================
                # CREATE RESULT
                # ======================================

                result = {

                    "symptoms": symptoms,

                    "severity": severity,

                    "duration": duration,

                }


                # ======================================
                # GEMINI AI
                # ======================================

                try:

                    severity_text = {

                        "mild": "Mild",

                        "moderate": "Moderate",

                        "severe": "Severe",

                    }[severity]


                    # ==================================
                    # AI PROMPT
                    # ==================================

                    prompt = f"""
You are a health information assistant
inside an AI Healthcare application.

The user has provided the following symptoms:

Symptoms:
{symptoms}

Severity:
{severity_text}

Duration:
{duration}

Provide general health information based
on the symptoms.

Your response must:

1. Briefly summarize the symptoms.
2. Mention some common possible causes or
   conditions that can sometimes be associated
   with these symptoms.
3. Explain that these possibilities are NOT
   a diagnosis.
4. Give general self-care suggestions when
   appropriate.
5. Clearly explain warning signs that require
   urgent medical attention.
6. Recommend consulting a qualified healthcare
   professional when appropriate.

Do not diagnose the user.

Do not prescribe medication.

Do not provide medication dosages.

Do not claim to replace a doctor.

Keep the response simple and easy to understand.

Use headings and bullet points.

End with a clear medical disclaimer.
"""


                    # ==================================
                    # CALL GEMINI
                    # ==================================

                    ai_response, warning = generate_ai_text(
                        prompt,
                        "The AI service is currently unavailable, so here is a safe general response: "
                        "rest, monitor symptoms closely, and contact a qualified healthcare professional if they worsen or persist.",
                        model="gemini-3.1-flash-lite",
                    )

                    if warning:
                        error = warning

                except Exception as ai_error:

                    print(
                        "GEMINI SYMPTOM CHECKER ERROR:",
                        repr(ai_error)
                    )

                    error = (
                        "The symptom information was "
                        "received, but the AI response "
                        "could not be generated. "
                        "Please check your Gemini API "
                        "configuration."
                    )


        except Exception as general_error:

            print(
                "SYMPTOM CHECKER ERROR:",
                repr(general_error)
            )

            error = (
                "Something went wrong. "
                "Please enter valid information."
            )


    return render(

        request,

        "symptomchecker/symptom_checker.html",

        {

            "result": result,

            "ai_response": ai_response,

            "error": error,

        }

    )