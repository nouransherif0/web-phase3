// guest-details.js - displays details for one event on the guest details page
var detailsBox = document.getElementById('guest-details-box');
var detailsMissing = document.getElementById('guest-details-missing');
var actionLink = document.getElementById('guest-details-action');


var params = new URLSearchParams(window.location.search);
var guestEventId = params.get('id');


function setDetailText(id, val){
   document.getElementById(id).textContent = val; }
function loadGuestDetails(){
  var ev = guestEventId === null ? null : getById(TABLES.EVENTS, guestEventId);



   if (!ev){
      detailsBox.hidden=true;
   detailsMissing.hidden = false;
     return; }


  detailsMissing.hidden = true;
  detailsBox.hidden = false;
 var cls = getCatClass(ev.category);
  var img = document.getElementById('details-img');
  img.className = 'details-img img-' + cls;

  var badge = document.getElementById('details-badge');
  badge.className = 'badge badge-' + cls;
  badge.textContent = ev.category;

  setDetailText('details-title', ev.title);
  setDetailText('details-id', ev.id);
  setDetailText('details-date', ev.date);
  setDetailText('details-location', ev.location);
  setDetailText('details-category', ev.category);
  setDetailText('details-seats', ev.numberOfSeats);
  setDetailText('details-remaining', seatsLeft(ev));
  setDetailText('details-description', ev.description);


   var s = getSession();
  if(s && s.role === ROLE_USER) {
    actionLink.href = 'eventdetails.html?id=' + ev.id;
    actionLink.textContent = 'Register for this event';
  } else if (s && s.role === ROLE_ADMIN) {
    actionLink.href = 'admindetails.html?id=' + ev.id;
    actionLink.textContent = 'Manage event';
    } else {
    actionLink.href = 'login.html';
    actionLink.textContent = 'Log in to register'; } }

loadGuestDetails();
