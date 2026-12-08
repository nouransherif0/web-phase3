// event-utils.js - shared helper functions for events and registrations

function todayStr() {
  var d = new Date();
  var month = String(d.getMonth() + 1).padStart(2, '0');

  var day = String(d.getDate()).padStart(2, '0');
  return d.getFullYear() + '-' + month + '-' + day; }

function isPastEvent(ev) {
  return ev.date < todayStr(); }

// only accepted registrations take a seat
function countAccepted(eventId){
  var list = find(TABLES.REGISTRATIONS, function (reg) {
    return Number(reg.eventId) === Number(eventId) && reg.status === 'Accepted'; });
  return list.length; }

function seatsLeft(ev){
 var left=Number(ev.numberOfSeats) - countAccepted(ev.id);

  return left > 0 ? left : 0; }
function getUserRegistration(userId,eventId) {
  var list = find(TABLES.REGISTRATIONS, function (reg) {

    return Number(reg.userId) === Number(userId) && Number(reg.eventId) === Number(eventId); });
  return list.length > 0 ? list[0] : null; }

function canUserRegister(eventId){
  var s = getSession();
   var ev = getById(TABLES.EVENTS, eventId);
  if (!ev) {
    return { canRegister: false, reason: 'This event does not exist or was deleted.', event: null }; }
 if (!s || s.role !== ROLE_USER){
    return { canRegister: false, reason: 'Only signed-in users can register for events.', event: ev }; }
  if (isPastEvent(ev)) {
    return { canRegister: false, reason: 'Registration is closed: this event date has already passed.', event: ev }; }

  var existing = getUserRegistration(s.id, ev.id);
  if(existing) {
    return {
      canRegister: false,
      reason: 'You have already registered for this event (status: ' + existing.status + ').',
      event: ev }; }


  if(seatsLeft(ev) <= 0) {
    return { canRegister: false, reason: 'Registration is closed: this event is full.', event: ev }; }
  return { canRegister: true, reason: '', event: ev }; }


function submitRegistration(eventId,extra) {
  var state = canUserRegister(eventId);
  if(!state.canRegister) {
    return { ok: false, message: state.reason }; }

   var s = getSession();
  var newReg={
    userId:s.id,
    eventId:state.event.id,
    registerDate: todayStr(),    status: 'Pending',
    message: '' };


  if(extra){
    if (extra.fullName) newReg.fullName = extra.fullName;
    if(extra.phone) newReg.phone = extra.phone;
    if (extra.reason) newReg.reason = extra.reason; }
  var saved = insert(TABLES.REGISTRATIONS,newReg);
  if (!saved) {
    return { ok: false, message: 'Could not save your registration. Please try again.' }; }
  return { ok: true, message: "Registration submitted. It is now pending the administrator's decision." }; }

function getCatClass(category) {
  var key = String(category).toLowerCase();
  if (key === 'conference' || key === 'workshop' || key === 'meetup') {
   return key; }
  return 'conference'; }

