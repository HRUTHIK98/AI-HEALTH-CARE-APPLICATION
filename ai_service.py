import logging
import os


try:
    from google import genai

except ImportError:  # pragma: no cover

    genai = None


logger = logging.getLogger(__name__)


# ============================================================
# GEMINI MODEL
# ============================================================

def get_gemini_model() -> str:

    return (
        os.environ.get(
            "GEMINI_MODEL",
            "gemini-3.1-flash-lite"
        ).strip()
        or "gemini-3.1-flash-lite"
    )


# ============================================================
# TEXT-ONLY AI
# ============================================================

def generate_ai_text(
    prompt: str,
    fallback_text: str,
    model: str | None = None
):

    """
    Generate an AI response using Gemini.

    Used for text-only requests.
    """

    api_key = os.environ.get(
        "GEMINI_API_KEY",
        ""
    ).strip()

    model_name = (
        model or get_gemini_model()
    ).strip()

    # --------------------------------------------------------
    # CHECK API KEY
    # --------------------------------------------------------

    if not api_key:

        logger.warning(
            "GEMINI_API_KEY is not configured."
        )

        return (
            fallback_text,
            "AI service is not configured."
        )

    # --------------------------------------------------------
    # CHECK GEMINI PACKAGE
    # --------------------------------------------------------

    if genai is None:

        logger.warning(
            "google-genai package is missing."
        )

        return (
            fallback_text,
            "The Google Gemini AI package is not "
            "available in this environment."
        )

    # --------------------------------------------------------
    # CALL GEMINI
    # --------------------------------------------------------

    try:

        client = genai.Client(
            api_key=api_key
        )

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        text = getattr(
            response,
            "text",
            None
        )

        if text and str(text).strip():

            return (
                str(text).strip(),
                None
            )

        logger.warning(
            "Gemini returned an empty response."
        )

    except Exception:

        logger.exception(
            "Gemini API request failed."
        )

    return (
        fallback_text,
        "The live AI service is temporarily unavailable."
    )


# ============================================================
# MEDICAL REPORT AI ANALYSIS
# ============================================================

def generate_ai_report_analysis(
    file_path: str,
    prompt: str,
    fallback_text: str,
    model: str | None = None
):

    """
    Upload a medical report file to Gemini and analyze it.

    Supported:
        PDF
        JPG
        JPEG
        PNG
    """

    api_key = os.environ.get(
        "GEMINI_API_KEY",
        ""
    ).strip()

    model_name = (
        model or get_gemini_model()
    ).strip()

    # --------------------------------------------------------
    # CHECK API KEY
    # --------------------------------------------------------

    if not api_key:

        logger.warning(
            "GEMINI_API_KEY is not configured."
        )

        return (
            fallback_text,
            "AI service is not configured."
        )

    # --------------------------------------------------------
    # CHECK PACKAGE
    # --------------------------------------------------------

    if genai is None:

        logger.warning(
            "google-genai package is missing."
        )

        return (
            fallback_text,
            "The Google Gemini AI package is not "
            "available in this environment."
        )

    # --------------------------------------------------------
    # CHECK FILE
    # --------------------------------------------------------

    if not file_path:

        return (
            fallback_text,
            "No medical report file was provided."
        )

    if not os.path.exists(file_path):

        return (
            fallback_text,
            "The uploaded medical report file "
            "could not be found."
        )

    if os.path.getsize(file_path) == 0:

        return (
            fallback_text,
            "The uploaded medical report file is empty."
        )

    # --------------------------------------------------------
    # SEND FILE TO GEMINI
    # --------------------------------------------------------

    try:

        client = genai.Client(
            api_key=api_key
        )

        logger.info(
            "Uploading medical report to Gemini: %s",
            file_path
        )

        uploaded_file = client.files.upload(
            file=file_path
        )

        response = client.models.generate_content(
            model=model_name,
            contents=[
                uploaded_file,
                prompt
            ]
        )

        text = getattr(
            response,
            "text",
            None
        )

        if text and str(text).strip():

            return (
                str(text).strip(),
                None
            )

        logger.warning(
            "Gemini returned an empty medical report analysis."
        )

    except Exception:

        logger.exception(
            "Gemini medical report analysis failed."
        )

    return (
        fallback_text,
        "The live AI service is temporarily unavailable, "
        "so the medical report could not be analyzed."
    )


# ============================================================
# PRESCRIPTION AI ANALYSIS
# ============================================================

def generate_ai_prescription_analysis(
    file_path: str,
    prompt: str,
    fallback_text: str,
    model: str | None = None
):

    """
    Upload a prescription/healthcare document to Gemini
    and analyze the actual uploaded file.

    Supported:
        PDF
        JPG
        JPEG
        PNG
    """

    api_key = os.environ.get(
        "GEMINI_API_KEY",
        ""
    ).strip()

    model_name = (
        model or get_gemini_model()
    ).strip()

    # --------------------------------------------------------
    # CHECK API KEY
    # --------------------------------------------------------

    if not api_key:

        logger.warning(
            "GEMINI_API_KEY is not configured."
        )

        return (
            fallback_text,
            "AI service is not configured."
        )

    # --------------------------------------------------------
    # CHECK GEMINI PACKAGE
    # --------------------------------------------------------

    if genai is None:

        logger.warning(
            "google-genai package is missing."
        )

        return (
            fallback_text,
            "The Google Gemini AI package is not "
            "available in this environment."
        )

    # --------------------------------------------------------
    # CHECK FILE
    # --------------------------------------------------------

    if not file_path:

        logger.warning(
            "No prescription file path was provided."
        )

        return (
            fallback_text,
            "No prescription file was provided."
        )

    if not os.path.exists(file_path):

        logger.warning(
            "Prescription file does not exist: %s",
            file_path
        )

        return (
            fallback_text,
            "The uploaded prescription file "
            "could not be found."
        )

    # --------------------------------------------------------
    # CHECK EMPTY FILE
    # --------------------------------------------------------

    if os.path.getsize(file_path) == 0:

        logger.warning(
            "Prescription file is empty: %s",
            file_path
        )

        return (
            fallback_text,
            "The uploaded prescription file is empty."
        )

    # --------------------------------------------------------
    # UPLOAD FILE TO GEMINI
    # --------------------------------------------------------

    try:

        client = genai.Client(
            api_key=api_key
        )

        logger.info(
            "Uploading prescription to Gemini: %s",
            file_path
        )

        uploaded_file = client.files.upload(
            file=file_path
        )

        logger.info(
            "Prescription uploaded successfully."
        )

        # ----------------------------------------------------
        # SEND ACTUAL FILE + PROMPT
        # ----------------------------------------------------

        response = client.models.generate_content(
            model=model_name,
            contents=[
                uploaded_file,
                prompt
            ]
        )

        # ----------------------------------------------------
        # GET RESPONSE
        # ----------------------------------------------------

        text = getattr(
            response,
            "text",
            None
        )

        if text and str(text).strip():

            logger.info(
                "Prescription AI analysis completed."
            )

            return (
                str(text).strip(),
                None
            )

        logger.warning(
            "Gemini returned an empty prescription analysis."
        )

    except Exception:

        logger.exception(
            "Gemini prescription analysis failed."
        )

    return (
        fallback_text,
        "The live AI service is temporarily unavailable, "
        "so the prescription could not be analyzed."
    )