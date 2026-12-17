
import re

from django import forms
from django.contrib.auth import authenticate

from .models import user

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
