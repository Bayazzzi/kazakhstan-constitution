// Переключение светлой/тёмной темы с запоминанием выбора.
(function () {
    var root = document.documentElement;

    function currentTheme() {
        if (root.getAttribute('data-theme')) return root.getAttribute('data-theme');
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }

    var toggle = document.getElementById('theme-toggle');
    if (toggle) {
        toggle.addEventListener('click', function () {
            var next = currentTheme() === 'dark' ? 'light' : 'dark';
            root.setAttribute('data-theme', next);
            localStorage.setItem('theme', next);
        });
    }
})();
