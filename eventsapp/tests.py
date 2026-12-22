
# Create your tests here.
#tests: sign up, login, logout, guest pages and the username check api
import datetime

from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import include, path
from django.utils import timezone

from .models import event, registration, user

urlpatterns = [path('', include('eventsapp.urls'))]

GOOD = {'username': 'Sara_1', 'email': 'sara@example.com', 'password': 'Passw0rd1',
        'confirm_password': 'Passw0rd1', 'role': 'user'}


def make_user(name='sara', pw='Passw0rd1', role='user', email=None):
    return user.objects.create_user(username=name, password=pw, role=role,
                                    email=email or name + '@example.com')


def make_event(title='Conf', days=5, seats=2, owner=None, category='Conference'):
    owner = owner or make_user('boss', role='admin')
    return event.objects.create(
        title=title, date=datetime.date.today() + datetime.timedelta(days=days),
        location='Cairo', category=category, numberofseats=seats,
        description='About it', createdby=owner)


@override_settings(ROOT_URLCONF='eventsapp.tests')
class SignUpTests(TestCase):
    def post(self, **changes):
        data = dict(GOOD)
        data.update(changes)
        return self.client.post('/signup/', data)

    def test_page_loads(self):
        r = self.client.get('/signup/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'csrfmiddlewaretoken')

    def test_valid_signup_creates_hashed_user_and_redirects_to_login(self):
        r = self.post()
        self.assertRedirects(r, '/login/')
        u = user.objects.get(username='Sara_1')
        self.assertEqual(u.role, 'user')
        self.assertNotEqual(u.password, 'Passw0rd1')
        self.assertTrue(u.check_password('Passw0rd1'))

    def test_admin_role_can_be_chosen(self):
        self.post(role='admin')
        self.assertEqual(user.objects.get(username='Sara_1').role, 'admin')

    def test_username_rules(self):
        for bad in ['ab', 'a' * 21, 'bad name', 'bad-name', 'نور_ok1']:
            r = self.post(username=bad)
            self.assertEqual(r.status_code, 200, bad)
            self.assertIn('username', r.context['form'].errors, bad)
        self.assertEqual(user.objects.count(), 0)

    def test_username_boundaries_accepted(self):
        self.post(username='abc', email='a@example.com')
        self.post(username='a' * 20, email='b@example.com')
        self.assertEqual(user.objects.count(), 2)

    def test_username_unique_case_insensitive(self):
        make_user('Sara_1', email='x@example.com')
        r = self.post(username='sara_1')
        self.assertIn('username', r.context['form'].errors)
        self.assertEqual(user.objects.count(), 1)

    def test_email_valid_and_unique_case_insensitive(self):
        r = self.post(email='not-an-email')
        self.assertIn('email', r.context['form'].errors)
        make_user('other', email='Sara@Example.com')
        r = self.post()
        self.assertIn('email', r.context['form'].errors)

    def test_password_rules(self):
        for bad in ['Sh0rt', 'alllowercase1', 'ALLUPPERCASE1', 'NoDigitsHere']:
            r = self.post(password=bad, confirm_password=bad)
            self.assertIn('password', r.context['form'].errors, bad)
        self.assertEqual(user.objects.count(), 0)

    def test_spec_valid_password_not_blocked_by_common_password_list(self):
        #Password1 is on django's common password list but meets the project rules
        r = self.post(password='Password1', confirm_password='Password1')
        self.assertRedirects(r, '/login/')

    def test_confirm_must_match(self):
        r = self.post(confirm_password='Different1')
        self.assertIn('confirm_password', r.context['form'].errors)
        self.assertEqual(user.objects.count(), 0)

    def test_role_required_and_limited(self):
        for bad in ['', 'superuser', 'staff']:
            r = self.post(role=bad)
            self.assertIn('role', r.context['form'].errors, bad)
        self.assertEqual(user.objects.count(), 0)

    def test_cannot_make_staff_by_posting_extra_fields(self):
        self.post(is_staff='on', is_superuser='on')
        u = user.objects.get(username='Sara_1')
        self.assertFalse(u.is_staff or u.is_superuser)

    def test_missing_fields_show_errors(self):
        r = self.client.post('/signup/', {})
        self.assertEqual(len(r.context['form'].errors), 5)

    def test_form_keeps_typed_username_after_error(self):
        r = self.post(confirm_password='nope')
        self.assertContains(r, 'value="Sara_1"')

    def test_success_message_on_login_page(self):
        r = self.client.post('/signup/', GOOD, follow=True)
        self.assertContains(r, 'Account created')

    def test_logged_in_user_cannot_open_signup(self):
        make_user()
        self.client.login(username='sara', password='Passw0rd1')
        self.assertRedirects(self.client.get('/signup/'), '/events/')


@override_settings(ROOT_URLCONF='eventsapp.tests')
class LoginLogoutTests(TestCase):
    def setUp(self):
        make_user('sara', role='user')
        make_user('boss', role='admin')

    def test_user_goes_to_events(self):
        r = self.client.post('/login/', {'username': 'sara', 'password': 'Passw0rd1'})
        self.assertRedirects(r, '/events/')
        self.assertIn('_auth_user_id', self.client.session)

    def test_admin_goes_to_admin_events(self):
        r = self.client.post('/login/', {'username': 'boss', 'password': 'Passw0rd1'})
        self.assertRedirects(r, '/adminevents/')

    def test_username_not_case_sensitive_on_login(self):
        r = self.client.post('/login/', {'username': 'SARA', 'password': 'Passw0rd1'})
        self.assertRedirects(r, '/events/')

    def test_generic_error_wrong_password_and_unknown_user_are_identical(self):
        a = self.client.post('/login/', {'username': 'sara', 'password': 'Wrong123x'})
        b = self.client.post('/login/', {'username': 'nobody', 'password': 'Wrong123x'})
        self.assertEqual(a.context['form'].non_field_errors(), b.context['form'].non_field_errors())
        self.assertContains(a, 'Invalid username or password')
        self.assertNotContains(a, 'does not exist')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_empty_fields(self):
        r = self.client.post('/login/', {})
        self.assertEqual(set(r.context['form'].errors), {'username', 'password'})

    def test_logout_post_ends_session(self):
        self.client.login(username='sara', password='Passw0rd1')
        r = self.client.post('/logout/')
        self.assertRedirects(r, '/login/')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_get_not_allowed(self):
        self.client.login(username='sara', password='Passw0rd1')
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_logged_in_cannot_open_login(self):
        self.client.login(username='boss', password='Passw0rd1')
        self.assertRedirects(self.client.get('/login/'), '/adminevents/')

    def test_navbar_changes_with_role(self):
        self.assertContains(self.client.get('/'), 'Sign up')
        self.client.login(username='sara', password='Passw0rd1')
        r = self.client.get('/')
        self.assertContains(r, 'My Registrations')
        self.assertNotContains(r, 'Sign up')


class LoginWithoutOtherMembersPagesTests(TestCase):
    def test_user_login_redirects_to_events(self):
        make_user('sara')
        r = self.client.post('/login/', {'username': 'sara', 'password': 'Passw0rd1'})
        self.assertRedirects(r, '/events/')


@override_settings(ROOT_URLCONF='eventsapp.tests')
class CheckUsernameApiTests(TestCase):
    def get(self, name=None, **kw):
        params = {} if name is None else {'username': name}
        return self.client.get('/api/check-username/', params, **kw)

    def test_available(self):
        r = self.get('fresh_name')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r['Content-Type'], 'application/json')
        self.assertEqual(r.json()['available'], True)

    def test_taken_case_insensitive(self):
        make_user('Sara_1')
        for n in ['Sara_1', 'sara_1', 'SARA_1']:
            j = self.get(n).json()
            self.assertFalse(j['available'], n)
            self.assertIn('taken', j['message'])

    def test_bad_input_gets_400_json(self):
        for n in [None, '', '   ', 'ab', 'a' * 21, 'no spaces', "x'; DROP TABLE--"]:
            r = self.get(n)
            self.assertEqual(r.status_code, 400, n)
            self.assertFalse(r.json()['available'])

    def test_post_not_allowed(self):
        self.assertEqual(self.client.post('/api/check-username/', {'username': 'abc'}).status_code, 405)

    def test_trims_spaces(self):
        make_user('sara')
        self.assertFalse(self.get('  sara ').json()['available'])


