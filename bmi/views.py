from django.shortcuts import render
from .models import BMIRecord


def bmi_calculator(request):

    result = None
    category = None
    history = BMIRecord.objects.filter(
        user=request.user
    ).order_by('-created_at')

    if request.method == 'POST':

        height = float(request.POST['height'])
        weight = float(request.POST['weight'])

        # Convert height from centimeters to meters
        height_meters = height / 100

        # BMI formula
        bmi = weight / (height_meters ** 2)

        result = round(bmi, 2)

        # Determine BMI category
        if bmi < 18.5:
            category = 'Underweight'
        elif bmi < 25:
            category = 'Normal weight'
        elif bmi < 30:
            category = 'Overweight'
        else:
            category = 'Obese'

        # Save BMI record
        BMIRecord.objects.create(
            user=request.user,
            height=height,
            weight=weight,
            bmi=result,
            category=category
        )

        # Get updated history
        history = BMIRecord.objects.filter(
            user=request.user
        ).order_by('-created_at')

    return render(request, 'bmi/calculator.html', {
        'result': result,
        'category': category,
        'history': history,
    })