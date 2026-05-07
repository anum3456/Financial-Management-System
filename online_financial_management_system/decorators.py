from django.http import HttpResponseRedirect
from django.core.handlers.wsgi import WSGIRequest

def custom_login_required(view_func):
    def wrapper(request: WSGIRequest, *args, **kwargs):
        # Collect alerts, initialize as an empty list if not present
        alerts = request.session.get('alerts', [])

        # Require login
        if not request.user.is_authenticated:
            alerts.append(('info', 'Ooops!', 'You have not logged in...'))
            request.session['alerts'] = alerts
            return HttpResponseRedirect('/accounts/login')

        # Proceed to the view function
        response = view_func(request, *args, **kwargs)

        # Add alerts to the response context if needed
        if hasattr(response, 'context_data'):
            # Ensure that 'alerts' key is present in context_data
            if 'alerts' not in response.context_data:
                response.context_data['alerts'] = alerts
        else:
            # If response does not have context_data, manage alerts in the view itself
            request.session['alerts'] = alerts

        return response

    return wrapper
