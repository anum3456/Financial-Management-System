from django.shortcuts import render
from online_financial_management_system.decorators import custom_login_required
from companies.models import Company
from .models import Receipt, Item
from accounts.models import Staff
from django.core.exceptions import ValidationError, ObjectDoesNotExist
from errors.views import custom_error_404
from online_financial_management_system.utils import redirect_with_data, __ITEMS_NUMBER_IN_A_PAGE, get_slice_and_page_end


@custom_login_required
def receipts(request, data=None, **kwargs):
    if data is None:
        data = {'alerts': []}

    alerts = request.session.get('alerts', [])
    request.session['alerts'] = alerts

    staff = Staff.objects.get(user=request.user)
    joined_workplaces = staff.workplaces.all()

    if 'workplace_uuid' not in kwargs and 'page_num' not in kwargs:
        if not joined_workplaces:
            data['no_workplaces'] = True
            return render(request, 'receipts/index.html', {'alerts': alerts, **data})
        first_workplace_uuid = joined_workplaces[0].unique_id
        return redirect_with_data(request, data, f'/receipts/{first_workplace_uuid}/1/')
    else:
        data['no_workplaces'] = False
        data['joined_workplaces'] = joined_workplaces

        workplace_uuid = kwargs['workplace_uuid']
        page_num = int(kwargs['page_num'])

        if page_num == 0:
            return custom_error_404(request, {'alerts': alerts, **data})

        try:
            workplace = Company.objects.get(unique_id=workplace_uuid)
        except ValidationError:
            return custom_error_404(request, {'alerts': alerts, **data})
        except ObjectDoesNotExist:
            return custom_error_404(request, {'alerts': alerts, **data})

        data['workplace_uuid'] = workplace.unique_id
        receipt_records = Receipt.objects.filter(company=workplace)

        if not receipt_records:
            data['no_receipt'] = True
        else:
            data['no_receipt'] = False
            data['receipt_records'], data['page_end'] = get_slice_and_page_end(receipt_records, page_num)
            data['page_range'] = range(1, data['page_end'] + 1)
            data['page_num'] = page_num

            if not data['receipt_records']:
                return custom_error_404(request, {'alerts': alerts, **data})

        return render(request, 'receipts/index.html', {'alerts': alerts, **data})


@custom_login_required
def details(request, data=None, id=None):
    if data is None:
        data = {'alerts': []}

    alerts = request.session.get('alerts', [])
    request.session['alerts'] = alerts

    try:
        receipt = Receipt.objects.get(id=id)
    except ValidationError:
        return custom_error_404(request, {'alerts': alerts, **data})
    except ObjectDoesNotExist:
        return custom_error_404(request, {'alerts': alerts, **data})

    data['receipt'] = receipt
    data['items'] = receipt.items.all()

    return render(request, 'receipts/details.html', {'alerts': alerts, **data})


@custom_login_required
def create(request, data=None, **kwargs):
    if data is None:
        data = {'alerts': []}

    alerts = request.session.get('alerts', [])
    request.session['alerts'] = alerts

    if request.method == 'POST':
        creator = Staff.objects.get(user=request.user)
        payer = request.POST['payer']
        payee = request.POST['payee']
        date = request.POST['date']
        address = request.POST['address']
        notes = request.POST['notes']
        workplace = Company.objects.get(unique_id=request.POST['workplace_uuid'])

        new_receipt = Receipt(creator=creator, payer=payer, payee=payee, total_amount=0, date=date,
                              address=address, notes=notes, company=workplace)
        new_receipt.save()

        for i in range(7):
            if f'name_{i}' not in request.POST:
                break
            name = request.POST[f'name_{i}']
            spec = request.POST[f'spec_{i}']
            number = request.POST[f'number_{i}']
            unit = request.POST[f'unit_{i}']
            price = request.POST[f'price_{i}']
            total_cost = request.POST[f'total_cost_{i}']

            new_item = Item(name=name, spec=spec, number=number, unit=unit, price=price, total_cost=total_cost)
            new_item.save()

            new_receipt.items.add(new_item)
            new_receipt.total_amount += int(total_cost)
            new_receipt.save()

        alerts.append(('success', 'Create successfully!', 'You have successfully created a new receipt.'))
        request.session['alerts'] = alerts
        return redirect_with_data(request, data, f'/receipts/{request.POST["workplace_uuid"]}/1/')
    else:
        if 'workplace_uuid' not in kwargs:
            return custom_error_404(request, data)

        workplace_uuid = kwargs['workplace_uuid']

        try:
            workplace = Company.objects.get(unique_id=workplace_uuid)
        except ValidationError:
            return custom_error_404(request, data)
        except ObjectDoesNotExist:
            return custom_error_404(request, data)

        data['workplace_uuid'] = workplace.unique_id

        return render(request, 'receipts/create.html', {'alerts': alerts, **data})


