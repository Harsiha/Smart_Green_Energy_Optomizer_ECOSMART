from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Appliance, UsageLog, UserProfile
from datetime import date
from django.contrib import messages

def index(request):
    return render(request, "index.html")

def signin(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')


        print("USERNAME:", username)
        print("PASSWORD:", password)

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            print("LOGIN SUCCESS")
            return redirect('dashboard')
        else:
            print("LOGIN FAILED")
            return render(request, "signin.html", {
                "error": "Invalid username or password"
            })

    return render(request, "signin.html")


def signup(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')

        print(username, email, password, full_name)  # debug

        if username and email and password:
            user = User.objects.create_user(
                username=email,  # store email as username
                email=email,
                password=password
            )

            UserProfile.objects.create(
                user=user,
                full_name=full_name,
                last_reset=date.today()
            )

            print("USER CREATED")  # debug
            return redirect('signin')

        else:
            print("FORM DATA MISSING")
        print ("SIGNUP VIEW HIT")

    return render(request, "signup.html")

@login_required
def dashboard(request):
    user = request.user
    
    appliances = Appliance.objects.filter(user=request.user)
    
    return render(request, 'dashboard.html', {'appliances': appliances})

@login_required
def input_data(request):
    if request.method == "POST":
        appliance_id = request.POST['appliance']
        kwh = request.POST['kwh']
        hours = request.POST['hours']
        grid_percentage = request.POST['grid_percentage']
        entry_date = request.POST['entry_date']

        UsageLog.objects.create(
            appliance_id=appliance_id,
            kwh=kwh,
            hours=hours,
            grid_percentage=grid_percentage,
            entry_date=entry_date
        )
        return redirect('dashboard')

    appliances = Appliance.objects.filter(user=request.user)
    return render(request, "input.html", {"appliances": appliances})

def services(request):
    return render(request, "services.html")

def policies(request):
    return render(request, "policies.html")

def recommendations(request):
    return render(request, "recommendations.html")

@login_required
def save_usage(request):
    if request.method == "POST":
        name = request.POST.get('appliance_name')
        kwh = request.POST.get('kwh') or 0
        hours = request.POST.get('hours') or 0
        grid = request.POST.get('grid_percentage') or 0
    

        appliance, created = Appliance.objects.get_or_create(
            name=name,
            user=request.user,
        )

        UsageLog.objects.create(
            appliance=appliance,
            kwh=kwh,
            hours=hours,
            grid_percentage=grid,
            entry_date=date.today()
        )
        if not created:
            appliance.category = category
            appliance.save()
        messages.success(request,"Entry saved successfully")
        return redirect('/input/')

@login_required
@require_POST
def delete_usage(request):
    log_id = request.POST.get("id")

    try:
        log = UsageLog.objects.get(id=log_id, appliance__user=request.user)
        log.delete()
        return JsonResponse({"status": "success"})
    except UsageLog.DoesNotExist:
        return JsonResponse({"status": "error"})

#def input_page(request):
#    return render(request, "input.html", {
#       "today": date.today()
#    })

@login_required
def get_logs(request):
    logs = UsageLog.objects.filter(appliance__user=request.user)

    data = []
    for log in logs:
        data.append({
            "id": log.id,
            "name": log.appliance.name,
            "kwh": log.kwh,
            "hours": log.hours,
            "grid": log.grid_percentage
        })

    return JsonResponse(data, safe=False)