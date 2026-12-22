#views for guest, user, admin pages and json ajax endpoints
from django.contrib import messages
from django.contrib.auth import login, logout
from django.db import IntegrityError, transaction
from django.db.models import Case, IntegerField, Q, Value, When
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .decorators import adminrequired, guestonly, homepagefor, userrequired
from .forms import DecisionForm, EventForm, LoginForm, RegisterForm, SignUpForm, usernameerror, usernametaken
from .models import event, registration


#event details page for logged in users
@userrequired
def eventdetailsview(request, event_id):
    ev = get_object_or_404(event, pk=event_id)
    today = timezone.localdate()
    ev.left = ev.remainingseats()

    already = registration.objects.filter(user=request.user, event=ev).exists()
    reason = ''
    if ev.date < today:
        reason = 'This event has already passed.'
    elif ev.left <= 0:
        reason = 'This event is full.'
    elif already:
        reason = 'You have already registered for this event.'

    return render(request, 'eventdetails.html', {
        'event': ev,
        'already_registered': already,
        'can_register': not reason,
        'register_reason': reason,
    })


#registration form page (supports get and normal post)
@userrequired
def registereventview(request, event_id):
    ev = get_object_or_404(event, pk=event_id)
    today = timezone.localdate()
    already = registration.objects.filter(user=request.user, event=ev).exists()

    if ev.date < today:
        messages.error(request, 'This event has already passed.')
        return redirect('eventdetails', event_id=ev.pk)
    if ev.remainingseats() <= 0:
        messages.error(request, 'This event is full.')
        return redirect('eventdetails', event_id=ev.pk)
    if already:
        messages.error(request, 'You have already registered for this event.')
        return redirect('eventdetails', event_id=ev.pk)

    if request.method=='POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                registration.objects.create(
                    user=request.user,
                    event=ev,
                    fullname=form.cleaned_data['fullname'],
                    phone=form.cleaned_data['phone'],
                    reason=form.cleaned_data['reason'],
                    status='Pending'
                )
                messages.success(request, 'Your registration was submitted successfully. Status: Pending.')
                return redirect('myevents')
            except IntegrityError:
                messages.error(request, 'You have already registered for this event.')
                return redirect('eventdetails', event_id=ev.pk)
    else:
        form = RegisterForm()

    ev.left = ev.remainingseats()
    return render(request, 'register.html', {'event': ev, 'form': form})


#ajax endpoint to submit registration
@require_POST
def registereventapi(request, event_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Please log in first.'}, status=401)
    if request.user.role != 'user':
        return JsonResponse({'success': False, 'message': 'Only normal users can register for events.'}, status=403)

    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return JsonResponse({'success': False, 'message': 'Event not found.'}, status=404)

    form = RegisterForm(request.POST)
    if not form.is_valid():
        return JsonResponse({
            'success': False,
            'message': 'Please correct the form errors.',
            'errors': form.errors.get_json_data(),
        }, status=400)

    if ev.date < timezone.localdate():
        return JsonResponse({'success': False, 'message': 'This event has already passed.'}, status=400)
    if ev.remainingseats() <= 0:
        return JsonResponse({'success': False, 'message': 'This event is full.'}, status=400)
    if registration.objects.filter(user=request.user, event=ev).exists():
        return JsonResponse({'success': False, 'message': 'You have already registered for this event.'}, status=400)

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
        return JsonResponse({'success': False, 'message': 'You have already registered for this event.'}, status=400)

    return JsonResponse({
        'success': True,
        'message': 'Your registration was submitted successfully. Status: Pending.'
    })


#user registered events list
@userrequired
def myregistrationsview(request):
    regs = registration.objects.filter(
        user=request.user
    ).select_related('event').order_by('-registerdate')

    for item in regs:
        item.display_message = item.message
        if item.status == 'Accepted' and not item.display_message:
            item.display_message = 'Your registration has been accepted.'
        elif item.status == 'Pending' and not item.display_message:
            item.display_message = 'Waiting for the organizer to decide.'

    return render(request, 'myevents.html', {'registrations': regs})


def redirecttohomeof(u):
    try:
        return redirect(reverse(homepagefor(u)))
    except NoReverseMatch:
        return redirect('home')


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


@guestonly
def signupview(request):
    if request.method=='POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created. Log in to continue.')
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


