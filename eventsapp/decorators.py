#access decorators to check login and user role before opening pages
from functools import wraps
from django.shortcuts import redirect, render


def homepagefor(u):
    if u.role=='admin':
      return 'adminevents'
    return 'events'


#for pages only guests can open like login and signup
def guestonly(viewfunc):
    @wraps(viewfunc)
    def wrapper(request,*args,**kwargs):
        if request.user.is_authenticated:
           return redirect(homepagefor(request.user))
        return viewfunc(request, *args, **kwargs)
    return wrapper

def userrequired(viewfunc):
    @wraps(viewfunc)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role!='user':
            return render(request,'accessdenied.html', {'homeurl': homepagefor(request.user)}, status=403)
        return viewfunc(request,*args,**kwargs)
    return wrapper


def adminrequired(viewfunc):
    @wraps(viewfunc)
    def wrapper(request,*args, **kwargs):
        if not request.user.is_authenticated:
           return redirect('login')
        if request.user.role != 'admin':
            return render(request, 'accessdenied.html',{'homeurl': homepagefor(request.user)},status=403)
        return viewfunc(request, *args, **kwargs)
    return wrapper
