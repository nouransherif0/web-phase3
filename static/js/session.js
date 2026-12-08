// session.js - manages logged in user in sessionstorage
var SESSION_KEY = 'eventhub_session';
var ROLE_USER = 'user';
var ROLE_ADMIN = 'admin';
function saveSession(user) {
  var data = { id:user.id,username:user.username,role:user.role };
 try {
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(data));
    return true;
  } catch (err){
    return false; } }

function clearSession() {
  try {
    sessionStorage.removeItem(SESSION_KEY);
  } catch (err) {
    // ignore
  } }
function getSession() {
  var data = null;
  try {
     data = JSON.parse(sessionStorage.getItem(SESSION_KEY));
  } catch (err){
    data = null; }

  if (!data || typeof data !== 'object' || data.id === undefined) {
     return null; }

  // make sure user still exists in localstorage
 var acc=getById(TABLES.USERS, data.id);
 if(!acc){
    clearSession();
    return null; }
  return { id: acc.id,username: acc.username,role: acc.role }; }

function isAdmin(){
   var s = getSession();
  return s !== null && s.role === ROLE_ADMIN; }


function isUser(){
  var s = getSession();
  return s !== null && s.role === ROLE_USER; }

function homePageFor(role) {
  if(role === ROLE_ADMIN) {
    return 'adminevents.html'; }
  return 'events.html'; }