@override_settings(ROOT_URLCONF='eventsapp.tests')
class GuestPagesTests(TestCase):
    def test_empty_states(self):
        self.assertContains(self.client.get('/'), 'No upcoming events yet')
        self.assertContains(self.client.get('/guestevents/'), 'No events yet')

    def test_home_shows_only_three_soonest_upcoming(self):
        boss = make_user('boss', role='admin')
        for i, d in enumerate([10, 1, 7, 3, -4]):
            make_event('Ev%d' % i, days=d, owner=boss)
        html = self.client.get('/').content.decode()
        self.assertIn('Ev1', html)
        self.assertIn('Ev3', html)
        self.assertIn('Ev2', html)
        self.assertNotIn('Ev0', html)  #4th soonest
        self.assertNotIn('Ev4', html)  #past

    def test_home_guest_cta_hidden_when_logged_in(self):
        self.assertContains(self.client.get('/'), 'Your next big experience')
        make_user('sara')
        self.client.login(username='sara', password='Passw0rd1')
        self.assertNotContains(self.client.get('/'), 'Your next big experience')

    def test_admin_home_counts(self):
        boss = make_user('boss', role='admin')
        e = make_event(owner=boss)
        registration.objects.create(user=make_user('sara'), event=e)
        self.client.login(username='boss', password='Passw0rd1')
        r = self.client.get('/')
        self.assertContains(r, 'PENDING')
        self.assertEqual(r.context['pending_count'], 1)
        self.assertEqual(r.context['my_event_count'], 1)

    def test_list_shows_all_sorted_and_marks_past(self):
        boss = make_user('boss', role='admin')
        make_event('Later', days=9, owner=boss)
        make_event('Old', days=-3, owner=boss)
        make_event('Soon', days=2, owner=boss)
        r = self.client.get('/guestevents/')
        self.assertEqual([e.title for e in r.context['events']], ['Old', 'Soon', 'Later'])
        self.assertContains(r, '(past)')

    def test_seats_left_counts_only_accepted(self):
        e = make_event(seats=3)
        registration.objects.create(user=make_user('a1'), event=e, status='Accepted')
        registration.objects.create(user=make_user('a2'), event=e, status='Pending')
        registration.objects.create(user=make_user('a3'), event=e, status='Rejected')
        self.assertContains(self.client.get('/guestevents/'), '2 left of 3')
        self.assertEqual(self.client.get('/guestdetails/%d/' % e.id).context['event'].left, 2)

    def test_details_buttons_by_role(self):
        e = make_event()
        url = '/guestdetails/%d/' % e.id
        self.assertContains(self.client.get(url), 'Log in to register')
        make_user('sara')
        self.client.login(username='sara', password='Passw0rd1')
        self.assertContains(self.client.get(url), '/eventdetails/%d/' % e.id)
        self.client.logout()
        make_user('adm', role='admin')
        self.client.login(username='adm', password='Passw0rd1')
        self.assertContains(self.client.get(url), '/admindetails/%d/' % e.id)

    def test_details_missing_event(self):
        r = self.client.get('/guestdetails/999/')
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, 'Event not found', status_code=404)

    def test_titles_are_escaped(self):
        make_event(title='<script>alert(1)</script>')
        html = self.client.get('/guestevents/').content.decode()
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertIn('&lt;script&gt;', html)


