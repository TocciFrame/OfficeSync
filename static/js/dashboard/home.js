/**
 * OfficeSync - Dashboard: filtering, live search, counts, auto-refresh
 */
(function () {
    'use strict';

    var REFRESH_MS = 30000;      // re-fetch the board every 30 seconds
    var STALE_HOURS = 8;         // flag statuses older than this as possibly outdated
    var activeStatus = 'all';

    function cards() {
        return document.querySelectorAll('#faculty-grid .faculty-card');
    }

    function relTime(iso) {
        var then = new Date(iso).getTime();
        if (isNaN(then)) return null;
        var secs = Math.max(0, Math.floor((Date.now() - then) / 1000));
        var text;
        if (secs < 60) text = 'just now';
        else if (secs < 3600) text = Math.floor(secs / 60) + ' min ago';
        else if (secs < 86400) text = Math.floor(secs / 3600) + ' hr ago';
        else text = Math.floor(secs / 86400) + ' day' + (secs >= 172800 ? 's' : '') + ' ago';
        return { text: text, hours: secs / 3600 };
    }

    function updateTimes() {
        document.querySelectorAll('.updated-at[data-updated]').forEach(function (el) {
            var r = relTime(el.dataset.updated);
            if (!r) return;
            var stale = r.hours >= STALE_HOURS;
            el.textContent = 'Updated ' + r.text + (stale ? ' \u00b7 may be outdated' : '');
            el.classList.toggle('stale', stale);
        });
    }

    function apply() {
        var input = document.getElementById('live-search-input');
        var term = input ? input.value.trim().toLowerCase() : '';
        var counts = { all: 0, IN_OFFICE: 0, IN_CLASS: 0, ON_BREAK: 0, OUT: 0 };
        var visible = 0;
        var total = 0;

        cards().forEach(function (card) {
            total++;
            var haystack = (card.dataset.search || card.textContent).toLowerCase();
            var matchesSearch = !term || haystack.indexOf(term) !== -1;
            if (matchesSearch) {
                counts.all++;
                if (counts[card.dataset.status] !== undefined) counts[card.dataset.status]++;
            }
            var show = matchesSearch && (activeStatus === 'all' || card.dataset.status === activeStatus);
            card.style.display = show ? 'flex' : 'none';
            if (show) visible++;
        });

        document.querySelectorAll('.filter-pill-btn').forEach(function (btn) {
            var c = btn.querySelector('.pill-count');
            if (c) c.textContent = counts[btn.dataset.filter];
        });

        var v = document.getElementById('visible-faculty-count');
        var t = document.getElementById('total-faculty-count');
        if (v) v.textContent = visible;
        if (t) t.textContent = total;

        var empty = document.getElementById('empty-state');
        if (empty) empty.hidden = visible !== 0 || total === 0;

        updateTimes();
    }

    function setStatus(status) {
        activeStatus = status;
        document.querySelectorAll('.filter-pill-btn').forEach(function (btn) {
            var on = btn.dataset.filter === status;
            btn.classList.toggle('active', on);
            btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        apply();
    }

    // Swap one section of the page with the freshly fetched copy.
    function swap(id, doc) {
        var cur = document.getElementById(id);
        var next = doc.getElementById(id);
        if (cur && next) cur.innerHTML = next.innerHTML;
    }

    function refreshBoard() {
        if (document.hidden) return;
        fetch(window.location.href, {
            credentials: 'same-origin',
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
            .then(function (r) {
                if (!r.ok || r.redirected) throw new Error('not refreshed');
                return r.text();
            })
            .then(function (html) {
                var doc = new DOMParser().parseFromString(html, 'text/html');
                swap('faculty-grid', doc);
                swap('available-chips', doc);
                apply();
            })
            .catch(function () { /* keep showing the current board */ });
    }

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('.filter-pill-btn').forEach(function (btn) {
            btn.addEventListener('click', function () { setStatus(btn.dataset.filter); });
        });

        var input = document.getElementById('live-search-input');
        if (input) {
            input.addEventListener('input', apply);
            // Press "/" to jump to search (unless already typing in a field)
            document.addEventListener('keydown', function (e) {
                var tag = (document.activeElement && document.activeElement.tagName) || '';
                if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(tag)) {
                    e.preventDefault();
                    input.focus();
                }
            });
        }

        var reset = document.getElementById('reset-filters');
        if (reset) {
            reset.addEventListener('click', function () {
                if (input) input.value = '';
                setStatus('all');
            });
        }

        // Open the native time picker on click
        var backAtInput = document.getElementById('back-at-time');
        if (backAtInput && typeof backAtInput.showPicker === 'function') {
            backAtInput.addEventListener('click', function () {
                try { backAtInput.showPicker(); } catch (e) { /* already open or restricted */ }
            });
        }

        apply();
        setInterval(refreshBoard, REFRESH_MS);
        document.addEventListener('visibilitychange', function () {
            if (!document.hidden) refreshBoard();
        });
    });
})();