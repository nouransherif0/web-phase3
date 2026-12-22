#url routes for eventsapp
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('guestevents/', views.guest_events, name='guestevents'),
    path('guestdetails/<int:event_id>/', views.guest_details, name='guestdetails'),
    path('api/check-username/', views.check_username, name='checkusername'),
    path('adminhome/', views.admin_home, name='adminhome'),
    path('adminevents/', views.admin_events, name='adminevents'),
    path('admindetails/<int:event_id>/', views.admin_details, name='admindetails'),
    path('addevent/', views.add_event, name='addevent'),
    path('editevent/<int:event_id>/', views.edit_event, name='editevent'),
    path('deleteevent/<int:event_id>/', views.delete_event, name='deleteevent'),
    path('userhome/', views.user_home, name='userhome'),
    path('events/', views.events_list, name='events'),
    path('search/', views.search_events, name='searchevents'),
    path('api/search-events/', views.search_events_api, name='search_events_api'),

    # member 5: event registration
    path('eventdetails/<int:event_id>/', views.event_details_view, name='eventdetails'),
    path('register/<int:event_id>/', views.register_event_view, name='registerevent'),
    path('myevents/', views.my_registrations_view, name='myevents'),
    path('api/register-event/<int:event_id>/', views.register_event_api, name='register_event_api'),

    # member 6: manage registrations + AJAX #4
    path('registrations/', views.manage_registrations_view, name='registrations'),
    path('api/registration-decision/<int:registration_id>/', views.registration_decision_api, name='registration_decision_api'),

]
