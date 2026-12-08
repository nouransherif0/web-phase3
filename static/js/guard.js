// guard.js - checks if current user is allowed on this page
function runPageGuard() {
  var access = document.body.getAttribute('data-access') || 'public';
  var s = getSession();
 var goTo = null;

  if (access === 'guest-only') {
    if(s) {
      goTo=homePageFor(s.role); }
  } else if (access === 'user' || access === 'admin') {
    if (!s){
      goTo = 'login.html';
    } else if (s.role !== access){
        goTo = homePageFor(s.role); } }
 if (goTo) {
    document.body.classList.remove('guard-ok');
    window.location.href = goTo;
    return false; }


  document.body.classList.add('guard-ok');
  return true; }

runPageGuard();
