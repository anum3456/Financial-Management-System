from django.http import HttpResponseRedirect
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from django.contrib.auth.forms import PasswordChangeForm, AuthenticationForm
from django.shortcuts import render, redirect
from django.contrib.auth import update_session_auth_hash

from online_financial_management_system.utils import get_alerts, render_alert_page_with_data, redirect_with_data
from accounts.forms import SignUpForm
from online_financial_management_system.decorators import custom_login_required

def custom_login(request):
    data = {}
    
    # Collect alerts (you need to define get_alerts function if needed)
    alerts = get_alerts(request)
    data['alerts'] = alerts

    # Check if the user is already logged in
    if request.user.is_authenticated:
        return redirect('/info/')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)  # Log in the user
            next_url = request.POST.get('next', '/')
            return redirect('index')
    else:
        form = AuthenticationForm()
    
    data['form'] = form
    return render(request, 'accounts/login.html', data)

def custom_logout(request):
    auth_logout(request)
    data = {
        'alert': ('success', 'Logout successfully!', 'You have successfully logged out!'),
        'redirect_link': '/index/'
    }
    return render(request, 'alert_and_redirect.html', data)

@custom_login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in after password change
            data = {
                'alerts': [('success', 'Password changed!', 'Your password was successfully updated.')]
            }
            return render(request, 'info/index.html', data)
    else:
        form = PasswordChangeForm(user=request.user)
    
    data = {'form': form}
    return render(request, 'accounts/change_password.html', data)

def signup(request):
    # Collect alerts
    alerts = get_alerts(request)
    data = {'alerts': alerts}

    # Check if the user is already logged in
    if request.user.is_authenticated:
        alerts.append(('info', 'You have logged in!', 'If you want to sign up a new account, please log out first.'))
        request.session['alerts'] = alerts
        return HttpResponseRedirect('/info/')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.refresh_from_db()  # Load the user instance created by the signal
            user.staff.full_name = form.cleaned_data.get('full_name')
            user.staff.age = form.cleaned_data.get('age')
            user.save()
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=user.username, password=raw_password)
            if user is not None:
                auth_login(request, user)
                return redirect_with_data(request, data, '/info/')
    else:
        form = SignUpForm()
    
    data['form'] = form
    return render(request, 'accounts/signup.html', data)
