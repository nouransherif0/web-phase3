// login.js - checks username and password against saved users

var loginForm = document.getElementById('login-form');
var userField = document.getElementById('username');
var passField = document.getElementById('password');

showInlineErrors(loginForm);
function checkUrlNotice(){
    var params=new URLSearchParams(window.location.search);
  if (params.get('registered') === '1') {
    showFormMessage('success', 'Account created. Log in to continue.');
  } else if (params.get('loggedout') === '1') {
    showFormMessage('success', 'You have been logged out.'); } }
checkUrlNotice();

function findUser(username, password) {
  var target = username.trim().toLowerCase();
  var found = find(TABLES.USERS, function(u) {
    return String(u.username).toLowerCase() === target && u.password === password; });
  if(found.length > 0) {
    return found[0]; }
 return null; }
loginForm.addEventListener('submit', function (e) {
  e.preventDefault();
 hideFormMessage();

  var user=findUser(userField.value, passField.value);
  if(!user) {
    showFormMessage('error', 'Invalid username or password');
    passField.value = '';
    passField.focus();
   return; }

  saveSession(user);
  window.location.href=homePageFor(user.role); });
