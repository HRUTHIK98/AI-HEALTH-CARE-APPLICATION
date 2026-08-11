from django.shortcuts import render

from ai_service import generate_ai_text


def meal_planner(request):

    result = None
    error = None
    ai_meal_plan = None

    if request.method == "POST":

        try:

            # ==========================================
            # GET USER INPUT
            # ==========================================

            age = int(
                request.POST.get("age")
            )

            gender = request.POST.get(
                "gender"
            )

            height = float(
                request.POST.get("height")
            )

            weight = float(
                request.POST.get("weight")
            )

            activity = request.POST.get(
                "activity"
            )

            goal = request.POST.get(
                "goal"
            )


            # ==========================================
            # VALIDATION
            # ==========================================

            if age <= 0 or age > 120:

                error = (
                    "Please enter a valid age."
                )

            elif height <= 0:

                error = (
                    "Please enter a valid height."
                )

            elif weight <= 0:

                error = (
                    "Please enter a valid weight."
                )

            elif gender not in ["male", "female"]:

                error = (
                    "Please select a valid gender."
                )

            elif activity not in [
                "sedentary",
                "light",
                "moderate",
                "active",
                "very_active"
            ]:

                error = (
                    "Please select a valid activity level."
                )

            elif goal not in [
                "lose",
                "maintain",
                "gain"
            ]:

                error = (
                    "Please select a valid goal."
                )


            else:

                # ======================================
                # BMI
                # ======================================

                height_m = height / 100

                bmi = weight / (
                    height_m * height_m
                )


                # ======================================
                # BMR
                # ======================================

                if gender == "male":

                    bmr = (
                        10 * weight
                        + 6.25 * height
                        - 5 * age
                        + 5
                    )

                else:

                    bmr = (
                        10 * weight
                        + 6.25 * height
                        - 5 * age
                        - 161
                    )


                # ======================================
                # ACTIVITY MULTIPLIER
                # ======================================

                activity_multiplier = {

                    "sedentary": 1.2,

                    "light": 1.375,

                    "moderate": 1.55,

                    "active": 1.725,

                    "very_active": 1.9,

                }


                calories = (
                    bmr
                    * activity_multiplier[activity]
                )


                # ======================================
                # GOAL ADJUSTMENT
                # ======================================

                if goal == "lose":

                    calories -= 400

                elif goal == "gain":

                    calories += 300


                calories = max(
                    1200,
                    round(calories)
                )


                # ======================================
                # BMI CATEGORY
                # ======================================

                if bmi < 18.5:

                    bmi_category = (
                        "Underweight"
                    )

                elif bmi < 25:

                    bmi_category = (
                        "Normal weight"
                    )

                elif bmi < 30:

                    bmi_category = (
                        "Overweight"
                    )

                else:

                    bmi_category = (
                        "Obesity"
                    )


                # ======================================
                # CREATE RESULT
                # ======================================

                result = {

                    "age": age,

                    "gender": gender,

                    "height": height,

                    "weight": weight,

                    "bmi": round(
                        bmi,
                        2
                    ),

                    "bmi_category":
                        bmi_category,

                    "calories":
                        calories,

                }


                # ======================================
                # GEMINI AI MEAL PLAN
                # ======================================

                try:

                    # Convert values to readable text

                    gender_text = (
                        "Male"
                        if gender == "male"
                        else "Female"
                    )


                    activity_text = {

                        "sedentary":
                            "Sedentary",

                        "light":
                            "Lightly active",

                        "moderate":
                            "Moderately active",

                        "active":
                            "Very active",

                        "very_active":
                            "Extremely active",

                    }[activity]


                    goal_text = {

                        "lose":
                            "Weight loss",

                        "maintain":
                            "Weight maintenance",

                        "gain":
                            "Weight gain",

                    }[goal]


                    # ==================================
                    # AI PROMPT
                    # ==================================

                    prompt = f"""
You are a helpful nutrition planning assistant
inside an AI Healthcare application.

Create a practical one-day meal plan based on
the following user information.

User information:

Age: {age}
Gender: {gender_text}
Height: {height} cm
Weight: {weight} kg
BMI: {round(bmi, 2)}
BMI category: {bmi_category}
Activity level: {activity_text}
Goal: {goal_text}
Estimated daily calorie requirement:
approximately {calories} kcal/day.

Create a simple Indian-friendly meal plan.

Include:

1. Breakfast
2. Mid-morning snack
3. Lunch
4. Evening snack
5. Dinner
6. Hydration suggestion
7. General healthy eating tips

For each main meal, give several food choices
where practical.

Keep the recommendations realistic,
affordable and easy to prepare.

Do not claim that the plan treats or cures
a medical condition.

Do not provide medication advice.

Clearly mention that this is general
health information and that people with
medical conditions, food allergies,
pregnancy, eating disorders, or special
dietary requirements should consult a
qualified healthcare professional.

Format the response clearly using headings
and bullet points.

Do not use markdown tables.
"""


                    # ==================================
                    # CALL GEMINI
                    # ==================================

                    ai_meal_plan, warning = generate_ai_text(
                        prompt,
                        "The AI service is currently unavailable, so meal guidance is temporarily unavailable. Please use the calculated calorie target and speak with a nutritionist or doctor for a personalized plan.",
                        model="gemini-3.1-flash-lite",
                    )

                    if warning:
                        error = warning

                except Exception as ai_error:

                    print(
                        "GEMINI MEAL PLANNER ERROR:",
                        repr(ai_error)
                    )

                    error = (
                        "The meal calculation worked, "
                        "but the AI meal plan could not "
                        "be generated. Please check "
                        "your Gemini API configuration."
                    )


        except (
            ValueError,
            TypeError
        ):

            error = (
                "Please enter valid information "
                "in all fields."
            )


    return render(

        request,

        "mealplanner/meal_planner.html",

        {

            "result":
                result,

            "ai_meal_plan":
                ai_meal_plan,

            "error":
                error,

        }

    )