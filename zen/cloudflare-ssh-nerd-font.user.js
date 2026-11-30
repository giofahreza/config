// ==UserScript==
// @name         Cloudflare SSH Nerd Font
// @namespace    https://qif.us/
// @description  Use JetBrainsMono NFM for the browser-rendered SSH terminal.
// @version      1.0.0
// @match        https://ssh.qif.us/*
// @match        https://thecodeid.cloudflareaccess.com/cdn-cgi/access/*
// @run-at       document-start
// @inject-into  page
// @grant        none
// ==/UserScript==

(function () {
  'use strict';
  const font = '"JetBrainsMono NFM", monospace';
  const monospace = /monospace|mono\b|courier|menlo|consolas|monaco/i;
  const fontSyntax = /^((?:.*?\s)?\d+(?:\.\d+)?(?:px|pt|em|rem|%)(?:\s*\/\s*[\d.]+(?:px|pt|em|rem|%)?)?\s+)(.+)$/i;
  for (const type of [globalThis.CanvasRenderingContext2D, globalThis.OffscreenCanvasRenderingContext2D]) {
    if (!type) continue;
    const property = Object.getOwnPropertyDescriptor(type.prototype, 'font');
    if (!property || !property.configurable || !property.set) continue;
    Object.defineProperty(type.prototype, 'font', {
      configurable: property.configurable,
      enumerable: property.enumerable,
      get: property.get,
      set(value) {
        if (typeof value === 'string') {
          const match = fontSyntax.exec(value);
          if (match && monospace.test(match[2])) value = match[1] + font;
        }
        return property.set.call(this, value);
      },
    });
  }
  function addStyles() {
    if (!document.documentElement) return false;
    const style = document.createElement('style');
    style.textContent = '.xterm, .xterm-char-measure-element, .xterm-rows { font-family: ' + font + ' !important; }';
    (document.head || document.documentElement).appendChild(style);
    return true;
  }
  if (!addStyles()) {
    const observer = new MutationObserver(() => {
      if (addStyles()) observer.disconnect();
    });
    observer.observe(document, { childList: true, subtree: true });
  }
})();
