// home.js - fills index.html, userhome.html, and adminhome.html from storage

function getTodayStr(){
  var d = new Date();
  var m = String(d.getMonth() + 1).padStart(2, '0');
  var day = String(d.getDate()).padStart(2, '0');
  return d.getFullYear() + '-' + m + '-' + day; }

function formatDateText(dateStr) {
  var parts = String(dateStr).split('-');
   var d=new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));

  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }); }


function getSeatsLeft(ev) {
 var accepted = find(TABLES.REGISTRATIONS,function (r) {
    return Number(r.eventId) === Number(ev.id) && r.status === 'Accepted';
  }).length;
  var left = Number(ev.numberOfSeats) - accepted;
  return left > 0 ? left : 0; }

function getUpcomingEvents() {
  var today=getTodayStr();
   var all=getAll(TABLES.EVENTS);
  var list = [];
  for(var i=0; i < all.length; i++) {
   if (all[i].date >= today) {
      list.push(all[i]); } }
  list.sort(function(a, b) {
    if (a.date < b.date) return -1;
    if(a.date > b.date) return 1;
    return 0; });
 return list; }

function createEl(tag, cls, text) {
  var el = document.createElement(tag);
  if(cls) el.className = cls;
  if (text !== undefined) el.textContent=text;
   return el; }

function addCardLine(parent, label, val) {
  var p = createEl('p');

  p.appendChild(createEl('strong', '', label + ' '));
  p.appendChild(document.createTextNode(val));
  parent.appendChild(p); }
function makeHomeCard(ev, role) {
  var card = createEl('article', 'event-card');
  var cat = String(ev.category).toLowerCase();
  if (cat !== 'conference' && cat !== 'workshop' && cat !== 'meetup') {
    cat = 'conference'; }

  var img = createEl('div', 'card-img img-' + cat);
  img.appendChild(createEl('span', 'tag', ev.category));
  card.appendChild(img);

  var body = createEl('div', 'event-card-body');
  body.appendChild(createEl('h3', '', ev.title));
  addCardLine(body, 'Date:', formatDateText(ev.date));
  addCardLine(body, 'Location:', ev.location);
  addCardLine(body, 'Seats left:', getSeatsLeft(ev) + ' of ' + ev.numberOfSeats);
  var btn = createEl('a', 'btn btn-small');
  if (role === 'user') {
    btn.textContent = 'View details';
    btn.href = 'eventdetails.html?id=' + ev.id;
 } else {
    btn.textContent = 'Log in to register';
    btn.href = 'login.html'; }
  body.appendChild(btn);
  card.appendChild(body);
    return card; }

function makeArchBox(num,bigText,smallText,title,info){
  var arch = createEl('div', 'arch arch-' + num);
  arch.appendChild(createEl('span', 'big', bigText));
  arch.appendChild(createEl('span', 'small-text', smallText));

  var cardClass = num === 1 ? 'float-gold' : 'float-mint';
  var box = createEl('div', 'float-card ' + cardClass);
  box.appendChild(createEl('strong', '', title));
  box.appendChild(document.createTextNode(info));
    arch.appendChild(box);
  return arch; }
function fillHero(role, s, upcoming) {
  var tag = document.getElementById('hero-tag');
  var title = document.getElementById('hero-title');
  var sub = document.getElementById('hero-sub');
    if (tag) {
    tag.textContent = upcoming.length > 0
      ? 'Next event on ' + formatDateText(upcoming[0].date)
      : 'No upcoming events yet'; }
  if (role === 'user' && s) {
    if (title) title.textContent = 'Welcome back, ' + s.username;
    if (sub) sub.textContent = 'Find an event, register for it, and check whether the organizer accepted your request.';
  } else if (role === 'admin' && s) {
    if (title) title.textContent = 'Welcome back, ' + s.username;
    if (sub) sub.textContent = 'Add events, edit them, and review registration requests from users.'; }

  var actionsBox = document.getElementById('hero-actions');
    if (actionsBox){
    actionsBox.textContent = '';
   var btns = [];
    if (role === 'guest') {
      btns = [['Create an account', 'signup.html', 'btn'], ['Log in', 'login.html', 'btn btn-outline']];
    } else if (role === 'user') {
      btns = [['Browse events', 'events.html', 'btn'], ['My registrations', 'myevents.html', 'btn btn-outline']];
   } else {
      btns = [['Add new event', 'addevent.html', 'btn'], ['Review registrations', 'registrations.html', 'btn btn-outline']]; }
    for(var i = 0; i < btns.length; i++){
      var a = createEl('a', btns[i][2], btns[i][0]);
      a.href = btns[i][1];
      actionsBox.appendChild(a); } }


  var shapes = document.getElementById('hero-shapes');
  if (shapes) {
    shapes.textContent = '';
    if (role === 'admin' && s) {
     var myCount=find(TABLES.EVENTS, function(ev) { return Number(ev.createdBy) === Number(s.id); }).length;
      var pendingCount = find(TABLES.REGISTRATIONS, function (r) { return r.status === 'Pending'; }).length;
      shapes.appendChild(makeArchBox(1, String(myCount), 'EVENTS', 'Events', 'created by you'));
      shapes.appendChild(makeArchBox(2, String(pendingCount), 'PENDING', 'Requests', 'waiting for you'));
    } else if (upcoming.length === 0) {
      shapes.hidden = true;
    } else {
      shapes.hidden=false;
      var max = upcoming.length < 2 ? upcoming.length : 2;
      for(var j = 0; j < max; j++){
        var parts = String(upcoming[j].date).split('-');
        var d = new Date(Number(parts[0]),Number(parts[1]) - 1,Number(parts[2]));
        var mon = d.toLocaleDateString('en-GB', { month: 'short' }).toUpperCase();
        shapes.appendChild(makeArchBox(j + 1, String(d.getDate()), mon, upcoming[j].title, getSeatsLeft(upcoming[j]) + ' seats left')); } } } }

function fillFeatured(role, upcoming) {
  var grid = document.getElementById('featured-events');
  if(!grid) return;
  grid.textContent = '';
  if (upcoming.length === 0){
    var empty = createEl('div', 'empty-state');
    empty.appendChild(createEl('h3', '', 'No upcoming events yet'));
    var msg = role === 'admin'

      ? 'Create the first event and it will appear here.'
      : 'Events will appear here as soon as an organizer publishes them.';
    empty.appendChild(createEl('p', '', msg));
    grid.classList.remove('card-grid');
    grid.appendChild(empty);
  } else {
    grid.classList.add('card-grid');
    var limit = upcoming.length < 3 ? upcoming.length : 3;
     for (var i=0; i < limit; i++){
      grid.appendChild(makeHomeCard(upcoming[i], role)); } }

  var seeAll = document.getElementById('see-all');
  if (seeAll) {
    if (role === 'user') {
      seeAll.href = 'events.html';
      seeAll.textContent = 'See all events';
    } else {
      seeAll.href = 'login.html';
      seeAll.textContent = 'Log in to see all events'; } } }
function initHomePage() {
  var s=getSession();
  var role = s ? s.role : 'guest';
  var upcoming=getUpcomingEvents();


  fillHero(role, s, upcoming);
  if (role !== 'admin') {
    fillFeatured(role, upcoming); }


  var cta = document.getElementById('guest-cta');
  if(cta && s){
    cta.remove(); } }
initHomePage();
