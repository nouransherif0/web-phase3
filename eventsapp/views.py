#views for eventsapp

from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .decorators import adminrequired, guestonly, homepagefor, userrequired
from .forms import EventForm, LoginForm, SignUpForm, username_error, username_taken
from .models import event, registration


from django.db import IntegrityError, transaction
from django.db.models import Case, IntegerField, Value, When
from django.shortcuts import get_object_or_404
from .forms import DecisionForm, RegisterForm



# member 5: event details

@userrequired
def event_details_view(request, event_id):
    ev = get_object_or_404(event, pk=event_id)

    today = timezone.localdate()
    ev.left = ev.remainingseats()

    already_registered = registration.objects.filter(
        user=request.user,
        event=ev
    ).exists()

    reason = ''

    if ev.date < today:
        reason = 'This event has already passed.'
    elif ev.left <= 0:
        reason = 'This event is full.'
    elif already_registered:
        reason = 'You have already registered for this event.'

    can_register = not reason

    return render(request, 'eventdetails.html', {
        'event': ev,
        'already_registered': already_registered,
        'can_register': can_register,
        'register_reason': reason,
    })


# member 5: registration form page

@userrequired
def register_event_view(request, event_id):
    ev = get_object_or_404(event, pk=event_id)

    today = timezone.localdate()
    already_registered = registration.objects.filter(
        user=request.user,
        event=ev
    ).exists()

    if ev.date < today:
        messages.error(request, 'This event has already passed.')
        return redirect('eventdetails', event_id=ev.pk)

    if ev.remainingseats() <= 0:
        messages.error(request, 'This event is full.')
        return redirect('eventdetails', event_id=ev.pk)

    if already_registered:
        messages.error(request, 'You have already registered for this event.')
        return redirect('eventdetails', event_id=ev.pk)

    form = RegisterForm()
    ev.left = ev.remainingseats()

    return render(request, 'register.html', {
        'event': ev,
        'form': form,
    })


# member 5: AJAX #3 - submit event registration

@require_POST
def register_event_api(request, event_id):

    if not request.user.is_authenticated:
        return JsonResponse({
            'success': False,
            'message': 'Please log in first.'
        }, status=401)

    if request.user.role != 'user':
        return JsonResponse({
            'success': False,
            'message': 'Only normal users can register for events.'
        }, status=403)

    ev = event.objects.filter(pk=event_id).first()

    if ev is None:
        return JsonResponse({
            'success': False,
            'message': 'Event not found.'
        }, status=404)

    form = RegisterForm(request.POST)

    if not form.is_valid():
        return JsonResponse({
            'success': False,
            'message': 'Please correct the form errors.',
            'errors': form.errors.get_json_data(),
        }, status=400)

    if ev.date < timezone.localdate():
        return JsonResponse({
            'success': False,
            'message': 'This event has already passed.'
        }, status=400)

    if ev.remainingseats() <= 0:
        return JsonResponse({
            'success': False,
            'message': 'This event is full.'
        }, status=400)

    already_registered = registration.objects.filter(
        user=request.user,
        event=ev
    ).exists()

    if already_registered:
        return JsonResponse({
            'success': False,
            'message': 'You have already registered for this event.'
        }, status=400)

    try:
        registration.objects.create(
            user=request.user,
            event=ev,
            fullname=form.cleaned_data['fullname'],
            phone=form.cleaned_data['phone'],
            reason=form.cleaned_data['reason'],
            status='Pending'
        )
    except IntegrityError:
        return JsonResponse({
            'success': False,
            'message': 'You have already registered for this event.'
        }, status=400)

    return JsonResponse({
        'success': True,
        'message': 'Your registration was submitted successfully. Status: Pending.'
    })


# member 5: my registrations : hanin

@userrequired
def my_registrations_view(request):
    registrations = registration.objects.filter(
        user=request.user
    ).select_related('event').order_by('-registerdate')

    for item in registrations:
        item.display_message = item.message

        if item.status == 'Accepted' and not item.display_message:
            item.display_message = 'Your registration has been accepted.'

        elif item.status == 'Pending' and not item.display_message:
            item.display_message = 'Waiting for the organizer to decide.'

    return render(request, 'myevents.html', {
        'registrations': registrations,
    })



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


