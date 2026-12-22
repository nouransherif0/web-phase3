//handles live multi filter search on the search page
(function () {
  var form = document.getElementById('search-form');
  var body = document.getElementById('results-body');
  var wrap=document.getElementById('results-wrap');
  var count = document.getElementById('results-count');
  var empty = document.getElementById('results-empty');
  var errorBox = document.getElementById('search-error-live');
  var clearButton = document.getElementById('clear-filters');
  if (!form || !body || !wrap || !count) return;

  var timer = null;

  function node(tag, className, text) {
    var element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function makeRow(ev) {
    var row = node('tr');
    row.appendChild(node('td', '', String(ev.id)));
    row.appendChild(node('td', '', ev.title));
    row.appendChild(node('td', '', ev.date));
    row.appendChild(node('td', '', ev.location));

    var badgeCell = node('td');
    badgeCell.appendChild(node('span', 'badge badge-' + ev.category.toLowerCase(), ev.category));
    row.appendChild(badgeCell);

    row.appendChild(node('td', '', ev.remainingSeats + ' left of ' + ev.numberOfSeats));

    var action = node('td');
    var link = node('a', 'btn btn-small', 'View details');
    link.href = '/eventdetails/' + ev.id + '/';
    action.appendChild(link);
    row.appendChild(action);
    return row;
  }

  function runSearch() {
    var params = new URLSearchParams(new FormData(form));
    fetch('/api/search-events/?' + params.toString(), {
      credentials: 'same-origin',
      headers: {'Accept': 'application/json'}
    }).then(function (response) {
      if (!response.ok) return response.json().then(function (data) {
        throw new Error(data.error || 'Unable to search events.');
      });
      return response.json();
    }).then(function (data) {
      errorBox.hidden = true;
      body.textContent = '';
      data.events.forEach(function (ev) { body.appendChild(makeRow(ev)); });
      count.textContent = data.count + (data.count === 1 ? ' event found' : ' events found');
      empty.hidden = data.count !== 0;
      wrap.hidden = data.count === 0;
    }).catch(function (error) {
      errorBox.textContent = error.message;
      errorBox.hidden = false;
    });
  }

  function scheduleSearch() {
    window.clearTimeout(timer);
    timer = window.setTimeout(runSearch, 150);
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    runSearch();
  });
  form.addEventListener('input', scheduleSearch);
  form.addEventListener('change', scheduleSearch);

  if (clearButton) {
    clearButton.addEventListener('click', function () {
      window.setTimeout(runSearch, 0);
    });
  }
})();