#member 3: admin event management
EVENT_DATA = {'title': 'Web Summit', 'location': 'Cairo University',
              'category': 'Conference', 'numberofseats': '100',
              'description': 'A full day of talks about the modern web.'}


def future(days=10):
    #same "today" as the server (settings.TIME_ZONE), not the computer clock
    return (timezone.localdate() + datetime.timedelta(days=days)).isoformat()


@override_settings(ROOT_URLCONF='eventsapp.tests')
class AdminAccessTests(TestCase):
    def test_guest_is_sent_to_login(self):
        for url in ['/adminhome/', '/adminevents/', '/addevent/']:
            self.assertRedirects(self.client.get(url), '/login/', fetch_redirect_response=False)

    def test_normal_user_gets_access_denied(self):
        make_user('sara')
        self.client.login(username='sara', password='Passw0rd1')
        e = make_event()
        for url in ['/adminhome/', '/adminevents/', '/addevent/', '/admindetails/%d/' % e.id,
                    '/editevent/%d/' % e.id, '/deleteevent/%d/' % e.id]:
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.client.post('/deleteevent/%d/' % e.id)
        self.assertTrue(event.objects.filter(pk=e.id).exists())


class AdminPageTestCase(TestCase):
    def setUp(self):
        self.boss = make_user('boss', role='admin')
        self.client.login(username='boss', password='Passw0rd1')

    def add(self, **changes):
        data = dict(EVENT_DATA, date=future())
        data.update(changes)
        return self.client.post('/addevent/', data)


