document.addEventListener('DOMContentLoaded', function () {
    var toggle = document.getElementById('dark-mode-toggle');
    if (!toggle) return;

    var csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');

    function applyTheme(isDark) {
        document.documentElement.classList.toggle('dark', isDark);
    }

    // The theme is stored in the database (UserSettings.dark_mode), so it follows the user across devices.
    toggle.addEventListener('change', function () {
        var isDark = toggle.checked;
        applyTheme(isDark);

        var body = new URLSearchParams({ dark_mode: isDark ? 'true' : 'false' });
        fetch(window.location.href, {
            method: 'POST',
            credentials: 'same-origin',
            headers: { 'X-CSRFToken': csrfInput ? csrfInput.value : '' },
            body: body
        }).then(function (r) {
            if (!r.ok) throw new Error('save failed');
        }).catch(function () {
            // Could not save: put the page back the way it was.
            toggle.checked = !isDark;
            applyTheme(!isDark);
        });
    });
});