@custom_login_required
def delete(request, data=None):
    if data is None:
        data = {'alerts': []}

    alerts = request.session.get('alerts', [])
    request.session['alerts'] = alerts

    if request.method == 'POST':
        id = request.POST['id']
        receipt = Receipt.objects.get(id=id)
        receipt.delete()

        alerts.append(('success', 'Delete successfully!', 'You have successfully deleted a receipt.'))
        request.session['alerts'] = alerts
        return redirect_with_data(request, data, f'/receipts/{request.POST["workplace_uuid"]}/1/')
    else:
        return custom_error_404(request, {'alerts': alerts, **data})



@custom_login_required
def update(request, data=None, id=None):
    if data is None:
        data = {}

    alerts = request.session.get('alerts', [])
    request.session['alerts'] = alerts

    try:
        receipt = Receipt.objects.get(id=id)
    except ValidationError:
        return custom_error_404(request, {'alerts': alerts, **data})
    except ObjectDoesNotExist:
        return custom_error_404(request, {'alerts': alerts, **data})

    items = receipt.items.all()

    if request.method == 'POST':
        creator = Staff.objects.get(user=request.user)
        payer = request.POST['payer']
        payee = request.POST['payee']
        date = request.POST['date']
        address = request.POST['address']
        notes = request.POST['notes']

        receipt.creator = creator
        receipt.payee = payee
        receipt.payer = payer
        receipt.date = date
        receipt.address = address
        receipt.notes = notes
        receipt.save()

        for i, item in enumerate(items):
            if f'name_{i}' not in request.POST:
                break
            name = request.POST[f'name_{i}']
            spec = request.POST[f'spec_{i}']
            number = request.POST[f'number_{i}']
            unit = request.POST[f'unit_{i}']
            price = request.POST[f'price_{i}']
            total_cost = request.POST[f'total_cost_{i}']

            item.name = name
            item.spec = spec
            item.number = number
            item.unit = unit
            item.price = price
            item.total_cost = total_cost
            item.save()

        total_amount = sum(item.total_cost for item in receipt.items.all())
        receipt.total_amount = total_amount
        receipt.save()

        alerts.append(('success', 'Update successfully!', 'You have successfully updated a receipt.'))
        request.session['alerts'] = alerts
        return redirect_with_data(request, data, f'/receipts/details/{id}/')
    else:
        data['receipt'] = receipt

        frontend_fields = {
            'name': 'update-receipt-item-name-',
            'spec': 'update-receipt-item-spec-',
            'number': 'update-receipt-item-number-',
            'unit': 'update-receipt-item-unit-',
            'price': 'update-receipt-item-price-',
            'total_cost': 'update-receipt-item-total-cost-',
        }

        backend_fields = {
            'name': 'name_',
            'spec': 'spec_',
            'number': 'number_',
            'unit': 'unit_',
            'price': 'price_',
            'total_cost': 'total_cost_',
        }

        item_containers = []
        for i, item in enumerate(items):
            container = {'item': item}
            front_temp = {key: f'{value}{i}' for key, value in frontend_fields.items()}
            container['frontend_fields'] = front_temp

            back_temp = {key: f'{value}{i}' for key, value in backend_fields.items()}
            container['backend_fields'] = back_temp

            item_values = {key: getattr(item, key) for key in backend_fields.keys()}
            container['item_values'] = item_values

            item_containers.append(container)

        data['item_containers'] = item_containers

        return render(request, 'receipts/update.html', {'alerts': alerts, **data})
