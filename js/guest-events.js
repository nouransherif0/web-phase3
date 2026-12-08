// guest-events.js - displays all events from storage on the guest events page


var guestGrid = document.getElementById('guest-events-grid');
var guestCount = document.getElementById('guest-events-count');
var guestEmpty = document.getElementById('guest-events-empty');
function makeCardNode(tag, cls, text){
  var el = document.createElement(tag);
    if (cls) el.className = cls;
    if(text !== undefined) el.textContent = text;
  return el; }

function addCardRow(parent, label, val){
  var p = makeCardNode('p');
  p.appendChild(makeCardNode('strong', '', label + ' '));
  p.appendChild(document.createTextNode(val));
  parent.appendChild(p); }
function buildGuestCard(ev) {
  var cls = getCatClass(ev.category);
  var card = makeCardNode('article', 'event-card');
  var img = makeCardNode('div', 'card-img img-' + cls);
  img.appendChild(makeCardNode('span', 'tag', ev.category));
  card.appendChild(img);

  var body = makeCardNode('div', 'event-card-body');
  body.appendChild(makeCardNode('h3', '', ev.title));
  addCardRow(body, 'Date:', ev.date + (isPastEvent(ev) ? ' (past)' : ''));
  addCardRow(body, 'Location:', ev.location);
  addCardRow(body, 'Category:', ev.category);
  addCardRow(body, 'Seats:', seatsLeft(ev) + ' left of ' + ev.numberOfSeats);

  var link = makeCardNode('a', 'btn btn-small', 'View details');
  link.href = 'guestdetails.html?id=' + ev.id;
  body.appendChild(link);
  card.appendChild(body);
  return card; }

function loadGuestEvents(){
  var events = getAll(TABLES.EVENTS).slice();
  events.sort(function(a, b){
    if (a.date < b.date) return -1;
    if(a.date > b.date) return 1;
   return 0; });
  guestGrid.textContent = '';
  for(var i = 0; i < events.length; i++) {
    guestGrid.appendChild(buildGuestCard(events[i])); }


  guestCount.textContent = events.length + (events.length === 1 ? ' event' : ' events');
  guestEmpty.hidden = events.length !== 0; }

loadGuestEvents();
