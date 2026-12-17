#views for eventsapp

from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .decorators import adminrequired, guestonly, homepagefor
from .forms import EventForm, LoginForm, SignUpForm, username_error, username_taken
from .models import event, registration


def redirect_to_home_of(u):
    
    try:
        return redirect(reverse(homepagefor(u)))
    except NoReverseMatch:
        return redirect('home')


#home page (index)
def home(request):
    today = timezone.localdate()
    upcoming = list(event.objects.filter(date__gte=today).order_by('date', 'id'))
    role = request.user.role if request.user.is_authenticated else 'guest'

    for ev in upcoming:
        ev.left = ev.remainingseats()

    context = {
        'role': role,
        'next_event': upcoming[0] if upcoming else None,
        'arch_events': upcoming[:2],
        'featured': upcoming[:3],
    }
    if role == 'admin':
        context['my_event_count'] = event.objects.filter(createdby=request.user).count()
        context['pending_count'] = registration.objects.filter(status='Pending').count()
    return render(request, 'index.html', context)


#sign up 
@guestonly
def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created. Log in to continue.')
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


#login 
@guestonly
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            account = form.get_user()
            login(request, account)  #creates the django session
            return redirect_to_home_of(account)
    else:
        form = LoginForm(request=request)
    return render(request, 'login.html', {'form': form})


#logout (post only)
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


# AJAX #1: live username check
@require_GET
def check_username(request):
    name = request.GET.get('username', '').strip()
    if not name:
        return JsonResponse({'available': False, 'valid': False,
                             'message': 'Enter a username.'}, status=400)
    problem = username_error(name)
    if problem:
        return JsonResponse({'available': False, 'valid': False,
                             'message': problem}, status=400)
    if username_taken(name):
        return JsonResponse({'available': False, 'valid': True,
                             'message': 'This username is already taken.'})
    return JsonResponse({'available': True, 'valid': True,
                         'message': 'Username is available.'})


# guest pages 
def guest_events(request):
    today = timezone.localdate()
    events = list(event.objects.order_by('date', 'id'))
    for ev in events:
        ev.left = ev.remainingseats()
        ev.is_past = ev.date < today
    return render(request, 'guestevents.html', {'events': events})


def guest_details(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return render(request, 'guestdetails.html', {'event': None}, status=404)
    ev.left = ev.remainingseats()
    return render(request, 'guestdetails.html', {'event': ev})


# admin event management (member 3)

def add_counts(ev):
    #extra numbers shown on the admin pages
    ev.accepted = ev.registrations.filter(status='Accepted').count()
    ev.pending = ev.registrations.filter(status='Pending').count()
    ev.total_regs = ev.registrations.count()
    ev.left = ev.numberofseats - ev.accepted if ev.numberofseats > ev.accepted else 0
    ev.is_past = ev.date < timezone.localdate()
    return ev


@adminrequired
def admin_home(request):
    today = timezone.localdate()
    context = {
        'next_event': event.objects.filter(date__gte=today).order_by('date', 'id').first(),
        'my_event_count': event.objects.filter(createdby=request.user).count(),
        'pending_count': registration.objects.filter(status='Pending').count(),
    }
    return render(request, 'adminhome.html', context)


@adminrequired
def admin_events(request):
    events = [add_counts(ev) for ev in
              event.objects.select_related('createdby').order_by('date', 'id')]
    return render(request, 'adminevents.html', {'events': events})


def event_not_found(request):
    return render(request, 'admindetails.html', {'event': None}, status=404)


@adminrequired
def admin_details(request, event_id):
    ev = event.objects.select_related('createdby').filter(pk=event_id).first()
    if ev is None:
        return event_not_found(request)
    return render(request, 'admindetails.html', {'event': add_counts(ev)})


@adminrequired
def add_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            ev = form.save(commit=False)
            ev.createdby = request.user  #creator comes from the session, not the form
            ev.save()
            messages.success(request, 'Event "%s" was added.' % ev.title)
            return redirect('adminevents')
    else:
        form = EventForm()
    return render(request, 'addevent.html', {'form': form})


@adminrequired
def edit_event(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return event_not_found(request)
    #separate copy for the page header, the form changes ev while validating
    shown = add_counts(event.objects.get(pk=ev.pk))
    if request.method == 'POST':
        form = EventForm(request.POST, instance=ev)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event "%s" was updated.' % ev.title)
            return redirect('adminevents')
    else:
        form = EventForm(instance=ev)
    return render(request, 'editevent.html', {'form': form, 'event': shown})


@adminrequired
def delete_event(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return event_not_found(request)
    if request.method == 'POST':
        title = ev.title
        count = ev.registrations.count()
        ev.delete()  #registrations are deleted too (on_delete=CASCADE)
        if count:
            messages.success(request, 'Event "%s" and its %d registration%s were deleted.'
                             % (title, count, '' if count == 1 else 's'))
        else:
            messages.success(request, 'Event "%s" was deleted.' % title)
        return redirect('adminevents')
    return render(request, 'deleteevent.html', {'event': add_counts(ev)})
