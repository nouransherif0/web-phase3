// form-ui.js - shows validation errors under form inputs
function getLabelText(field) {
  if (!field.id) return 'This field';
  var lbl = document.querySelector('label[for="' + field.id + '"]');

  if (!lbl) return 'This field';
  return lbl.textContent.replace('*', '').trim(); }
function getErrMsg(field){
  var v = field.validity;
  if(v.customError) return field.validationMessage;

  if (v.valueMissing) {
    if (field.tagName === 'SELECT') {
      return 'Choose an option for ' + getLabelText(field).toLowerCase() + '.'; }
    return getLabelText(field) + ' is required.'; }
  if (v.typeMismatch) return 'Enter a valid email address, like name@example.com.';
  if (v.patternMismatch) return field.title || 'Invalid format.';
  if (v.tooShort) return getLabelText(field) + ' must be at least ' + field.minLength + ' characters.';
  if (v.tooLong) return getLabelText(field) + ' must be at most ' + field.maxLength + ' characters.';
  return field.validationMessage; }


function getErrorBox(field) {
  var group = field.closest('.form-group') || field.parentNode;
  var box = group.querySelector('.field-error');

  if(!box){
    box = document.createElement('small');
    box.className = 'field-error';
    box.id = (field.id || field.name) + '-error';
   group.appendChild(box); }
 return box; }
function refreshFieldMessage(field) {
    var box=getErrorBox(field);
  if(field.validity.valid){
    box.textContent = '';
    field.classList.remove('is-invalid');
   } else {
      box.textContent=getErrMsg(field);
    field.classList.add('is-invalid'); } }

function showInlineErrors(form){
  form.addEventListener('invalid', function (e) {
    e.preventDefault();
   refreshFieldMessage(e.target);
  }, true);

  form.addEventListener('input', function (e) {
    if (e.target.classList.contains('is-invalid')) {
      refreshFieldMessage(e.target); } });
  form.addEventListener('change', function (e) {
    if (e.target.classList.contains('is-invalid')) {
      refreshFieldMessage(e.target); } });
  form.addEventListener('reset', function () {
    var invalids = form.querySelectorAll('.is-invalid');
    for (var i=0; i < invalids.length; i++){
      invalids[i].classList.remove('is-invalid');
      invalids[i].setCustomValidity(''); }
    var boxes = form.querySelectorAll('.field-error');
     for(var j=0; j < boxes.length; j++){
      boxes[j].textContent = ''; } }); }

function showFormMessage(kind, text) {
  var box = document.getElementById('form-msg');
  if (!box) return;
  box.className = 'form-msg ' + kind;
  box.textContent = text; }
function hideFormMessage() {
  var box = document.getElementById('form-msg');
  if(box){
    box.className = 'form-msg';
    box.textContent = ''; } }
