// signup.js AJAX- handles user registration and validation

(function () {
  var input = document.getElementById('username');
  var status = document.getElementById('username-status');
  if (!input || !status) return;

  var url = input.getAttribute('data-check-url');
  var timer = null;          // debounce timer
  var controller = null;     // lets us cancel an older request
  var lastRequest = 0;       // ignores answers that arrive late

  function show(text, kind) {
    status.textContent = text;
    status.className = kind ? 'field-' + kind : 'field-error';
    if (kind === 'ok' || kind === 'checking' || !text) {
      input.classList.remove('is-invalid');
    } else {
      input.classList.add('is-invalid');
    }
  }

  function check() {
    var name = input.value.trim();
    if (controller) controller.abort();

    if (name === '') {
      show('', null);
      return;
    }
    // quick format check in the browser, saves a request. The server
    // repeats the same checks.
    if (name.length < 3 || name.length > 20 || !/^[A-Za-z0-9_]+$/.test(name)) {
      show('Use 3 to 20 letters, numbers or underscores.', 'error');
      return;
    }

    var myRequest = ++lastRequest;
    controller = new AbortController();
    show('Checking...', 'checking');

    fetch(url + '?username=' + encodeURIComponent(name), {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      credentials: 'same-origin',
      signal: controller.signal
    })
      .then(function (response) {
        // 400 also carries a JSON body with the reason, so read it for both
        return response.json().then(function (data) {
          return { ok: response.ok, status: response.status, data: data };
        });
      })
      .then(function (result) {
        if (myRequest !== lastRequest) return;   // an newer request exists
        if (result.data && typeof result.data.message === 'string') {
          show(result.data.message, result.data.available ? 'ok' : 'error');
        } else {
          show('Could not check the username. Please try again.', 'error');
        }
      })
      .catch(function (err) {
        if (err && err.name === 'AbortError') return;   // replaced by a newer request
        if (myRequest !== lastRequest) return;
        // network down, server error or invalid JSON: do not block sign up,
        // the server checks the username again on submit
        show('Could not check the username right now. You can still submit the form.', 'error');
      });
  }

  input.addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(check, 400);
  });
  input.addEventListener('blur', function () {
    clearTimeout(timer);
    check();
  });

  // when the page is re-shown with a server error (failed submit), keep it
  // until the user edits the field.
})();