from django.shortcuts import render
from google import genai
import os


# ============================================================
# FALLBACK RESPONSE
# ============================================================

def _fallback_response(message):
    """
    Used only when the Gemini API cannot be reached.

    This gives the user a basic safe response instead
    of showing a Django error page.
    """

    text = (message or "").lower()

    if any(
        word in text
        for word in [
            "fever",
            "pain",
            "headache",
            "cough",
            "fatigue",
            "nausea",
            "dizziness",
            "sore throat",
        ]
    ):
        return (
            "The AI service is temporarily unavailable.\n\n"
            "For general wellness support:\n"
            "- Rest and stay hydrated.\n"
            "- Monitor your symptoms.\n"
            "- Avoid self-diagnosis.\n"
            "- Consult a qualified healthcare professional "
            "if symptoms persist or become worse.\n\n"
            "If you experience severe breathing difficulty, "
            "chest pain, confusion, sudden weakness, heavy "
            "bleeding, or another emergency symptom, seek "
            "urgent medical care immediately.\n\n"
            "This information is general guidance only and "
            "is not a medical diagnosis."
        )

    return (
        "The AI service is temporarily unavailable.\n\n"
        "Please try again in a moment. For health-related "
        "concerns, consult a qualified healthcare professional "
        "when appropriate.\n\n"
        "This information is general guidance only and does "
        "not replace professional medical advice."
    )


# ============================================================
# AI HEALTH ASSISTANT
# ============================================================

def health_assistant(request):

    response = None
    error = None

    # --------------------------------------------------------
    # HANDLE USER MESSAGE
    # --------------------------------------------------------

    if request.method == "POST":

        message = request.POST.get(
            "message",
            ""
        ).strip()

        # ----------------------------------------------------
        # EMPTY MESSAGE
        # ----------------------------------------------------

        if not message:

            error = "Please enter a health-related question."

        else:

            try:

                # =================================================
                # GET GEMINI API KEY
                # =================================================

                api_key = os.environ.get(
                    "GEMINI_API_KEY"
                )

                if not api_key:

                    raise Exception(
                        "GEMINI_API_KEY environment variable "
                        "is not configured."
                    )

                # =================================================
                # CREATE GEMINI CLIENT
                # =================================================

                client = genai.Client(
                    api_key=api_key
                )

                # =================================================
                # AI PROMPT
                # =================================================

                prompt = f"""
You are an AI Health Assistant inside a healthcare
information application.

Your job is to provide clear, simple and responsible
general health information.

IMPORTANT RULES:

1. Do not diagnose diseases.
2. Do not prescribe medicines.
3. Do not recommend changing prescribed medication.
4. Do not tell the user to stop or start medication.
5. Do not claim to replace a doctor, pharmacist,
   or other healthcare professional.
6. If the user describes a possible emergency,
   clearly recommend seeking urgent medical care.
7. Explain medical terms in simple language.
8. Give practical general wellness information when
   appropriate.
9. Do not invent medical facts.
10. Be concise but helpful.

User's question:

{message}
"""

                # =================================================
                # SEND REQUEST TO GEMINI
                # =================================================

                result = client.models.generate_content(

                    model="gemini-3.1-flash-lite",

                    contents=prompt
                )

                # =================================================
                # GET RESPONSE TEXT
                # =================================================

                if result and result.text:

                    response = result.text.strip()

                else:

                    raise Exception(
                        "Gemini returned an empty response."
                    )

            # ====================================================
            # HANDLE AI/API ERRORS
            # ====================================================

            except Exception as e:

                print(
                    "GEMINI AI ERROR:",
                    repr(e)
                )

                response = _fallback_response(
                    message
                )

                error = (
                    "The live AI service is temporarily "
                    "unavailable. Showing general guidance "
                    "instead."
                )

    # ========================================================
    # DISPLAY PAGE
    # ========================================================

    return render(
        request,
        "assistant/chat.html",
        {
            "response": response,
            "error": error,
        }
    )