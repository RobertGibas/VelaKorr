from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages

def logowanie(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Nieprawidłowy login lub hasło.')
    return render(request, 'auth/logowanie.html')

def rejestracja(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        if password1 != password2:
            messages.error(request, 'Hasła nie są identyczne.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Użytkownik o tej nazwie istnieje.')
        else:
            user = User.objects.create_user(username=username, password=password1)
            login(request, user)
            return redirect('home')
    return render(request, 'auth/rejestracja.html')

def wylogowanie(request):
    logout(request)
    response = redirect('logowanie')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response