@override_settings(ROOT_URLCONF='eventsapp.tests')
class AdminHomeAndListTests(AdminPageTestCase):
    def test_home_counts(self):
        make_event('Mine', owner=self.boss)
        other = make_user('other', role='admin')
        e = make_event('Theirs', owner=other)
        registration.objects.create(user=make_user('sara'), event=e, status='Pending')
        r = self.client.get('/adminhome/')
        self.assertEqual(r.context['my_event_count'], 1)
        self.assertEqual(r.context['pending_count'], 1)

    def test_list_empty_state(self):
        self.assertContains(self.client.get('/adminevents/'), 'No events found.')

    def test_list_shows_events_sorted_with_actions(self):
        b = make_event('Later', days=9, owner=self.boss)
        a = make_event('Sooner', days=2, owner=self.boss)
        r = self.client.get('/adminevents/')
        self.assertEqual([ev.id for ev in r.context['events']], [a.id, b.id])
        for url in ['/admindetails/%d/', '/editevent/%d/', '/deleteevent/%d/']:
            self.assertContains(r, url % a.id)

    def test_details_and_missing(self):
        e = make_event('Shown', seats=5, owner=self.boss)
        registration.objects.create(user=make_user('sara'), event=e, status='Accepted')
        r = self.client.get('/admindetails/%d/' % e.id)
        self.assertContains(r, 'Shown')
        self.assertEqual(r.context['event'].left, 4)
        self.assertEqual(self.client.get('/admindetails/999/').status_code, 404)
        self.assertEqual(self.client.get('/editevent/999/').status_code, 404)
        self.assertEqual(self.client.get('/deleteevent/999/').status_code, 404)


@override_settings(ROOT_URLCONF='eventsapp.tests')
class AddEventTests(AdminPageTestCase):
    def test_page_loads_with_min_today(self):
        r = self.client.get('/addevent/')
        self.assertContains(r, 'min="%s"' % future(0))

    def test_valid_add_saves_with_session_admin_as_creator(self):
        r = self.add(createdby=999)
        self.assertRedirects(r, '/adminevents/')
        e = event.objects.get()
        self.assertEqual(e.createdby, self.boss)
        self.assertEqual(e.numberofseats, 100)

    def test_today_allowed_past_refused(self):
        self.add(date=future(0))
        r = self.add(title='Old one', date=future(-1))
        self.assertIn('date', r.context['form'].errors)
        self.assertEqual(event.objects.count(), 1)

    def test_field_rules(self):
        bad = [('title', 'ab'), ('title', 'x' * 81), ('location', 'a'), ('location', 'x' * 61),
               ('category', 'Party'), ('numberofseats', '0'), ('numberofseats', '10001'),
               ('numberofseats', '2.5'), ('description', 'too short'),
               ('description', 'x' * 501), ('date', 'not-a-date')]
        for field, value in bad:
            r = self.add(**{field: value})
            self.assertIn(field, r.context['form'].errors, (field, value))
        self.assertEqual(event.objects.count(), 0)

    def test_required_fields_and_spaces_only(self):
        r = self.client.post('/addevent/', {'title': '   '})
        for field in ['title', 'date', 'location', 'category', 'numberofseats', 'description']:
            self.assertIn(field, r.context['form'].errors, field)

    def test_boundaries_accepted(self):
        self.add(title='abc', location='ab', numberofseats='1', description='x' * 20)
        self.add(title='y' * 80, location='z' * 60, numberofseats='10000', description='x' * 500)
        self.assertEqual(event.objects.count(), 2)

    def test_duplicate_title_date_location_case_insensitive(self):
        self.add()
        r = self.add(title='web summit', location='CAIRO UNIVERSITY')
        self.assertContains(r, 'same title, date and location')
        self.assertEqual(event.objects.count(), 1)
        self.add(location='Giza')  #different location is fine
        self.assertEqual(event.objects.count(), 2)


