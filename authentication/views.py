from urllib import request

from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.models import User
import json
from django.http import JsonResponse
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.contrib import auth
# Create your views here.

class EmailValidationView(View):


    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email', '')
        except Exception:
            return JsonResponse({'email_error': 'Invalid request'}, status=400)

        if User.objects.filter(email=email).exists():
            return JsonResponse({'email_error': 'Email already exists'}, status=409)

        # validate email format
        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({'email_error': 'Enter a valid email address'}, status=400)

        return JsonResponse({'email_valid': True})



class UsernameValidationView(View):


    def post(self, request):
        data = json.loads(request.body)
        username = data['username']
        if User.objects.filter(username=username).exists():
            return JsonResponse({'username_error': 'Username already exists'}, status=409)
        if not str(username).isalnum():
            return JsonResponse({'username_error': 'Username should only contain alphanumeric characters'}, status=400)
        return JsonResponse({'username_valid': True})
    
class RegistrationView(View):
    def get(self, request):
        return render(request, 'authentication/register.html')
    
    def post(self, request):
        # messages.success(request, 'Account successfully created')
        # messages.warning(request, 'This is a warning message')
        # messages.info(request, 'This is an informational message')
        # messages.error(request, 'An error occurred during registration')

        # return render(request, 'authentication/register.html')

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        context = {
            'fieldValues': request.POST
        }

        if User.objects.filter(username=username).exists():
          messages.error(request, 'Username already exists')
          return render(request, 'authentication/register.html', context)

        if User.objects.filter(email=email).exists():
          messages.error(request, 'Email already exists')
          return render(request, 'authentication/register.html', context)

        if len(password) < 6:
          messages.error(request, 'Password must be at least 6 characters long')
          return render(request, 'authentication/register.html', context)

        user = User.objects.create_user(
          username=username,
          email=email,
          password=password
        )
        user.save()

        messages.success(request, 'Account successfully created')
        return render(request, 'authentication/register.html')
    

class LoginView(View):
    def get(self, request):
        return render(request, 'authentication/login.html')
    
    def post(self, request):
        username = request.POST['username']
        password = request.POST['password']

        if username and password:
            user = auth.authenticate(request, username=username, password=password)
            if user:
                if user.is_active:
                    auth.login(request, user)
                    messages.success(request, 'Welcome, ' + user.username + '! You are now logged in.')
                    return redirect('expenses')

                messages.error(request, 'Account is not active, please check your email.') 
                return render(request, 'authentication/login.html')       

            messages.error(request, 'Invalid credentials, please try again.')        
            return render(request, 'authentication/login.html')
    
        messages.error(request, 'Please fill all fields.')        
        return render(request, 'authentication/login.html')
    


class LogoutView(View):
    def post(self, request):
        auth.logout(request)
        messages.success(request, 'You have been logged out.')
        return redirect('login')