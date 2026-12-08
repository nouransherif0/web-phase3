// register.js - handles submitting a registration for an event

var registerForm = document.getElementById('register-form');

var registerInfo = document.getElementById('register-info');
var registerSubmit = document.getElementById('register-submit');
var cancelLink = document.getElementById('cancel-link');

var params = new URLSearchParams(window.location.search);

var regEventId = params.get('id');

showInlineErrors(registerForm);

if (regEventId !== null) {
  cancelLink.href = 'eventdetails.html?id=' + regEventId; }

function showEventBox(ev) {
  registerInfo.textContent = '';
  var title = document.createElement('strong');
  title.textContent = 'Selected: ' + ev.title;
  registerInfo.appendChild(title);
  registerInfo.appendChild(document.createElement('br'));
  registerInfo.appendChild(document.createTextNode(
    ev.date + ' | ' + ev.location + ' | ' + ev.category + ' | ' +
    seatsLeft(ev) + ' of ' + ev.numberOfSeats + ' seats left'
  )); }


function disableForm(msg) {
  showFormMessage('error', msg);
  registerSubmit.disabled = true;
  var fields = registerForm.elements;
  for(var i = 0; i < fields.length; i++) {
    fields[i].disabled = true; } }
var check = canUserRegister(regEventId);

if (!check.event) {
  registerInfo.hidden = true;
  disableForm(check.reason);
} else {
  showEventBox(check.event);
   if(!check.canRegister) {
    disableForm(check.reason); } }
registerForm.addEventListener('submit', function (e) {
  e.preventDefault();
  hideFormMessage();

    var res = submitRegistration(regEventId, {

    fullName: document.getElementById('fullname').value.trim(),
    phone: document.getElementById('phone').value.trim(),
    reason: document.getElementById('reason').value.trim() });


  if (!res.ok){
     disableForm(res.message);
    return; }
  showFormMessage('success', res.message);
   registerSubmit.disabled = true;
   setTimeout(function (){
    window.location.href = 'myevents.html';
  }, 1200); });
