from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Bill
from .forms import BillForm
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Bill
from datetime import datetime,timedelta
from django.db.models import Q
from django.db import connection

import logging
logger = logging.getLogger(__name__)

@login_required
def admin_summary(request):
    # Only Admin
    if not request.user.groups.filter(name="Admin").exists():
        return render(request, "not_allowed.html")

    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    month = request.GET.get("month")

    # We'll only run a query if the user applied a valid filter
    filtered = False
    sql = "SELECT * FROM bill_bill WHERE 1=1"
    params = []

    # Priority: if both start_date and end_date provided -> use range
    if start_date and end_date:
        sql += " AND DATE(submit_date) BETWEEN %s AND %s"
        params.append(start_date)
        params.append(end_date)
        filtered = True
    # Else if no range but month provided -> apply month filter
    elif month:
        try:
            year, month_num = month.split("-")
            sql += " AND YEAR(submit_date) = %s AND MONTH(submit_date) = %s"
            params.append(year)
            params.append(month_num)
            filtered = True
        except Exception:
            # invalid month input -> don't filter
            filtered = False

    rows = []
    columns = []
    # only query DB if filtered True
    if filtered:
        # debug prints (optional)
        print("SQL:", sql)
        print("PARAMS:", params)
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

        # convert rows to list of dicts
        bills = [dict(zip(columns, row)) for row in rows]
    else:
        bills = []

    # totals only meaningful when filtered
    total_expense = sum(b['amount'] for b in bills) if filtered and bills else 0
    # use your settings.ADMIN_BUDGET if available
    try:
        from django.conf import settings
        budget = settings.ADMIN_BUDGET if filtered else 0
    except Exception:
        budget = 0 if not filtered else 10000

    balance = (budget - total_expense) if filtered else 0

    context = {
        "budget": budget,
        "total_expense": total_expense,
        "balance": balance,
        "bills": bills,
        "start_date": start_date,
        "end_date": end_date,
        "month": month,
        "filtered": filtered,
    }

    return render(request, "bill/admin_summary.html", context)

def logout_view(request):
    logout(request)   # clears session
    return redirect('login')   # redirect to login page


# ------------------------
# LOGIN VIEW
# ------------------------
def custom_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('bill_list')
        else:
            return render(request, 'bill/login.html', {'error': 'Invalid credentials'})

    return render(request, 'bill/login.html')


# ------------------------
# BILL LIST VIEW
# ------------------------
@login_required
def bill_list(request):
    user = request.user

    # Determine if the user is admin
    is_admin = user.groups.filter(name="Admin").exists()
    is_lead = user.groups.filter(name="Lead").exists()

    # Bill filtering logic
    if is_admin:
        bills = Bill.objects.all()
    elif is_lead:
        bills = Bill.objects.filter(generated_by=user)
    else:  # Intern
        bills = Bill.objects.filter(generated_by=user)

    # User can edit if Admin or Lead
    can_edit = is_admin or is_lead

    return render(request, 'bill/bill_list.html', {
        'bills': bills,
        'is_admin': is_admin,
        'can_edit': can_edit
    })




# ------------------------
# CREATE BILL VIEW
# ------------------------
@login_required
def create_bill(request):
    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.generated_by = request.user  # automatically set the user
            bill.save()
            return redirect('bill_list')  # redirect to bill list page
    else:
        form = BillForm()
    return render(request, 'bill/create_bill.html', {'form': form})


# ------------------------
# EDIT BILL VIEW
# ------------------------
@login_required
def edit_bill(request, id):
    bill = Bill.objects.get(id=id)
    user = request.user

    # INTERN → cannot edit any bill
    if user.groups.filter(name="Intern").exists():
        return HttpResponseForbidden("Not allowed")

    # LEAD → can edit only his own bills
    if user.groups.filter(name="Lead").exists():
        if bill.generated_by != user:
            return HttpResponseForbidden("Not allowed")

    # ADMIN → can edit everything

    if request.method == 'POST':
        form = BillForm(request.POST, instance=bill)
        if form.is_valid():
            form.save()
            return redirect('bill_list')

    form = BillForm(instance=bill)
    return render(request, 'bill/edit_bill.html', {'form': form})
