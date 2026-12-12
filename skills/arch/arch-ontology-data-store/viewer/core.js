// core.js — shared namespace and small helpers. Every string from the data is set as text, never as HTML.
'use strict';
const ERD = {};

ERD.NS = 'http://www.w3.org/2000/svg';

/** Create an SVG element. */
ERD.svg = (tag, attrs, parent, text) => {
  const e = document.createElementNS(ERD.NS, tag);
  for (const k in attrs || {}) if (attrs[k] != null) e.setAttribute(k, attrs[k]);
  if (text != null) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
};

/** Create an HTML element: h('a', {class: 'x', onclick: fn}, 'text', child, ...). */
ERD.h = (tag, attrs, ...children) => {
  const e = document.createElement(tag);
  for (const k in attrs || {}) {
    const v = attrs[k];
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'text') e.textContent = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) if (c != null && c !== false) e.append(c instanceof Node ? c : String(c));
  return e;
};

ERD.fmt = n => (n == null ? '—' : Number(n).toLocaleString('en-US'));
ERD.trunc = (s, n) => (s.length > n ? s.slice(0, Math.max(1, n - 1)) + '…' : s);
ERD.clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
ERD.reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** localStorage, scoped to one database; silently a no-op where storage is blocked. */
ERD.store = scope => {
  const key = k => 'speccen-erd:' + scope + ':' + k;
  return {
    get(k, fallback) {
      try { const v = localStorage.getItem(key(k)); return v == null ? fallback : JSON.parse(v); }
      catch (_) { return fallback; }
    },
    set(k, v) { try { localStorage.setItem(key(k), JSON.stringify(v)); } catch (_) { /* storage blocked */ } },
    del(k) { try { localStorage.removeItem(key(k)); } catch (_) { /* storage blocked */ } },
  };
};
