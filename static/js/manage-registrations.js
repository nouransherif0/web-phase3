//handles admin accept and reject actions on registrations page using fetch
var requestsBox = document.getElementById('requests');
var messageBox=document.getElementById('form-msg');

function showMessage(type, text) {
  messageBox.className = 'form-msg ' + type;
  messageBox.textContent = text;
  messageBox.scrollIntoView({ block: 'nearest' });
}

function updateCard(card, form, data) {
  var badge = card.querySelector('[data-status]');
  badge.textContent = data.status;
  badge.className = 'badge badge-' + data.status.toLowerCase();

  var sent = card.querySelector('[data-sent]');
  sent.querySelector('span').textContent = data.adminMessage;
  sent.hidden = false;
  form.remove();

  document.querySelectorAll('[data-seats="' + data.eventId + '"]').forEach(function (el) {
    el.textContent = data.seatsLeft;
  });
  document.getElementById('pending-count').textContent = data.pendingCount;
}

if (requestsBox) {
  requestsBox.addEventListener('submit', function (e) {
    e.preventDefault();
    var form = e.target;
    var decision = e.submitter.value;
    var message = form.elements.message.value.trim();

    if (decision === 'Rejected' && message === '') {
      showMessage('error', 'A message is required when rejecting.');
      form.elements.message.focus();
      return;
    }

    var buttons = form.querySelectorAll('button');
    buttons.forEach(function (b) { b.disabled = true; });

    var body = new FormData();
    body.append('decision', decision);
    body.append('message', message);

    fetch(form.dataset.url, {
      method: 'POST',
      headers: { 'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value },
      body: body
    })
      .then(function (response) { return response.json(); })
      .then(function (data) {
        showMessage(data.success ? 'success' : 'error', data.message);
        if (data.success) {
          updateCard(form.closest('.request-card'), form, data);
        } else {
          buttons.forEach(function (b) { b.disabled = false; });
        }
      })
      .catch(function () {
        showMessage('error', 'Request failed. Reload the page and try again.');
        buttons.forEach(function (b) { b.disabled = false; });
      });
  });
}
