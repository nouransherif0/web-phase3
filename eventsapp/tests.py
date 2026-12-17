
# Create your tests here.
#tests: sign up, login, logout, guest pages and the username check api
import datetime

from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import include, path

from .models import event, registration, user

#stand-in pages for the url names that members 3 and 4 will add
stub_patterns = [
    path('events/', lambda r: HttpResponse('user events'), name='events'),
    path('adminevents/', lambda r: HttpResponse('admin events'), name='adminevents'),
]
urlpatterns = [path('', include('eventsapp.urls'))] + stub_patterns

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
    #until members 3 and 4 add events/adminevents the login must not crash
    def test_falls_back_to_home(self):
        make_user('sara')
        r = self.client.post('/login/', {'username': 'sara', 'password': 'Passw0rd1'})
        self.assertRedirects(r, '/')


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
