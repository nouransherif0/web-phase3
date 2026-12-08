// my-registrations.js - lists the logged in user's registrations

var tbody = document.getElementById('registrations-body');
var tableWrap = document.getElementById('table-wrap');
var emptyState = document.getElementById('empty-state');
var countBox = document.getElementById('result-count');
function makeCell(text) {
  var td = document.createElement('td');
   td.textContent = text;
  return td; }

function makeBadge(status) {
  var span = document.createElement('span');
  span.className = 'badge badge-' + String(status).toLowerCase();
  span.textContent=status;
   return span; }

function getStatusMessage(reg){
  var msg = String(reg.message || '').trim();
  if(msg) return msg;
  if (reg.status === 'Pending') return 'Waiting for the organizer to decide.';
  if (reg.status === 'Accepted') return 'Your registration was accepted';
  return 'No message was provided.'; }
function loadMyRegistrations(){
  var s = getSession();
  if(!s) return;

  var mine = find(TABLES.REGISTRATIONS,function (reg) {
    return Number(reg.userId) === Number(s.id); });
  mine.sort(function (a,b){
    return Number(b.id) - Number(a.id); });

  tbody.textContent = '';
  if(mine.length === 0) {
    tableWrap.hidden=true;
    emptyState.hidden = false;
    countBox.textContent = '';
      return; }

  tableWrap.hidden = false;
  emptyState.hidden=true;
  countBox.textContent = mine.length === 1 ? 'You have 1 registration.' : 'You have ' + mine.length + ' registrations.';

  for (var i=0; i < mine.length; i++){
    var reg = mine[i];
    var ev = getById(TABLES.EVENTS, reg.eventId);
    var row = document.createElement('tr');

    if (ev){
      var titleCell = document.createElement('td');
      var link = document.createElement('a');
      link.href = 'eventdetails.html?id=' + ev.id;
      link.textContent = ev.title;
      titleCell.appendChild(link);
      row.appendChild(titleCell);
      row.appendChild(makeCell(ev.date));
      row.appendChild(makeCell(ev.location));
    } else {
      row.appendChild(makeCell('Event no longer available'));
      row.appendChild(makeCell('-'));
      row.appendChild(makeCell('-')); }

    row.appendChild(makeCell(reg.registerDate || '-'));

    var statusCell = document.createElement('td');
    statusCell.appendChild(makeBadge(reg.status));
    row.appendChild(statusCell);
    row.appendChild(makeCell(getStatusMessage(reg)));
    tbody.appendChild(row); } }

loadMyRegistrations();
