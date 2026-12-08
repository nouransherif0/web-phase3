#main urls for the project
from django.urls import path, include

urlpatterns = [
    path('',include('eventsapp.urls')),
]
