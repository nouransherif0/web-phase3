
// register.js - handles submitting a registration using Django API

var registerForm = document.getElementById('register-form');
var registerInfo = document.getElementById('register-info');
var registerSubmit = document.getElementById('register-submit');
var formMessage = document.getElementById('form-msg');

function showMessage(type, message) {
    formMessage.textContent = message;
    formMessage.className = 'form-msg ' + type;
    formMessage.hidden = false;
}

function hideMessage() {
    formMessage.textContent = '';
    formMessage.hidden = true;
}

function getCookie(name) {
    var cookies = document.cookie.split(';');

    for (var i = 0; i < cookies.length; i++) {
        var cookie = cookies[i].trim();

        if (cookie.startsWith(name + '=')) {
            return decodeURIComponent(cookie.substring(name.length + 1));
        }
    }

    return null;
}

// Submit registration using Django API
registerForm.addEventListener('submit', function (e) {
    e.preventDefault();
    hideMessage();

    registerSubmit.disabled = true;

    var formData = new FormData(registerForm);
    var apiUrl = registerForm.dataset.apiUrl;
    var csrfToken = getCookie('csrftoken');

    fetch(apiUrl, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken
        },
        body: formData
    })

    .then(function (response) {
        return response.json().then(function (data) {
            return {
                ok: response.ok,
                data: data
            };
        });
    })

    .then(function (result) {

        if (!result.ok) {
            var errorMessage = result.data.message || 'Registration failed. Please try again.';

            if (result.data.errors) {
                errorMessage = 'Please check your form data and try again.';
            }

            showMessage('error', errorMessage);
            registerSubmit.disabled = false;
            return;
        }

        showMessage('success', result.data.message);

        registerSubmit.disabled = true;

        setTimeout(function () {
            window.location.href = '/myevents/';
        }, 1200);

    })

    .catch(function () {
        showMessage('error', 'Something went wrong. Please try again.');
        registerSubmit.disabled = false;
    });
});