# member 4: user browsing and search
def event_search_queryset(params):
    events = event.objects.all()

    event_id = params.get('id', '').strip()
    title = params.get('title', '').strip()
    date_value = params.get('date', '').strip()
    location = params.get('location', '').strip()
    category = params.get('category', '').strip()
    seats = params.get('seats', '').strip()

    if event_id:
        try:
            event_id = int(event_id)
            if event_id < 1:
                raise ValueError
            events = events.filter(pk=event_id)
        except (TypeError, ValueError):
            raise ValueError('Event ID must be a positive whole number.')

    if title:
        events = events.filter(title__icontains=title)

    if date_value:
        try:
            parsed_date = timezone.datetime.strptime(date_value, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError('Date must use a valid YYYY-MM-DD value.')
        events = events.filter(date=parsed_date)

    if location:
        events = events.filter(location__icontains=location)

    if category:
        valid_categories = [choice[0] for choice in event.categorychoices]
        if category not in valid_categories:
            raise ValueError('Choose a valid event category.')
        events = events.filter(category=category)

    if seats:
        try:
            seats = int(seats)
            if seats < 1 or seats > 10000:
                raise ValueError
            events = events.filter(numberofseats__gte=seats)
        except (TypeError, ValueError):
            raise ValueError('Minimum seats must be a whole number from 1 to 10000.')

    return events


def serialize_event(ev):
    ev.left = ev.remainingseats()
    return {
        'id': ev.pk,
        'title': ev.title,
        'date': ev.date.isoformat(),
        'location': ev.location,
        'category': ev.category,
        'numberOfSeats': ev.numberofseats,
        'remainingSeats': ev.left,
    }


@userrequired
def user_home(request):
    today = timezone.localdate()
    upcoming = list(event.objects.filter(date__gte=today).order_by('date', 'id')[:3])
    for ev in upcoming:
        ev.left = ev.remainingseats()
    context = {
        'next_event': upcoming[0] if upcoming else None,
        'featured': upcoming,
    }
    return render(request, 'userhome.html', context)


@userrequired
def events_list(request):
    events = list(event.objects.select_related('createdby').order_by('date', 'id'))
    today = timezone.localdate()
    for ev in events:
        ev.left = ev.remainingseats()
        ev.is_past = ev.date < today
    return render(request, 'events.html', {'events': events})


@userrequired
def search_events(request):
    try:
        events = event_search_queryset(request.GET)
        events = list(events.order_by('date', 'id'))
        error = None
    except ValueError as exc:
        events = []
        error = str(exc)

    today = timezone.localdate()
    for ev in events:
        ev.left = ev.remainingseats()
        ev.is_past = ev.date < today
    return render(request, 'search.html', {
        'events': events,
        'search_error': error,
        'filters': request.GET,
    })


@require_GET
def search_events_api(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Please log in to search events.'}, status=401)
    if request.user.role != 'user':
        return JsonResponse({'error': 'Only normal users can search events.'}, status=403)

    try:
        events = event_search_queryset(request.GET)
        events = list(events.order_by('date', 'id'))
    except ValueError as exc:
        return JsonResponse({'error': str(exc), 'count': 0, 'events': []}, status=400)

    serialized = [serialize_event(ev) for ev in events]
    return JsonResponse({
        'count': len(serialized),
        'events': serialized,
    })


# member 6: manage registrations
@adminrequired
def manage_registrations_view(request):
    #pending requests first, then newest first
    items = list(registration.objects.select_related('user', 'event').order_by(
        Case(When(status='Pending', then=Value(0)), default=Value(1),
             output_field=IntegerField()), '-id'))
    for item in items:
        item.seats_left = item.event.remainingseats()
    return render(request, 'registrations.html', {
        'registrations': items,
        'pending_count': sum(1 for i in items if i.status == 'Pending'),
    })


def decision_error(text, status):
    return JsonResponse({'success': False, 'message': text}, status=status)


# member 6: AJAX #4 - accept or reject without reloading
@require_POST
def registration_decision_api(request, registration_id):
    if not request.user.is_authenticated:
        return decision_error('Please log in first.', 401)
    if request.user.role != 'admin':
        return decision_error('Only an administrator can decide on registrations.', 403)

    form = DecisionForm(request.POST)
    if not form.is_valid():
        return decision_error(next(iter(form.errors.values()))[0], 400)
    decision = form.cleaned_data['decision']

    with transaction.atomic():
        item = registration.objects.select_for_update().filter(pk=registration_id).first()
        if item is None:
            return decision_error('This registration no longer exists.', 404)
        if item.status != 'Pending':
            return decision_error('This registration was already %s.' % item.status.lower(), 409)
        ev = event.objects.select_for_update().get(pk=item.event_id)
        #seats are checked again at click time
        if decision == 'Accepted' and ev.remainingseats() <= 0:
            return decision_error('Cannot accept: this event is full. You can reject the request instead.', 409)
        item.status = decision
        item.message = form.cleaned_data['message']
        item.save(update_fields=['status', 'message'])

    return JsonResponse({
        'success': True,
        'message': 'Registration %s.' % decision.lower(),
        'status': item.status,
        'adminMessage': item.message,
        'eventId': ev.pk,
        'seatsLeft': ev.remainingseats(),
        'pendingCount': registration.objects.filter(status='Pending').count(),
    })
