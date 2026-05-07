# In errors/views.py

from django.shortcuts import render

def custom_error_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def custom_error_403(request, exception):
    return render(request, 'errors/csrf.html', status=403)


