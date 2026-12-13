"use strict";
/* core.js: small helpers shared by the viewer modules. Data strings are set as text or escaped, never as HTML. */
const Core = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const svg = (tag, attrs, parent, text) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) if (attrs[k] != null) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  };
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  /* localStorage, scoped to one codebase; a no-op where storage is blocked. */
  const store = (scope) => {
    const key = (k) => "speccen-components:" + scope + ":" + k;
    return {
      get(k, fallback) { try { const v = localStorage.getItem(key(k)); return v == null ? fallback : JSON.parse(v); } catch (_) { return fallback; } },
      set(k, v) { try { localStorage.setItem(key(k), JSON.stringify(v)); } catch (_) { /* storage blocked */ } },
    };
  };
  return { NS, esc, svg, clamp, store };
})();
