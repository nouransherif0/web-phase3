// navbar.js - builds navbar and footer based on logged in role

var NAV_LINKS = {

  guest: [
    { label: 'Home', href: 'index.html' },
    { label: 'Login', href: 'login.html', style: 'outline' },
    { label: 'Sign up', href: 'signup.html', style: 'fill' }
  ],  user: [
    { label: 'Home', href: 'userhome.html' },
    { label: 'Events', href: 'events.html' },
    { label: 'My Registrations', href: 'myevents.html' }
  ],
   admin:[
    { label: 'Home', href: 'adminhome.html' },
    { label: 'Events', href: 'adminevents.html' },
    { label: 'Add Event', href: 'addevent.html' },
    { label: 'Registrations', href: 'registrations.html' }
   ] };
var ALSO_ACTIVE = {
  'eventdetails.html': 'events.html',
  'register.html': 'events.html',
  'search.html': 'events.html',
  'admindetails.html': 'adminevents.html',
  'editevent.html': 'adminevents.html',
  'deleteevent.html': 'adminevents.html' };
function makeEl(tag, cls, text){
  var el = document.createElement(tag);
  if(cls) el.className = cls;
  if (text !== undefined) el.textContent=text;
  return el; }
function getPageName() {
  var name = window.location.pathname.split('/').pop();
  if (name === '') return 'index.html';
 return name; }
function buildNavbar() {
  var header = document.getElementById('site-navbar');
    if(!header) return;

  var s = getSession();
  var role = s ? s.role : 'guest';
  var page=getPageName();
  var activePage = ALSO_ACTIVE[page] || page;


  header.textContent = '';
  var inner = makeEl('div', 'inner');
  var brand = makeEl('a', 'brand');
   brand.href=NAV_LINKS[role][0].href;
  var logo = makeEl('img', 'logo-img');
  logo.src = 'images/logo-cropped.png';
  logo.alt = '';
  brand.appendChild(logo);
  brand.appendChild(makeEl('span', 'brand-name', 'EventHub'));
  inner.appendChild(brand);

  var toggle = makeEl('button', 'nav-toggle', 'Menu');
  toggle.type = 'button';
  inner.appendChild(toggle);

  var nav = makeEl('nav');
  var list = makeEl('ul');
  list.id = 'site-nav-list';

  var links = NAV_LINKS[role];

   for (var i=0; i < links.length; i++){
    var link = links[i];
    var li = makeEl('li');
    var a = makeEl('a', '', link.label);

    a.href=link.href;
    if(link.style) {
      a.className = 'nav-btn nav-' + link.style; }
   if (link.href === activePage) {
      a.classList.add('active'); }

   li.appendChild(a);
    list.appendChild(li); }


  if (s) {
    var who = makeEl('li', 'nav-user');

    var roleText = role === 'admin' ? 'Administrator' : 'User';
    who.appendChild(makeEl('span', 'role-tag role-' + role, roleText));
    who.appendChild(makeEl('span', 'nav-username', s.username));
    list.appendChild(who);

    var outLi = makeEl('li');
    var logoutBtn = makeEl('button', 'nav-btn nav-outline nav-logout', 'Logout');

    logoutBtn.type = 'button';
    logoutBtn.addEventListener('click', logoutAndRedirect);
   outLi.appendChild(logoutBtn);
    list.appendChild(outLi); }

  nav.appendChild(list);
  inner.appendChild(nav);
  header.appendChild(inner);


  toggle.addEventListener('click', function () {
    header.classList.toggle('nav-open'); }); }


function logoutAndRedirect(){
 clearSession();
  window.location.href = 'login.html?loggedout=1'; }

function buildFooter() {
  var footer = document.getElementById('site-footer');
  if(!footer) return;

  footer.textContent = '';
  var content = makeEl('div', 'container footer-content');

  var brand = makeEl('div', 'footer-brand');
  var logo = makeEl('img', 'logo-img');
  logo.src = 'images/logo-cropped.png';
  logo.alt = '';
  brand.appendChild(logo);
  brand.appendChild(makeEl('span', '', 'EventHub'));
  content.appendChild(brand);

  var linksDiv = makeEl('div', 'footer-links');
  var mail = makeEl('a', '', 'eventhub@gmail.com');

  mail.href = 'mailto:eventhub@gmail.com';
  linksDiv.appendChild(mail);
  var footerNames = ['Contact Us', 'Privacy Policy', 'Terms of Service'];
    for (var i=0; i < footerNames.length; i++) {
    var a = makeEl('a', '', footerNames[i]);

    a.href = '#';
    linksDiv.appendChild(a); }

  content.appendChild(linksDiv);
  footer.appendChild(content); }
buildNavbar();
buildFooter();
