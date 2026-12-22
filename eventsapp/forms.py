
import re

from django import forms
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import event, user

USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,20}$')

ROLE_CHOICES = [
    ('', 'Choose an account type'),
    ('user', 'User (register for events)'),
    ('admin', 'Administrator (organize events)'),
]


def username_error(value):
    """returns an error text if the username format is wrong, otherwise None.
    used by the form and by the live check api so both give the same rules"""
    if len(value) < 3 or len(value) > 20:
        return 'Username must be between 3 and 20 characters.'
    if not USERNAME_RE.match(value):
        return 'Username can only contain letters, numbers and underscores.'
    return None


def username_taken(value):
    #case insensitive: Sara and sara are the same username
    return user.objects.filter(username__iexact=value).exists()


class SignUpForm(forms.Form):
    username = forms.CharField(
        max_length=150, strip=True,
        error_messages={'required': 'Username is required.'},
        widget=forms.TextInput(attrs={
            'id': 'username', 'required': True, 'minlength': 3, 'maxlength': 20,
            'pattern': '[A-Za-z0-9_]+', 'autocomplete': 'username',
            'title': 'Use 3 to 20 letters, numbers or underscores',
            'placeholder': 'Choose a username'}))
    email = forms.EmailField(
        error_messages={'required': 'Email is required.',
                        'invalid': 'Enter a valid email address, like name@example.com.'},
        widget=forms.EmailInput(attrs={
            'id': 'email', 'required': True, 'autocomplete': 'email',
            'placeholder': 'name@example.com'}))
    password = forms.CharField(
        strip=False,
        error_messages={'required': 'Password is required.'},
        widget=forms.PasswordInput(attrs={
            'id': 'password', 'required': True, 'minlength': 8,
            'pattern': '(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}',
            'title': 'Use at least 8 characters with an uppercase letter, a lowercase letter and a digit',
            'autocomplete': 'new-password', 'placeholder': 'At least 8 characters'}))
    confirm_password = forms.CharField(
        strip=False,
        error_messages={'required': 'Please confirm your password.'},
        widget=forms.PasswordInput(attrs={
            'id': 'confirm_password', 'required': True,
            'autocomplete': 'new-password', 'placeholder': 'Re-type your password'}))
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        error_messages={'required': 'Choose an account type.',
                        'invalid_choice': 'Choose either User or Administrator.'},
        widget=forms.Select(attrs={'id': 'role', 'required': True}))

    def clean_username(self):
        value = self.cleaned_data['username']
        problem = username_error(value)
        if problem:
            raise forms.ValidationError(problem)
        if username_taken(value):
            raise forms.ValidationError('This username is already taken.')
        return value

    def clean_email(self):
        value = self.cleaned_data['email'].strip()
        if user.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return value

    def clean_password(self):
        value = self.cleaned_data['password']
        if len(value) < 8:
            raise forms.ValidationError('Password must be at least 8 characters.')
        if not re.search(r'[a-z]', value):
            raise forms.ValidationError('Password must contain a lowercase letter.')
        if not re.search(r'[A-Z]', value):
            raise forms.ValidationError('Password must contain an uppercase letter.')
        if not re.search(r'[0-9]', value):
            raise forms.ValidationError('Password must contain a digit.')
        return value

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        confirm = cleaned.get('confirm_password')
        if pw and confirm and pw != confirm:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned

    def save(self):
        d = self.cleaned_data
        #create_user hashes the password, it is never stored as plain text
        return user.objects.create_user(
            username=d['username'], email=d['email'],
            password=d['password'], role=d['role'])


class LoginForm(forms.Form):
    username = forms.CharField(
        strip=True,
        error_messages={'required': 'Username is required.'},
        widget=forms.TextInput(attrs={
            'id': 'username', 'required': True, 'autocomplete': 'username',
            'placeholder': 'Your username'}))
    password = forms.CharField(
        strip=False,
        error_messages={'required': 'Password is required.'},
        widget=forms.PasswordInput(attrs={
            'id': 'password', 'required': True, 'autocomplete': 'current-password',
            'placeholder': 'Your password'}))

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        self.user_obj = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        name = cleaned.get('username')
        pw = cleaned.get('password')
        if name and pw:
            #usernames are not case sensitive for login, find the stored spelling
            found = user.objects.filter(username__iexact=name).first()
            account = None
            if found:
                account = authenticate(self.request, username=found.username, password=pw)
            if account is None:
                #same message for wrong username and wrong password on purpose
                raise forms.ValidationError('Invalid username or password.')
            self.user_obj = account
        return cleaned

    def get_user(self):
        return self.user_obj


CATEGORY_CHOICES = [('', 'Choose a category')] + event.categorychoices


