#url routes for eventsapp pages and api endpoints
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signupview, name='signup'),
    path('login/', views.loginview, name='login'),
    path('logout/', views.logoutview, name='logout'),
    path('guestevents/', views.guestevents, name='guestevents'),
    path('guestdetails/<int:event_id>/', views.guestdetails, name='guestdetails'),
    path('api/check-username/', views.checkusername, name='checkusername'),

    path('adminhome/', views.adminhome, name='adminhome'),
    path('adminevents/', views.adminevents, name='adminevents'),
    path('admindetails/<int:event_id>/', views.admindetails, name='admindetails'),
    path('addevent/', views.addevent, name='addevent'),
    path('editevent/<int:event_id>/', views.editevent, name='editevent'),
    path('deleteevent/<int:event_id>/', views.deleteevent, name='deleteevent'),

    path('userhome/', views.userhome, name='userhome'),
    path('events/', views.eventslist, name='events'),
    path('search/', views.searchevents, name='searchevents'),
    path('api/search-events/', views.searcheventsapi, name='search_events_api'),

    path('eventdetails/<int:event_id>/', views.eventdetailsview, name='eventdetails'),
    path('register/<int:event_id>/', views.registereventview, name='registerevent'),
    path('myevents/', views.myregistrationsview, name='myevents'),
    path('api/register-event/<int:event_id>/', views.registereventapi, name='register_event_api'),

    path('registrations/', views.manageregistrationsview, name='registrations'),
    path('api/registration-decision/<int:registration_id>/', views.registrationdecisionapi, name='registration_decision_api'),
]
