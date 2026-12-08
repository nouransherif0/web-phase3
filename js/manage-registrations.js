// manage-registrations.js - lets admin accept or reject pending registrations


var DEFAULT_ACCEPT_MSG = 'Your registration was accepted';
var requestsBox = document.getElementById('requests');
var emptyState = document.getElementById('empty-state');
var countBox = document.getElementById('result-count');
function makeNode(tag, cls, text) {
  var el = document.createElement(tag);
  if (cls) el.className = cls;
   if (text !== undefined) el.textContent = text;
  return el; }


function makeBadge(status){
  return makeNode('span', 'badge badge-' + String(status).toLowerCase(), status); }

function getAcceptedSeats(eventId) {
  var list = find(TABLES.REGISTRATIONS, function (reg){
    return Number(reg.eventId) === Number(eventId) && reg.status === 'Accepted'; });
  return list.length; }

function handleDecision(regId,decision,rawMsg) {
  if(!isAdmin()) {
    return { ok: false, text: 'Only an administrator can decide on registrations.' }; }

  var reg = getById(TABLES.REGISTRATIONS,regId);
  if (!reg){
    return { ok: false, text: 'This registration no longer exists.' }; }

  if (reg.status !== 'Pending') {
    return { ok: false, text: 'This registration was already ' + reg.status.toLowerCase() + '.' }; }
  var msg = String(rawMsg || '').trim();
  if (decision === 'Rejected' && msg === '') {
    return { ok: false, text: 'A message is required when rejecting.' }; }

  if (decision === 'Accepted') {
   var ev = getById(TABLES.EVENTS,reg.eventId);
    if(!ev){
      return { ok: false, text: 'This event no longer exists, so it cannot be accepted.' }; }
   var taken=getAcceptedSeats(ev.id);
    var total = Number(ev.numberOfSeats);

    if (taken >= total) {
       return {
        ok: false,
        text: 'Cannot accept: "' + ev.title + '" is full (' + taken + ' of ' + total + ' seats taken). You can reject this request instead.' }; }

    if (msg === '') {
      msg=DEFAULT_ACCEPT_MSG; } }


  var saved=update(TABLES.REGISTRATIONS,reg.id,{ status: decision,message: msg });
  if(!saved) {
    return { ok: false, text: 'Something went wrong while saving. Please try again.' }; }
  return { ok: true, text: 'Registration ' + decision.toLowerCase() + '.' }; }

function makeDecisionForm(reg) {
  var form = makeNode('form');
  form.setAttribute('novalidate', '');
  form.setAttribute('data-id', reg.id);

  var group = makeNode('div', 'form-group');
  var lbl = makeNode('label', '', 'Message to user (required when rejecting)');
  lbl.setAttribute('for', 'msg-' + reg.id);

  var textarea = makeNode('textarea');
  textarea.id = 'msg-' + reg.id;
  textarea.name = 'message';
  textarea.rows = 2;
  textarea.maxLength=200;
  textarea.placeholder = 'Optional when accepting. Explain the reason when rejecting.';


  group.appendChild(lbl);
  group.appendChild(textarea);
  form.appendChild(group);


  var actions = makeNode('div', 'form-actions');

  var acceptBtn = makeNode('button', 'btn btn-success', 'Accept');
  acceptBtn.type = 'button';
  acceptBtn.setAttribute('data-decision', 'Accepted');
  var rejectBtn = makeNode('button', 'btn btn-danger', 'Reject');
  rejectBtn.type = 'button';
  rejectBtn.setAttribute('data-decision', 'Rejected');

  actions.appendChild(acceptBtn);
  actions.appendChild(rejectBtn);
  form.appendChild(actions);

  showInlineErrors(form);
  textarea.addEventListener('input', function () {
    textarea.setCustomValidity(''); });
  return form; }

function makeRequestCard(reg){
  var user = getById(TABLES.USERS, reg.userId);
   var ev = getById(TABLES.EVENTS, reg.eventId);
  var username = user ? user.username : 'Deleted user';
  var eventTitle = ev ? ev.title : 'Deleted event';



  var card = makeNode('article', 'request-card');
  var info = makeNode('div', 'request-info');

  info.appendChild(makeNode('h3', '', username + ' wants to join: ' + eventTitle));
  var meta = makeNode('p', 'meta');
  var seatsText = ev ? ' | Seats: ' + getAcceptedSeats(ev.id) + ' of ' + ev.numberOfSeats + ' taken' : '';
  meta.appendChild(document.createTextNode('Received: ' + (reg.registerDate || '-') + seatsText + ' | Status: '));
  meta.appendChild(makeBadge(reg.status));
   info.appendChild(meta);

  if (reg.status !== 'Pending') {
    var sent = makeNode('p');

    sent.appendChild(makeNode('strong', '', 'Message sent: '));
    sent.appendChild(document.createTextNode(reg.message || '-'));
    info.appendChild(sent); }
 card.appendChild(info);

  if (reg.status === 'Pending') {
    card.appendChild(makeDecisionForm(reg)); }
  return card; }

function loadRequests() {
 var all = getAll(TABLES.REGISTRATIONS).slice();

  all.sort(function (a, b){
    var aPend = a.status === 'Pending' ? 0 : 1;
    var bPend = b.status === 'Pending' ? 0 : 1;
    if (aPend !== bPend) return aPend - bPend;
    return Number(b.id) - Number(a.id); });

  requestsBox.textContent = '';

  if(all.length === 0) {
    emptyState.hidden = false;
    countBox.textContent = '';
    return; }

    emptyState.hidden = true;
  var pendingCount = 0;
  for (var i = 0; i < all.length; i++){
    if (all[i].status === 'Pending') pendingCount++; }
  countBox.textContent = all.length + ' registration(s): ' + pendingCount + ' pending, ' + (all.length - pendingCount) + ' decided.';

    for (var j=0; j < all.length; j++) {
    requestsBox.appendChild(makeRequestCard(all[j])); } }


requestsBox.addEventListener('click', function (e) {
  var btn = e.target.closest('button[data-decision]');

  if(!btn) return;

  var form = btn.closest('form');
  var textarea = form.querySelector('textarea');
  var decision = btn.getAttribute('data-decision');

  textarea.required = decision === 'Rejected';
  textarea.setCustomValidity('');
  if (decision === 'Rejected' && textarea.value.trim() === '') {
    textarea.setCustomValidity('A message is required when rejecting.'); }

  if(!form.checkValidity()) {
    hideFormMessage();
   return; }

  refreshFieldMessage(textarea);


  var res = handleDecision(form.getAttribute('data-id'), decision, textarea.value);
  loadRequests();
  showFormMessage(res.ok ? 'success' : 'error', res.text);
  window.scrollTo(0, 0); });
loadRequests();
