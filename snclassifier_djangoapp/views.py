from django.shortcuts import render

from django.http import JsonResponse

from collections import defaultdict

from .forms import UserRegistrationForm

from .parser.parser_router import get_comments
from snclassifier_djangoapp.predictions.get_youtube_predictions import get_youtube_predictions

from django.views.decorators.csrf import csrf_exempt

import json


def home(request):
    return render(request, "snclassifier_djangoapp/home.html")

def about(request):
    return render(request, "snclassifier_djangoapp/about.html")

def contact(request):
    return render(request, "snclassifier_djangoapp/contact.html")

def index(request):
    return render(request, 'snclassifier_djangoapp/classifier.html')

@csrf_exempt
def process_data(request):
    if request.method == 'GET':
        content_url = request.GET.get('content_url')

        # Process user_input here
        try:
            comments = get_comments(content_url)
            comments = get_youtube_predictions(comments)
        except Exception as e:
            response_data = {"error": str(e), "response_error": True, "response_ok": False}
            return JsonResponse(response_data)

        # Using defaultdict for storaging comments depending on predictions
        comment_dict = defaultdict(list)

        for index, row in comments.iterrows():
            comment = row['Comment']
            prediction = row['Predictions']
            comment_dict[prediction].append(comment)

        common_lists_length = sum(len(comment_list) for comment_list in comment_dict.values())

        # Используем dictionary comprehension для вычисления процентов
        percentages = {key: round(len(comment_list) / common_lists_length * 100, 1) for key, comment_list in comment_dict.items()}
        # Добавим проценты в словарь
        comment_dict['percentages'] = percentages

        return JsonResponse(comment_dict, safe=False)

    else:
        return JsonResponse({'error': 'This request method is not supported'}, status=405)

def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Create a new user object but avoid saving it yet
            new_user = user_form.save(commit=False)
            # Set the chosen password
            new_user.set_password(user_form.cleaned_data['password'])
            # Save the User object
            new_user.save()
            return render(request, 'registration/register_done.html', {'new_user': new_user})
    else:
        user_form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'user_form': user_form})