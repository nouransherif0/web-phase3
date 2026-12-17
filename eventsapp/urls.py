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
]