@override_settings(ROOT_URLCONF='eventsapp.tests')
class EditEventTests(AdminPageTestCase):
    def post(self, e, **changes):
        data = dict(EVENT_DATA, title=e.title, location=e.location,
                    date=e.date.isoformat(), numberofseats=str(e.numberofseats))
        data.update(changes)
        return self.client.post('/editevent/%d/' % e.id, data)

    def test_form_prefilled(self):
        e = make_event('Prefill', owner=self.boss)
        r = self.client.get('/editevent/%d/' % e.id)
        self.assertContains(r, 'value="Prefill"')
        self.assertContains(r, 'value="%s"' % e.date.isoformat())

    def test_valid_edit(self):
        e = make_event('Before', owner=self.boss)
        r = self.post(e, title='After', numberofseats='50')
        self.assertRedirects(r, '/adminevents/')
        e.refresh_from_db()
        self.assertEqual((e.title, e.numberofseats), ('After', 50))
        self.assertEqual(e.createdby, self.boss)

    def test_past_event_keeps_its_date_but_cannot_move_to_another_past_date(self):
        e = make_event('Old', days=-3, owner=self.boss)
        self.assertRedirects(self.post(e, title='Old renamed'), '/adminevents/')
        r = self.post(e, date=future(-5))
        self.assertIn('date', r.context['form'].errors)
        self.assertRedirects(self.post(e, date=future(4)), '/adminevents/')

    def test_upcoming_event_cannot_move_to_past(self):
        e = make_event('Soon', owner=self.boss)
        r = self.post(e, date=future(-1))
        self.assertIn('date', r.context['form'].errors)

    def test_seats_not_below_accepted(self):
        e = make_event('Busy', seats=5, owner=self.boss)
        for name in ['u1', 'u2', 'u3']:
            registration.objects.create(user=make_user(name), event=e, status='Accepted')
        registration.objects.create(user=make_user('u4'), event=e, status='Pending')
        r = self.post(e, numberofseats='2')
        self.assertContains(r, 'accepted registrations (3)')
        self.assertRedirects(self.post(e, numberofseats='3'), '/adminevents/')

    def test_duplicate_excludes_itself(self):
        e = make_event('Same', owner=self.boss)
        self.assertRedirects(self.post(e), '/adminevents/')
        other = make_event('Other', owner=self.boss)
        r = self.post(other, title='SAME', date=e.date.isoformat(), location='cairo')
        self.assertIn('__all__', r.context['form'].errors)

    def test_header_keeps_saved_title_after_error(self):
        e = make_event('Saved', owner=self.boss)
        r = self.post(e, title='ab')
        self.assertEqual(r.context['event'].title, 'Saved')
        e.refresh_from_db()
        self.assertEqual(e.title, 'Saved')


@override_settings(ROOT_URLCONF='eventsapp.tests')
class DeleteEventTests(AdminPageTestCase):
    def test_get_warns_and_does_not_delete(self):
        e = make_event('Doomed', owner=self.boss)
        registration.objects.create(user=make_user('sara'), event=e, status='Pending')
        r = self.client.get('/deleteevent/%d/' % e.id)
        self.assertContains(r, 'Warning:')
        self.assertContains(r, 'will be deleted too')
        self.assertTrue(event.objects.filter(pk=e.id).exists())

    def test_post_deletes_event_and_its_registrations(self):
        e = make_event('Doomed', owner=self.boss)
        keep = make_event('Kept', owner=self.boss)
        sara = make_user('sara')
        registration.objects.create(user=sara, event=e, status='Accepted')
        registration.objects.create(user=make_user('omar'), event=e, status='Pending')
        registration.objects.create(user=sara, event=keep, status='Pending')
        r = self.client.post('/deleteevent/%d/' % e.id, follow=True)
        self.assertRedirects(r, '/adminevents/')
        self.assertContains(r, '2 registrations were deleted')
        self.assertFalse(event.objects.filter(pk=e.id).exists())
        self.assertEqual(registration.objects.count(), 1)


