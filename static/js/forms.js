// No account server yet: block submission so nothing typed leaves the page.
document.querySelectorAll('form').forEach(function (form) {
    form.addEventListener('submit', function (event) {
        event.preventDefault();
        form.reset();
        alert('Accounts are not open yet. You can play as a guest.');
    });
});
