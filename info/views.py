from django.shortcuts import render
from accounts.models import Staff
from companies.models import Company
from salary.models import Salary
from django.core.exceptions import ObjectDoesNotExist
from online_financial_management_system.decorators import custom_login_required

@custom_login_required
def get_page(request):
    # Initialize the context dictionary
    context = {}

    try:
        # Collect basic information of staff.
        staff = Staff.objects.get(user=request.user)
        context['full_name'] = staff.full_name
        context['age'] = staff.age

        # Collect companies information.
        context['workplaces'] = staff.workplaces.all()
        context['owned_companies'] = Company.objects.filter(owner=staff)

        # Collect salary information.
        context['salary_records'] = Salary.objects.filter(payee=staff)

    except ObjectDoesNotExist:
        # Handle the case where the staff member does not exist
        context['error'] = 'Staff member not found'

    return render(request, 'info/index.html', context)