#member 4: user browsing and live search
@override_settings(ROOT_URLCONF='eventsapp.tests')
class UserBrowsingTests(TestCase):
    def setUp(self):
        self.owner = make_user('boss', role='admin')
        self.normal = make_user('sara', role='user')
        self.client.login(username='sara', password='Passw0rd1')

    def test_guest_and_admin_cannot_open_user_pages(self):
        self.client.logout()
        for url in ['/userhome/', '/events/', '/search/']:
            self.assertRedirects(self.client.get(url), '/login/')
        make_user('admin', role='admin')
        self.client.login(username='admin', password='Passw0rd1')
        for url in ['/userhome/', '/events/', '/search/']:
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_user_home_and_events_list_use_database(self):
        make_event('Soon', days=2, owner=self.owner)
        make_event('Later', days=8, owner=self.owner)
        home = self.client.get('/userhome/')
        listing = self.client.get('/events/')
        self.assertContains(home, 'Welcome back, sara')
        self.assertContains(home, 'Soon')
        self.assertContains(listing, 'Soon')
        self.assertContains(listing, 'Later')

    def test_combined_server_search_filters(self):
        first = make_event('Python Workshop', days=5, seats=30, owner=self.owner, category='Workshop')
        first.location = 'Cairo Hub'
        first.save()
        make_event('Other Conference', days=6, seats=5, owner=self.owner, category='Conference')
        r = self.client.get('/search/', {
            'id': str(first.id),
            'title': 'python',
            'date': first.date.isoformat(),
            'location': 'hub',
            'category': 'Workshop',
            'seats': '20',
        })
        self.assertEqual([ev.id for ev in r.context['events']], [first.id])
        self.assertContains(r, '1 event found')

    def test_search_empty_state_and_clear_link(self):
        r = self.client.get('/search/?title=no-such-event')
        self.assertContains(r, 'No events match your search')
        self.assertContains(r, 'Clear')

    def test_bad_search_values_get_visible_server_error(self):
        r = self.client.get('/search/?id=-2')
        self.assertContains(r, 'Event ID must be a positive whole number.')


@override_settings(ROOT_URLCONF='eventsapp.tests')
class SearchEventsApiTests(TestCase):
    def setUp(self):
        self.owner = make_user('boss', role='admin')
        self.normal = make_user('sara', role='user')
        self.event = make_event('Django Meetup', days=4, seats=40, owner=self.owner, category='Meetup')
        self.event.location = 'Alexandria'
        self.event.save()

    def test_permission_and_method_rules(self):
        r = self.client.get('/api/search-events/')
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()['error'], 'Please log in to search events.')
        make_user('admin', role='admin')
        self.client.login(username='admin', password='Passw0rd1')
        self.assertEqual(self.client.get('/api/search-events/').status_code, 403)
        self.client.logout()
        self.client.login(username='sara', password='Passw0rd1')
        self.assertEqual(self.client.post('/api/search-events/').status_code, 405)

    def test_api_combined_filter_and_json_shape(self):
        self.client.login(username='sara', password='Passw0rd1')
        r = self.client.get('/api/search-events/', {
            'title': 'django',
            'location': 'alex',
            'category': 'Meetup',
            'seats': '25',
        })
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['events'][0]['id'], self.event.id)
        self.assertEqual(data['events'][0]['numberOfSeats'], 40)

    def test_api_invalid_filter_returns_json_error(self):
        self.client.login(username='sara', password='Passw0rd1')
        r = self.client.get('/api/search-events/', {'seats': '10001'})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()['count'], 0)
        self.assertIn('Minimum seats', r.json()['error'])