class EventForm(forms.ModelForm):
    """add and edit event form for the admin. pass instance=ev when editing
    so the past date, accepted seats and duplicate rules know which event it is"""

    title = forms.CharField(
        strip=True,
        error_messages={'required': 'Title is required.'},
        widget=forms.TextInput(attrs={
            'id': 'title', 'required': True, 'minlength': 3, 'maxlength': 80,
            'placeholder': 'e.g. Web Development Conference'}))
    date = forms.DateField(
        input_formats=['%Y-%m-%d'],
        error_messages={'required': 'Please choose an event date.',
                        'invalid': 'Enter a valid date.'},
        widget=forms.DateInput(format='%Y-%m-%d', attrs={
            'id': 'date', 'type': 'date', 'required': True}))
    location = forms.CharField(
        strip=True,
        error_messages={'required': 'Location is required.'},
        widget=forms.TextInput(attrs={
            'id': 'location', 'required': True, 'minlength': 2, 'maxlength': 60,
            'placeholder': 'e.g. Cairo University'}))
    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        error_messages={'required': 'Please choose a category.',
                        'invalid_choice': 'Choose Conference, Workshop or Meetup.'},
        widget=forms.Select(attrs={'id': 'category', 'required': True}))
    numberofseats = forms.IntegerField(
        error_messages={'required': 'Number of seats is required.',
                        'invalid': 'Seats must be a whole number.'},
        widget=forms.NumberInput(attrs={
            'id': 'seats', 'required': True, 'min': 1, 'max': 10000, 'step': 1,
            'placeholder': 'e.g. 200'}))
    description = forms.CharField(
        strip=True,
        error_messages={'required': 'Description is required.'},
        widget=forms.Textarea(attrs={
            'id': 'description', 'rows': 5, 'required': True,
            'minlength': 20, 'maxlength': 500,
            'placeholder': 'Detailed description of the event (20 to 500 characters)'}))

    class Meta:
        model = event
        fields = ['title', 'date', 'location', 'category', 'numberofseats', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.editing = self.instance.pk is not None
        #remember the saved date, a past event may keep its own date when edited
        self.old_date = self.instance.date if self.editing else None
        today = timezone.localdate()
        if not self.editing or self.old_date >= today:
            self.fields['date'].widget.attrs['min'] = today.isoformat()

    def full_clean(self):
        super().full_clean()
        #red border on the inputs that have errors (same look as signup)
        for name in self.errors:
            if name in self.fields:
                self.fields[name].widget.attrs['class'] = 'is-invalid'

    def clean_title(self):
        value = self.cleaned_data['title']
        if len(value) < 3 or len(value) > 80:
            raise forms.ValidationError('Title must be between 3 and 80 characters.')
        return value

    def clean_date(self):
        value = self.cleaned_data['date']
        today = timezone.localdate()
        if value < today:
            #editing a past event is allowed only if its date is not changed
            if not (self.editing and value == self.old_date):
                raise forms.ValidationError('Event date cannot be in the past.')
        return value

    def clean_location(self):
        value = self.cleaned_data['location']
        if len(value) < 2 or len(value) > 60:
            raise forms.ValidationError('Location must be between 2 and 60 characters.')
        return value

    def clean_numberofseats(self):
        value = self.cleaned_data['numberofseats']
        if value < 1 or value > 10000:
            raise forms.ValidationError('Seats must be between 1 and 10000.')
        if self.editing:
            accepted = self.instance.acceptedcount()
            if value < accepted:
                raise forms.ValidationError(
                    'Seats cannot be less than the accepted registrations (%d).' % accepted)
        return value

    def clean_description(self):
        value = self.cleaned_data['description']
        if len(value) < 20 or len(value) > 500:
            raise forms.ValidationError('Description must be between 20 and 500 characters.')
        return value

    def clean(self):
        cleaned = super().clean()
        title = cleaned.get('title')
        date = cleaned.get('date')
        location = cleaned.get('location')
        if title and date and location:
            #same title + date + location is a duplicate, case insensitive
            same = event.objects.filter(title__iexact=title, date=date,
                                        location__iexact=location)
            if self.editing:
                same = same.exclude(pk=self.instance.pk)
            if same.exists():
                raise forms.ValidationError(
                    'Another event with the same title, date and location already exists.')
        return cleaned


#member 5: hanin
class RegisterForm(forms.Form):
    fullname = forms.CharField(min_length=3, max_length=80, label='Full Name')
    phone = forms.CharField(max_length=20, label='Phone Number')
    reason = forms.CharField(required=False, max_length=300, label='Reason for Attending (Optional)',
                             widget=forms.Textarea(attrs={'rows': 3}))
    agree = forms.BooleanField(label='I confirm that I will attend if accepted')

    def clean_phone(self):
        phone = self.cleaned_data['phone'].replace(' ', '')

        if phone.startswith('+'):
            number = phone[1:]
        else:
            number = phone

        if not number.isdigit() or len(number) < 8 or len(number) > 15:
            raise forms.ValidationError('Phone number must be 8 to 15 digits.')

        return phone




#member 6: admin accept / reject
class DecisionForm(forms.Form):
    decision = forms.ChoiceField(
        choices=[('Accepted', 'Accepted'), ('Rejected', 'Rejected')],
        error_messages={'required': 'Choose Accept or Reject.',
                        'invalid_choice': 'Choose Accept or Reject.'})
    message = forms.CharField(
        required=False, max_length=200, strip=True,
        error_messages={'max_length': 'Message cannot be longer than 200 characters.'})

    def clean(self):
        cleaned = super().clean()
        decision = cleaned.get('decision')
        if 'message' in cleaned and not cleaned['message']:
            if decision == 'Rejected':
                self.add_error('message', 'A message is required when rejecting.')
            elif decision == 'Accepted':
                cleaned['message'] = 'Your registration was accepted'
        return cleaned
