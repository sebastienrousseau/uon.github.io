/*
 * SPDX-FileCopyrightText: 2026 Sebastien Rousseau
 * SPDX-License-Identifier: Apache-2.0 OR MIT
 */
/*
 * Runs before first paint so a stored theme is applied without a flash
 * of the wrong palette. Only an explicit choice is stamped onto <html>;
 * with none stored, the stylesheet's prefers-color-scheme block decides.
 * The key is the one the original uon.me page used, so a visitor keeps
 * the choice they made there.
 */
(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');
  try {
    var saved = localStorage.getItem('uon-theme');
    if (saved === 'dark' || saved === 'light') {
      root.setAttribute('data-theme', saved);
    }
  } catch {
    /* Private browsing or blocked storage: follow the OS preference. */
  }
})();