#member 5: event details, registration & my registrations + AJAX #3
class UserRegistrationFlowTests(TestCase):
    def setUp(self):
        self.owner = make_user('boss', role='admin')
        self.sara = make_user('sara', role='user')
        self.ev = make_event('Tech Workshop', days=5, seats=2, owner=self.owner, category='Workshop')
        self.client.login(username='sara', password='Passw0rd1')

    def test_permissions_for_user_registration_pages(self):
        self.client.logout()
        for url in [f'/eventdetails/{self.ev.id}/', f'/register/{self.ev.id}/', '/myevents/']:
            self.assertRedirects(self.client.get(url), '/login/')
        self.assertEqual(self.client.post(f'/api/register-event/{self.ev.id}/').status_code, 401)

        self.client.login(username='boss', password='Passw0rd1')
        for url in [f'/eventdetails/{self.ev.id}/', f'/register/{self.ev.id}/', '/myevents/']:
            self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(f'/api/register-event/{self.ev.id}/').status_code, 403)

    def test_event_details_shows_register_and_disables_when_unavailable(self):
        r = self.client.get(f'/eventdetails/{self.ev.id}/')
        self.assertContains(r, 'Tech Workshop')
        self.assertContains(r, 'img-workshop')
        self.assertContains(r, 'Register for this event')

        past = make_event('Old Talk', days=-2, owner=self.owner)
        r_past = self.client.get(f'/eventdetails/{past.id}/')
        self.assertContains(r_past, 'This event has already passed.')
        self.assertContains(r_past, 'Registration unavailable')

        full = make_event('Tiny Meetup', days=3, seats=1, owner=self.owner)
        registration.objects.create(user=make_user('other'), event=full, status='Accepted')
        r_full = self.client.get(f'/eventdetails/{full.id}/')
        self.assertContains(r_full, 'This event is full.')

    def test_ajax_register_event_validation_and_success(self):
        bad = self.client.post(f'/api/register-event/{self.ev.id}/', {
            'fullname': 'Sa', 'phone': '123', 'agree': ''
        })
        self.assertEqual(bad.status_code, 400)
        self.assertFalse(bad.json()['success'])

        ok = self.client.post(f'/api/register-event/{self.ev.id}/', {
            'fullname': 'Sara Ahmed', 'phone': '+201012345678',
            'reason': 'Learn Django', 'agree': 'on'
        })
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()['success'])
        reg = registration.objects.get(user=self.sara, event=self.ev)
        self.assertEqual(reg.status, 'Pending')

        dup = self.client.post(f'/api/register-event/{self.ev.id}/', {
            'fullname': 'Sara Ahmed', 'phone': '+201012345678', 'agree': 'on'
        })
        self.assertEqual(dup.status_code, 400)
        self.assertIn('already registered', dup.json()['message'])

    def test_standard_post_register_fallback_and_my_registrations(self):
        r = self.client.post(f'/register/{self.ev.id}/', {
            'fullname': 'Sara Ahmed', 'phone': '01012345678',
            'reason': 'Networking', 'agree': 'on'
        }, follow=True)
        self.assertRedirects(r, '/myevents/')
        self.assertContains(r, 'Tech Workshop')
        self.assertContains(r, 'Pending')
        self.assertContains(r, 'Waiting for the organizer to decide.')

        reg = registration.objects.get(user=self.sara, event=self.ev)
        reg.status = 'Accepted'
        reg.save()
        r2 = self.client.get('/myevents/')
        self.assertContains(r2, 'Accepted')
        self.assertContains(r2, 'Your registration has been accepted.')


#member 6: manage registrations + AJAX #4
class RegistrationDecisionTests(TestCase):
    def setUp(self):
        boss = make_user('boss', role='admin')
        ev = make_event(seats=1, owner=boss)
        self.a = registration.objects.create(user=make_user('a1'), event=ev)
        self.b = registration.objects.create(user=make_user('a2'), event=ev)
        self.client.login(username='boss', password='Passw0rd1')

    def decide(self, item, decision, message=''):
        return self.client.post('/api/registration-decision/%d/' % item.pk,
                                {'decision': decision, 'message': message})

    def test_page_lists_requests(self):
        self.assertContains(self.client.get('/registrations/'), 'wants to join', count=2)

    def test_accept_then_full_then_reject(self):
        self.assertEqual(self.decide(self.a, 'Accepted').json()['adminMessage'],
                         'Your registration was accepted')
        self.assertEqual(self.decide(self.b, 'Accepted').status_code, 409)
        self.assertEqual(self.decide(self.b, 'Rejected').status_code, 400)
        self.assertEqual(self.decide(self.b, 'Rejected', 'Full').status_code, 200)
        self.assertEqual(self.decide(self.a, 'Rejected', 'No').status_code, 409)

    def test_bad_requests_and_permissions(self):
        self.assertEqual(self.decide(self.a, 'Maybe').status_code, 400)
        self.assertEqual(self.decide(self.a, 'Accepted', 'x' * 201).status_code, 400)
        self.client.login(username='a1', password='Passw0rd1')
        self.assertEqual(self.decide(self.a, 'Accepted').status_code, 403)
        self.client.logout()
        self.assertEqual(self.decide(self.a, 'Accepted').status_code, 401)
