// search.js - filters events by id, title, date, location, category, and seats
var searchForm = document.getElementById('search-form');
var resultsBody = document.getElementById('results-body');
var resultsWrap = document.getElementById('results-wrap');
var resultsCount = document.getElementById('results-count');
var resultsEmpty = document.getElementById('results-empty');

function getFilters() {
 return {
    id: document.getElementById('event_id').value.trim(),
    title: document.getElementById('title').value.trim().toLowerCase(),
    date: document.getElementById('date').value,
    location: document.getElementById('location').value.trim().toLowerCase(),
    category: document.getElementById('category').value.toLowerCase(),
    seats: document.getElementById('seats').value.trim() }; }
function matchesFilters(ev,f) {
  if (f.id !== '' && Number(ev.id) !== Number(f.id)) return false;
  if (f.title !== '' && ev.title.toLowerCase().indexOf(f.title) === -1) return false;
  if (f.date !== '' && ev.date !== f.date) return false;
  if (f.location !== '' && ev.location.toLowerCase().indexOf(f.location) === -1) return false;
  if (f.category !== '' && ev.category.toLowerCase() !== f.category) return false;
  if (f.seats !== '' && Number(ev.numberOfSeats) < Number(f.seats)) return false;
  return true; }



function makeTd(val) {
  var td = document.createElement('td');

  if (typeof val === 'string' || typeof val === 'number') {
    td.textContent = val;
  } else {
    td.appendChild(val); }
  return td; }


function showSearchResults(){
  var f = getFilters();
  var list = find(TABLES.EVENTS,function (ev) {
    return matchesFilters(ev,f); });

  resultsBody.textContent = '';
  for(var i = 0; i < list.length; i++){
    var ev=list[i];
    var tr = document.createElement('tr');
    tr.appendChild(makeTd(ev.id));
    tr.appendChild(makeTd(ev.title));
    tr.appendChild(makeTd(ev.date));
    tr.appendChild(makeTd(ev.location));


    var badge = document.createElement('span');
    badge.className = 'badge badge-' + getCatClass(ev.category);
    badge.textContent = ev.category;
    tr.appendChild(makeTd(badge));
   tr.appendChild(makeTd(ev.numberOfSeats));

    var link = document.createElement('a');

    link.className = 'btn btn-small';
    link.href = 'eventdetails.html?id=' + ev.id;
    link.textContent = 'View details';
    tr.appendChild(makeTd(link));

    resultsBody.appendChild(tr); }

  resultsCount.textContent = list.length + (list.length === 1 ? ' event found' : ' events found');
  resultsEmpty.hidden = list.length !== 0;
  resultsWrap.hidden = list.length === 0; }

searchForm.addEventListener('submit', function (e) {
    e.preventDefault();
  showSearchResults(); });

searchForm.addEventListener('input', showSearchResults);
searchForm.addEventListener('change', showSearchResults);
searchForm.addEventListener('reset', function () {
  setTimeout(showSearchResults, 0); });

showSearchResults();
