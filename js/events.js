// events.js - displays all events for logged in users
var eventsGrid = document.getElementById('events-grid');
var eventsCount = document.getElementById('events-count');
var eventsEmpty = document.getElementById('events-empty');



function makeNode(tag,cls,text) {
  var el=document.createElement(tag);
  if (cls) el.className=cls;
  if (text !== undefined) el.textContent=text;
    return el; }
function addLine(parent,label,val) {
  var p = makeNode('p');
  p.appendChild(makeNode('strong', '', label + ' '));
 p.appendChild(document.createTextNode(val));
  parent.appendChild(p); }
function buildCard(ev) {
  var cls = getCatClass(ev.category);

  var card = makeNode('article', 'event-card');

  var img = makeNode('div', 'card-img img-' + cls);
  img.appendChild(makeNode('span', 'tag', ev.category));
  card.appendChild(img);

  var body = makeNode('div', 'event-card-body');
  body.appendChild(makeNode('h3', '', ev.title));
  addLine(body, 'Date:', ev.date + (isPastEvent(ev) ? ' (past)' : ''));
  addLine(body, 'Location:', ev.location);
  addLine(body, 'Category:', ev.category);
  addLine(body, 'Seats:', seatsLeft(ev) + ' left of ' + ev.numberOfSeats);


  var link = makeNode('a', 'btn btn-small', 'View details');
  link.href = 'eventdetails.html?id=' + ev.id;
  body.appendChild(link);

  card.appendChild(body);
  return card; }

function loadEvents(){
  var events = getAll(TABLES.EVENTS).slice();
  events.sort(function (a,b){
     if (a.date < b.date) return -1;
    if (a.date > b.date) return 1;
    return 0; });
  eventsGrid.textContent = '';
   for (var i = 0; i < events.length; i++) {
    eventsGrid.appendChild(buildCard(events[i])); }
  eventsCount.textContent = events.length + (events.length === 1 ? ' event' : ' events');
  eventsEmpty.hidden = events.length !== 0; }

loadEvents();
