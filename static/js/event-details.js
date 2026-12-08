// event-details.js - displays full details for one event
var detailsBox = document.getElementById('details-box');
var detailsMissing = document.getElementById('details-missing');
var registerBtn = document.getElementById('register-btn');
var registerReason = document.getElementById('register-reason');
var params = new URLSearchParams(window.location.search);
var eventId = params.get('id');

function setText(id,val){
   document.getElementById(id).textContent = val; }
function loadDetails() {
  var ev=eventId === null ? null : getById(TABLES.EVENTS,eventId);

  if(!ev){
    detailsBox.hidden=true;
   detailsMissing.hidden = false;
    return; }
  detailsMissing.hidden = true;
  detailsBox.hidden=false;

  var cls = getCatClass(ev.category);

  var img = document.getElementById('details-img');
  img.className = 'details-img img-' + cls;
  var badge = document.getElementById('details-badge');
  badge.className = 'badge badge-' + cls;
  badge.textContent = ev.category;

  setText('details-title', ev.title);
  setText('details-id', ev.id);
  setText('details-date', ev.date);
  setText('details-location', ev.location);
  setText('details-category', ev.category);
  setText('details-seats', ev.numberOfSeats);
  setText('details-remaining', seatsLeft(ev));
  setText('details-description', ev.description);

  var state = canUserRegister(ev.id);
  registerBtn.disabled = !state.canRegister;
  registerReason.textContent=state.reason;
  registerReason.hidden = state.canRegister; }
registerBtn.addEventListener('click', function () {
  var state = canUserRegister(eventId);
  if (!state.canRegister){
     loadDetails();
      return; }
  window.location.href = 'register.html?id=' + eventId; });
loadDetails();
