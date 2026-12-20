// AJAX #2 live title/category filtering on the logged-in events page
(function () {
  var titleInput = document.getElementById('live-title');
  var categoryInput = document.getElementById('live-category');
  var grid = document.getElementById('events-grid');
  var count = document.getElementById('events-count');
  var empty = document.getElementById('live-events-empty');
  var errorBox = document.getElementById('events-search-error');
  if (!titleInput || !categoryInput || !grid || !count) return;

  var timer = null;

  function node(tag, className, text) {
    var element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function buildCard(ev) {
    var card = node('article', 'event-card');
    var image = node('div', 'card-img img-' + ev.category.toLowerCase());
    image.appendChild(node('span', 'tag', ev.category));
    card.appendChild(image);

    var body = node('div', 'event-card-body');
    body.appendChild(node('h3', '', ev.title));
    body.appendChild(node('p', '', 'Date: ' + ev.date));
    body.appendChild(node('p', '', 'Location: ' + ev.location));
    body.appendChild(node('p', '', 'Category: ' + ev.category));
    body.appendChild(node('p', '', 'Seats: ' + ev.remainingSeats + ' left of ' + ev.numberOfSeats));
    var link = node('a', 'btn btn-small', 'View details');
    link.href = '/eventdetails/' + ev.id + '/';
    body.appendChild(link);
    card.appendChild(body);
    return card;
  }

  function runSearch() {
    var params = new URLSearchParams();
    params.set('title', titleInput.value.trim());
    params.set('category', categoryInput.value);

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
      grid.textContent = '';
      data.events.forEach(function (ev) { grid.appendChild(buildCard(ev)); });
      count.textContent = data.count + (data.count === 1 ? ' event' : ' events');
      empty.hidden = data.count !== 0;
      grid.hidden = data.count === 0;
    }).catch(function (error) {
      errorBox.textContent = error.message;
      errorBox.hidden = false;
    });
  }

  function scheduleSearch() {
    window.clearTimeout(timer);
    timer = window.setTimeout(runSearch, 150);
  }

  titleInput.addEventListener('input', scheduleSearch);
  categoryInput.addEventListener('change', scheduleSearch);
})();