@guestonly
def loginview(request):
    if request.method=='POST':
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            account = form.getuser()
            login(request, account)
            return redirecttohomeof(account)
    else:
        form = LoginForm(request=request)
    return render(request, 'login.html', {'form': form})


@require_POST
def logoutview(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


#ajax check for username availability
@require_GET
def checkusername(request):
    name = request.GET.get('username', '').strip()
    if not name:
        return JsonResponse({'available': False, 'valid': False,
                             'message': 'Enter a username.'}, status=400)
    problem = usernameerror(name)
    if problem:
        return JsonResponse({'available': False, 'valid': False,
                             'message': problem}, status=400)
    if usernametaken(name):
        return JsonResponse({'available': False, 'valid': True,
                             'message': 'This username is already taken.'})
    return JsonResponse({'available': True, 'valid': True,
                         'message': 'Username is available.'})


def guestevents(request):
    today = timezone.localdate()
    events = list(event.objects.order_by('date', 'id'))
    for ev in events:
        ev.left = ev.remainingseats()
        ev.is_past = ev.date < today
    return render(request, 'guestevents.html', {'events': events})


def guestdetails(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return render(request, 'guestdetails.html', {'event': None}, status=404)
    ev.left = ev.remainingseats()
    return render(request, 'guestdetails.html', {'event': ev})


def addcounts(ev):
    ev.accepted = ev.registrations.filter(status='Accepted').count()
    ev.pending = ev.registrations.filter(status='Pending').count()
    ev.total_regs = ev.registrations.count()
    ev.left = ev.numberofseats - ev.accepted if ev.numberofseats > ev.accepted else 0
    ev.is_past = ev.date < timezone.localdate()
    return ev


@adminrequired
def adminhome(request):
    today = timezone.localdate()
    context = {
        'next_event': event.objects.filter(date__gte=today).order_by('date', 'id').first(),
        'my_event_count': event.objects.filter(createdby=request.user).count(),
        'pending_count': registration.objects.filter(status='Pending').count(),
    }
    return render(request, 'adminhome.html', context)


@adminrequired
def adminevents(request):
    events = [addcounts(ev) for ev in
              event.objects.select_related('createdby').order_by('date', 'id')]
    return render(request, 'adminevents.html', {'events': events})


def eventnotfound(request):
    return render(request, 'admindetails.html', {'event': None}, status=404)


@adminrequired
def admindetails(request, event_id):
    ev = event.objects.select_related('createdby').filter(pk=event_id).first()
    if ev is None:
        return eventnotfound(request)
    return render(request, 'admindetails.html', {'event': addcounts(ev)})


@adminrequired
def addevent(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            ev = form.save(commit=False)
            ev.createdby = request.user
            ev.save()
            messages.success(request, 'Event "%s" was added.' % ev.title)
            return redirect('adminevents')
    else:
        form = EventForm()
    return render(request, 'addevent.html', {'form': form})


@adminrequired
def editevent(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return eventnotfound(request)
    shown = addcounts(event.objects.get(pk=ev.pk))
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
def deleteevent(request, event_id):
    ev = event.objects.filter(pk=event_id).first()
    if ev is None:
        return eventnotfound(request)
    if request.method == 'POST':
        title = ev.title
        count = ev.registrations.count()
        ev.delete()
        if count:
            messages.success(request, 'Event "%s" and its %d registration%s were deleted.'
                             % (title, count, '' if count == 1 else 's'))
        else:
            messages.success(request, 'Event "%s" was deleted.' % title)
        return redirect('adminevents')
    return render(request, 'deleteevent.html', {'event': addcounts(ev)})


#filter events using q objects
def eventsearchqueryset(params):
    query = Q()

    eventid = params.get('id', '').strip()
    title = params.get('title', '').strip()
    dateval = params.get('date', '').strip()
    location = params.get('location', '').strip()
    category = params.get('category', '').strip()
    seats = params.get('seats', '').strip()

    if eventid:
        try:
            eventid = int(eventid)
            if eventid < 1:
                raise ValueError
            query &= Q(pk=eventid)
        except (TypeError, ValueError):
            raise ValueError('Event ID must be a positive whole number.')

    if title:
        query &= Q(title__icontains=title)

    if dateval:
        try:
            parsed = timezone.datetime.strptime(dateval, '%Y-%m-%d').date()
        except ValueError:
            raise ValueError('Date must use a valid YYYY-MM-DD value.')
        query &= Q(date=parsed)

    if location:
        query &= Q(location__icontains=location)

    if category:
        validcats = [c[0] for c in event.categorychoices]
        if category not in validcats:
            raise ValueError('Choose a valid event category.')
        query &= Q(category=category)

    if seats:
        try:
            seats = int(seats)
            if seats < 1 or seats > 10000:
                raise ValueError
            query &= Q(numberofseats__gte=seats)
        except (TypeError, ValueError):
            raise ValueError('Minimum seats must be a whole number from 1 to 10000.')

    return event.objects.filter(query)


def serializeevent(ev):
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
def userhome(request):
    today = timezone.localdate()
    upcoming = list(event.objects.filter(date__gte=today).order_by('date', 'id')[:3])
    for ev in upcoming:
        ev.left = ev.remainingseats()
    return render(request, 'userhome.html', {
        'next_event': upcoming[0] if upcoming else None,
        'featured': upcoming,
    })


@userrequired
def eventslist(request):
    events = list(event.objects.select_related('createdby').order_by('date', 'id'))
    today = timezone.localdate()
    for ev in events:
        ev.left = ev.remainingseats()
        ev.is_past = ev.date < today
    return render(request, 'events.html', {'events': events})


@userrequired
def searchevents(request):
    try:
        events = list(eventsearchqueryset(request.GET).order_by('date', 'id'))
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
def searcheventsapi(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Please log in to search events.'}, status=401)
    if request.user.role != 'user':
        return JsonResponse({'error': 'Only normal users can search events.'}, status=403)

    try:
        events = list(eventsearchqueryset(request.GET).order_by('date', 'id'))
    except ValueError as exc:
        return JsonResponse({'error': str(exc), 'count': 0, 'events': []}, status=400)

    serialized = [serializeevent(ev) for ev in events]
    return JsonResponse({'count': len(serialized), 'events': serialized})


#admin registration requests page
@adminrequired
def manageregistrationsview(request):
    items = list(registration.objects.select_related('user', 'event').order_by(
        Case(When(status='Pending', then=Value(0)), default=Value(1),
             output_field=IntegerField()), '-id'))
    for item in items:
        item.seats_left = item.event.remainingseats()
    return render(request, 'registrations.html', {
        'registrations': items,
        'pending_count': sum(1 for i in items if i.status == 'Pending'),
    })


def decisionerror(text, status):
    return JsonResponse({'success': False, 'message': text}, status=status)


#ajax endpoint to accept or reject a registration
@require_POST
def registrationdecisionapi(request, registration_id):
    if not request.user.is_authenticated:
        return decisionerror('Please log in first.', 401)
    if request.user.role != 'admin':
        return decisionerror('Only an administrator can decide on registrations.', 403)

    form = DecisionForm(request.POST)
    if not form.is_valid():
        return decisionerror(next(iter(form.errors.values()))[0], 400)
    decision = form.cleaned_data['decision']

    with transaction.atomic():
        item = registration.objects.select_for_update().filter(pk=registration_id).first()
        if item is None:
            return decisionerror('This registration no longer exists.', 404)
        if item.status != 'Pending':
            return decisionerror('This registration was already %s.' % item.status.lower(), 409)
        ev = event.objects.select_for_update().get(pk=item.event_id)
        if decision == 'Accepted' and ev.remainingseats() <= 0:
            return decisionerror('Cannot accept: this event is full. You can reject the request instead.', 409)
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
