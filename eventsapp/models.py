#models for user, event and registration tables
from django.db import models
from django.contrib.auth.models import AbstractUser


class user(AbstractUser):
    role = models.CharField(max_length=10,choices=[('user','user'),('admin','admin')],default='user')

    def isadmin(self):
      return self.role=='admin'

    def isnormaluser(self):
        return self.role == 'user'

    def __str__(self):
        return self.username



class event(models.Model):
    categorychoices = [
        ('Conference', 'Conference'),
        ('Workshop','Workshop'),
        ('Meetup', 'Meetup')
    ]
    title=models.CharField(max_length=80)
    date = models.DateField()
    location = models.CharField(max_length=60)
    category=models.CharField(max_length=20, choices=categorychoices)
    numberofseats = models.IntegerField()
    description = models.TextField(max_length=500)
    createdby = models.ForeignKey(user, on_delete=models.CASCADE, related_name='createdevents')


    #count accepted people and subtract from total seats
    def acceptedcount(self):
        return self.registrations.filter(status='Accepted').count()

    def remainingseats(self):
        left = self.numberofseats - self.acceptedcount()
        if left<0:
           return 0
        return left

    def __str__(self):
        return self.title


class registration(models.Model):
    statuschoices = [
        ('Pending','Pending'),
        ('Accepted','Accepted'),
        ('Rejected','Rejected')
    ]
    user = models.ForeignKey(user,on_delete=models.CASCADE,related_name='registrations')
    event = models.ForeignKey(event, on_delete=models.CASCADE, related_name='registrations')
    registerdate = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=statuschoices, default='Pending')
    message = models.TextField(blank=True,default='')
    fullname = models.CharField(max_length=80, blank=True, default='')
    phone = models.CharField(max_length=20, blank=True, default='')
    reason = models.CharField(max_length=300, blank=True, default='')

    class Meta:
        unique_together = ('user', 'event')


    def __str__(self):
        return self.user.username + ' - ' + self.event.title
