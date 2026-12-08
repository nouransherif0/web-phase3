// signup.js - handles user registration and validation


var signupForm = document.getElementById('signup-form');
var usernameInput = document.getElementById('username');
var emailInput = document.getElementById('email');
var passwordInput = document.getElementById('password');

var confirmInput = document.getElementById('confirm_password');
var roleSelect = document.getElementById('role');

showInlineErrors(signupForm);

function sameIgnoreCase(a,b) {
   return String(a).trim().toLowerCase() === String(b).trim().toLowerCase(); }
function isUsernameUsed(name) {
 var list = find(TABLES.USERS, function (u){
    return sameIgnoreCase(u.username,name); });
  return list.length > 0; }
function isEmailUsed(email){
   var list=find(TABLES.USERS, function(u){

   return sameIgnoreCase(u.email, email); });
  return list.length > 0; }

function checkUsername(){
  usernameInput.setCustomValidity('');
  if (usernameInput.validity.valid && isUsernameUsed(usernameInput.value)) {
    usernameInput.setCustomValidity('This username is already taken. Choose another one.'); } }

function checkEmail(){
  emailInput.setCustomValidity('');
  if (emailInput.validity.valid && isEmailUsed(emailInput.value)){
    emailInput.setCustomValidity('An account with this email already exists.'); } }

function checkConfirmPassword() {
    if (confirmInput.value !== passwordInput.value) {
    confirmInput.setCustomValidity('Passwords do not match.');
  } else {
    confirmInput.setCustomValidity(''); }
  if (confirmInput.value !== '' || confirmInput.classList.contains('is-invalid')) {
   refreshFieldMessage(confirmInput); } }

usernameInput.addEventListener('input', checkUsername);
emailInput.addEventListener('input', checkEmail);
passwordInput.addEventListener('input', checkConfirmPassword);
confirmInput.addEventListener('input', checkConfirmPassword);


signupForm.addEventListener('submit', function (e) {
  e.preventDefault();

  checkUsername();
    checkEmail();
  checkConfirmPassword();

 if (!signupForm.checkValidity()) {
    signupForm.reportValidity();
     return; }

  var saved = insert(TABLES.USERS, {
    username: usernameInput.value.trim(),
    email: emailInput.value.trim(),
    password: passwordInput.value,
   role: roleSelect.value });

  if (!saved) {
    showFormMessage('error', 'Could not save your account. Please try again.');
    return; }
  window.location.href = 'login.html?registered=1'; });
