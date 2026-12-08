/*
 * SPDX-FileCopyrightText: 2026 Sebastien Rousseau
 * SPDX-License-Identifier: Apache-2.0 OR MIT
 */
/*
 * The light/dark toggle in the top bar. The button names the mode it
 * switches to; the choice is stored under the same key theme-init.js
 * reads before first paint.
 */
(function () {
  var root = document.documentElement;
  var button = document.getElementById('theme-toggle');
  if (!button) return;

  function current() {
    var set = root.getAttribute('data-theme');
    if (set === 'dark' || set === 'light') return set;
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function label(theme) {
    var next = theme === 'dark' ? 'light' : 'dark';
    button.setAttribute('aria-label', button.getAttribute('data-label-' + next));
  }

  button.addEventListener('click', function () {
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try {
      localStorage.setItem('uon-theme', next);
    } catch {
      /* Storage unavailable: the choice lasts for this page only. */
    }
    label(next);
  });

  label(current());
})();
