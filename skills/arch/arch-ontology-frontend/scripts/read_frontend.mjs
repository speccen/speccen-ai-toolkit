// Read the units of an Angular project, with the TypeScript and the Angular compiler of that project. inspect_frontend.py starts it.
//
//     node read_frontend.mjs < {"folder", "files": [.ts, relative], "hidden": [files with configuration values]} > facts as JSON
//
// It reads source only: it builds nothing, writes nothing, and runs no code of the project beside the two compilers in node_modules.
// The value of a constant in a `hidden` file is never followed. Exit code 3: a package is missing; the JSON has its name.

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const UNKNOWN = '\u0000'; // a part of an address that is only known when the program runs
const { folder, files, hidden } = JSON.parse(fs.readFileSync(0, 'utf8'));
const slash = p => p.replace(/\\/g, '/');
const need = createRequire(path.join(folder, 'package.json'));
const missing = [];
const locate = name => { try { return need.resolve(name); } catch { missing.push(name); } };
const [tsPath, ngPath] = [locate('typescript'), locate('@angular/compiler')];
if (missing.length) {
  process.stdout.write(JSON.stringify({ missing }));
  process.exit(3);
}
const ts = need(tsPath);
const ng = await import(pathToFileURL(ngPath).href);

// --- the program ---

const config = ['tsconfig.app.json', 'tsconfig.json'].map(f => path.join(folder, f)).find(f => fs.existsSync(f));
const read = config ? ts.readConfigFile(config, ts.sys.readFile).config ?? {} : {};
const { options } = ts.parseJsonConfigFileContent({ ...read, files: [], include: [], references: undefined }, ts.sys, folder);
const absolute = f => slash(path.resolve(folder, f));
const program = ts.createProgram(files.map(absolute), { ...options, noEmit: true, skipLibCheck: true, incremental: false, composite: false, types: [] });
const checker = program.getTypeChecker();
const ours = new Map(files.map(f => [absolute(f).toLowerCase(), f]));
const secret = new Set(hidden);
const fileOf = node => ours.get(slash(node.getSourceFile().fileName).toLowerCase());
const lineOf = (node, at) => node.getSourceFile().getLineAndCharacterOfPosition(at ?? node.getStart()).line + 1;
const sources = program.getSourceFiles().filter(s => ours.has(slash(s.fileName).toLowerCase()));

const real = symbol => symbol && symbol.flags & ts.SymbolFlags.Alias ? checker.getAliasedSymbol(symbol) : symbol;
const symbolOf = node => real(checker.getSymbolAtLocation(node));
const declarationOf = node => symbolOf(node)?.declarations?.[0];
const nameOf = node => node?.name && (ts.isIdentifier(node.name) || ts.isStringLiteral(node.name) || ts.isPrivateIdentifier(node.name)) ? node.name.text : undefined;
const decoratorsOf = node => (ts.canHaveDecorators ? (ts.canHaveDecorators(node) && ts.getDecorators(node)) : node.decorators) || [];
const called = d => ts.isCallExpression(d.expression) ? d.expression : null;
const decoratorName = d => (called(d)?.expression ?? d.expression).getText();
const decorator = (node, ...names) => decoratorsOf(node).find(d => names.includes(decoratorName(d)));
const property = (object, name) => object?.properties?.find(p => ts.isPropertyAssignment(p) && nameOf(p) === name)?.initializer;
const isClassLike = n => ts.isClassDeclaration(n) || ts.isInterfaceDeclaration(n);

// --- the classes, and one name for each ---

const declared = [], functions = [];
for (const s of sources) {
  ts.forEachChild(s, function visit(n) {
    if (isClassLike(n) && n.name) declared.push(n);
    else if (ts.isModuleBlock(n) || ts.isModuleDeclaration(n)) ts.forEachChild(n, visit);
    else if (ts.isFunctionDeclaration(n) && n.name) functions.push(n);
    else if (ts.isVariableStatement(n)) for (const v of n.declarationList.declarations) if (ts.isIdentifier(v.name)) functions.push(v);
  });
}
const count = new Map(), ids = new Map();
for (const n of [...declared, ...functions]) count.set(n.name.text, (count.get(n.name.text) ?? 0) + 1);
for (const n of [...declared, ...functions]) ids.set(n, count.get(n.name.text) > 1 ? `${n.name.text} (${fileOf(n)})` : n.name.text);

/** The id of the member of a class, or of the function, that a node is in. */
function ownerOf(node) {
  for (let n = node; n; n = n.parent) {
    if (ids.has(n)) return ids.get(n);
    if (n.parent && ids.has(n.parent) && isClassLike(n.parent) && (ts.isClassElement(n) || ts.isTypeElement(n)))
      return `${ids.get(n.parent)}.${ts.isConstructorDeclaration(n) ? 'constructor' : nameOf(n) ?? 'constructor'}`;
    if (n.parent && ts.isParameter(n) && ts.isConstructorDeclaration(n.parent) && ids.has(n.parent.parent) && n === node) return `${ids.get(n.parent.parent)}.${nameOf(n)}`;
  }
}

// --- texts that are known without running the program ---

/** The text of an expression; UNKNOWN for a part that is not known, and `\u0001<n>\u0001` for the parameter n of the function around it. */
function evaluate(node, depth = 0) {
  if (!node || depth > 8) return UNKNOWN;
  const next = n => evaluate(n, depth + 1);
  if (ts.isStringLiteralLike(node) || ts.isNumericLiteral(node)) return node.text;
  if (ts.isTemplateExpression(node)) return node.head.text + node.templateSpans.map(s => next(s.expression) + s.literal.text).join('');
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) return next(node.left) + next(node.right);
  if (ts.isParenthesizedExpression(node) || ts.isAsExpression(node) || ts.isNonNullExpression(node)) return next(node.expression);
  if (ts.isIdentifier(node) || ts.isPropertyAccessExpression(node)) {
    const d = declarationOf(ts.isIdentifier(node) ? node : node.name);
    if (!d || !fileOf(d) || secret.has(fileOf(d))) return UNKNOWN;
    if (ts.isParameter(d)) return `\u0001${d.parent.parameters.indexOf(d)}\u0001`;
    if ((ts.isVariableDeclaration(d) || ts.isPropertyDeclaration(d) || ts.isPropertyAssignment(d) || ts.isEnumMember(d)) && d.initializer) return next(d.initializer);
  }
  return UNKNOWN;
}
const known = node => { const t = node && evaluate(node); return t === undefined || /[\u0000\u0001]/.test(t) ? undefined : t; };

// --- the units ---

const GUARDS = new Set(['CanActivate', 'CanActivateChild', 'CanDeactivate', 'CanMatch', 'CanLoad', 'CanActivateFn', 'CanActivateChildFn', 'CanDeactivateFn', 'CanMatchFn', 'CanLoadFn']);
const generated = new Set(sources.filter(s => /auto-?generated|generated (using|by|from)|@generated/i.test(s.text.slice(0, 1000).split('\n').slice(0, 20).filter(l => /^\s*(\/\/|\/?\*)/.test(l)).join('\n'))).map(fileOf));
const units = [], unitOf = new Map(), selectors = [], templates = [];
const typeName = t => t && ts.isTypeReferenceNode(t) ? t.typeName.getText().split('.').pop() : undefined;
const heritage = (n, token) => (n.heritageClauses ?? []).filter(h => h.token === token).flatMap(h => h.types);
const has = (n, ...names) => n.members.some(m => ts.isMethodDeclaration(m) && names.includes(nameOf(m)));
const callee = n => n && ts.isCallExpression(n) ? n.expression.getText() : '';

function members(node, words, name, meta) {
  const out = [];
  for (const m of node.members) {
    const d = decorator(m, name), call = callee(m.initializer);
    if (d) {
      const a = called(d)?.arguments[0];
      out.push((a && (ts.isObjectLiteralExpression(a) ? known(property(a, 'alias')) : known(a))) || nameOf(m));
    } else if (ts.isPropertyDeclaration(m) && words.includes(call)) {
      const alias = m.initializer.arguments.filter(ts.isObjectLiteralExpression).map(o => known(property(o, 'alias'))).find(Boolean);
      out.push(alias || nameOf(m));
    }
  }
  for (const x of property(meta, name.toLowerCase() + 's')?.elements ?? []) {
    const t = known(ts.isObjectLiteralExpression(x) ? property(x, 'alias') ?? property(x, 'name') : x);
    if (t) out.push(t.split(':').pop().trim());
  }
  return [...new Set(out)].filter(Boolean).sort();
}

function injections(node) {
  const found = new Map(), other = new Set();
  const add = (expression, text) => {
    const d = expression && declarationOf(expression);
    if (d && ids.has(d)) found.set(ids.get(d), true); else other.add(text);
  };
  for (const c of node.members.filter(ts.isConstructorDeclaration)) for (const p of c.parameters) {
    const token = decorator(p, 'Inject');
    if (token) add(called(token)?.arguments[0], called(token)?.arguments[0]?.getText());
    else if (p.type && ts.isTypeReferenceNode(p.type)) add(p.type.typeName, p.type.typeName.getText());
  }
  (function visit(n) {
    if (ts.isCallExpression(n) && n.expression.getText() === 'inject' && n.arguments[0]) add(n.arguments[0], n.arguments[0].getText());
    ts.forEachChild(n, visit);
  })(node);
  return { injects: [...found.keys()].sort(), injects_other: [...other].filter(Boolean).sort() };
}

for (const n of declared.filter(ts.isClassDeclaration)) {
  const d = decorator(n, 'Component', 'Directive', 'Pipe', 'Injectable');
  if (!d) continue;
  const meta = called(d)?.arguments[0], what = decoratorName(d), file = fileOf(n);
  const contracts = heritage(n, ts.SyntaxKind.ImplementsKeyword).map(t => t.expression.getText().split('.').pop());
  const kind = what !== 'Injectable' ? what.toLowerCase() : contracts.some(c => GUARDS.has(c)) || has(n, 'canActivate', 'canDeactivate', 'canMatch') ? 'guard' : contracts.includes('HttpInterceptor') || has(n, 'intercept') ? 'interceptor' : 'service';
  if (generated.has(file)) continue;
  const base = heritage(n, ts.SyntaxKind.ExtendsKeyword)[0];
  const unit = { name: ids.get(n), kind, file, line: lineOf(n.name), selector: known(property(meta, kind === 'pipe' ? 'name' : 'selector')) ?? null, extends: base ? base.expression.getText() : null,
    inputs: members(n, ['input', 'input.required', 'model', 'model.required'], 'Input', meta), outputs: members(n, ['output', 'outputFromObservable', 'model', 'model.required'], 'Output', meta),
    ...injections(n), uses: [], opens: [] };
  units.push(unit);
  unitOf.set(n, unit);
  if (unit.selector && kind !== 'pipe') selectors.push([unit.selector, unit]);
  if (kind === 'component') templates.push([unit, meta, n]);
}
for (const v of functions.filter(ts.isVariableDeclaration)) {
  const type = typeName(v.type);
  if (!GUARDS.has(type) && type !== 'HttpInterceptorFn') continue;
  const unit = { name: ids.get(v), kind: GUARDS.has(type) ? 'guard' : 'interceptor', file: fileOf(v), line: lineOf(v), selector: null, extends: null, inputs: [], outputs: [], injects: [], injects_other: [], uses: [], opens: [] };
  units.push(unit);
  unitOf.set(v, unit);
}

// --- the templates ---

const matcher = new ng.SelectorMatcher(), notes = [];
for (const [text, unit] of selectors) {
  try { matcher.addSelectables(ng.CssSelector.parse(text), unit); } catch { notes.push({ kind: 'selector', file: unit.file, line: unit.line }); }
}
const pipes = new Map();
for (const u of units.filter(u => u.kind === 'pipe' && u.selector)) pipes.set(u.selector, [...pipes.get(u.selector) ?? [], u]);

function template(unit, meta, node) {
  const url = property(meta, 'templateUrl'), inline = property(meta, 'template');
  let text, file = unit.file, shift = 0;
  if (url) {
    const name = known(url);
    file = name === undefined ? undefined : slash(path.relative(folder, path.resolve(folder, path.dirname(unit.file), name)));
    try { text = fs.readFileSync(path.join(folder, file), 'utf8').replace(/^\uFEFF/, ''); } catch { text = undefined; }
  } else if (inline) {
    text = ts.isStringLiteralLike(inline) ? inline.text : ts.isTemplateExpression(inline) ? evaluate(inline).replace(/[\u0000\u0001]/g, ' ') : undefined;
    shift = lineOf(inline) - 1;
  } else return;
  if (text === undefined) return notes.push({ kind: 'template', file: unit.file, line: unit.line });
  const parsed = ng.parseTemplate(text, file, {});
  if (parsed.errors?.length) notes.push({ kind: 'template', file, line: unit.line });
  const uses = new Map(), seen = new Set();
  const use = (one, line) => { if (!uses.has(one.name)) uses.set(one.name, { unit: one.name, file, line: line + shift + 1, provenance: 'declared' }); };
  const elements = (name, attributes, line) => {
    const css = new ng.CssSelector();
    css.setElement(name);
    for (const a of attributes) {
      css.addAttribute(a.name, typeof a.value === 'string' ? a.value : '');
      if (a.name.toLowerCase() === 'class' && typeof a.value === 'string') a.value.trim().split(/\s+/).filter(Boolean).forEach(c => css.addClassName(c));
    }
    const hits = new Map();
    matcher.match(css, (s, one) => hits.set(`${s}|${one.name}`, [String(s), one]));
    for (const [s, one] of hits.values()) {
      use(one, line);
      if ([...hits.values()].some(([t, two]) => t === s && two !== one)) uses.get(one.name).provenance = 'inferred'; // two units with this selector
    }
  };
  (function visit(n, line) {
    if (!n || typeof n !== 'object' || seen.has(n)) return;
    seen.add(n);
    if (Array.isArray(n)) return n.forEach(x => visit(x, line));
    line = n.startSourceSpan?.start?.line ?? (n.sourceSpan?.start?.line ?? line);
    if (n instanceof ng.TmplAstElement) elements(n.name, [...n.attributes, ...n.inputs, ...n.outputs], line);
    else if (n instanceof ng.TmplAstTemplate) elements('ng-template', [...n.attributes, ...n.inputs, ...n.outputs, ...n.templateAttrs ?? []], line);
    else if (n instanceof ng.BindingPipe) for (const p of pipes.get(n.name) ?? []) use(p, line);
    for (const [key, value] of Object.entries(n)) if (!/span$|^i18n$/i.test(key)) visit(value, line);
  })(parsed.nodes, 0);
  unit.uses = [...uses.values()].sort((a, b) => a.unit < b.unit ? -1 : 1);
}
templates.forEach(x => template(...x));

// --- who calls whom ---

// The classes above and below each class. A call of a member of a base class or an interface can run the member of a class below it: `overrides`.
const parents = n => (n.heritageClauses ?? []).flatMap(h => h.types).map(t => declarationOf(t.expression)).filter(d => d && ids.has(d) && isClassLike(d));
const below = {}, above = {}, overrides = {}, makers = {};
for (const n of declared.filter(ts.isClassDeclaration)) {
  const all = new Set(), id = ids.get(n);
  (function climb(c) { for (const p of parents(c)) if (!all.has(p)) { all.add(p); climb(p); } })(n);
  above[id] = [...all].map(p => ids.get(p));
  for (const p of all) {
    (below[ids.get(p)] ??= []).push(id);
    for (const m of n.members) if (nameOf(m) && p.members.some(x => nameOf(x) === nameOf(m))) (overrides[`${id}.${nameOf(m)}`] ??= []).push(`${ids.get(p)}.${nameOf(m)}`);
  }
}

const edges = new Map(), sites = new Map(), requests = [];
const edge = (from, to) => { if (from && to && from !== to) edges.set(to, (edges.get(to) ?? new Set()).add(from)); };
const VERBS = new Set(['get', 'post', 'put', 'delete', 'patch', 'head', 'options', 'request', 'jsonp']);

// The names that a member or a part of a constant of this app has: only these are looked up, because the compiler needs time for each one.
const names = new Set(declared.flatMap(n => [...n.members, ...n.members.filter(ts.isConstructorDeclaration).flatMap(c => [...c.parameters])]).map(nameOf));
for (const f of functions) (function visit(n) { if ((ts.isPropertyAssignment(n) || ts.isMethodDeclaration(n) || ts.isShorthandPropertyAssignment(n)) && n.name) names.add(nameOf(n)); ts.forEachChild(n, visit); })(f);

/** The class that an expression has, also when only `inject(X)` says so. */
function classOf(node) {
  const d = declarationOf(ts.isPropertyAccessExpression(node) ? node.name : node);
  const from = d?.initializer && callee(d.initializer) === 'inject' ? d.initializer.arguments[0] : d?.type && ts.isTypeReferenceNode(d.type) ? d.type.typeName : undefined;
  const symbol = from ? symbolOf(from) : undefined;
  return { name: from?.getText() ?? checker.getTypeAtLocation(node).symbol?.name, node: symbol?.declarations?.[0] };
}
function memberOf(access) {
  if (!names.has(access.name.text)) return undefined;
  const d = declarationOf(access.name);
  if (d) return fileOf(d) ? ownerOf(d) : undefined;
  const c = classOf(access.expression).node, m = c && ids.has(c) && c.members.find(x => nameOf(x) === access.name.text);
  return m ? ownerOf(m) : undefined;
}
const text = (node, name) => ts.isObjectLiteralExpression(node ?? {}) ? known(property(node, name)) : undefined;

function walk(node, unit, top) {
  (function visit(n) {
    if (ts.isDecorator(n) || ts.isTypeNode(n) || ts.isHeritageClause(n)) return;
    if (ts.isPropertyAccessExpression(n)) {
      const to = memberOf(n), base = to?.slice(0, to.lastIndexOf('.'));
      const own = to && below[base] && n.expression.kind !== ts.SyntaxKind.ThisKeyword && classOf(n.expression).node;
      const known = own && ids.has(own) && (above[ids.get(own)] ?? []).includes(base); // `orders.reload()`: reload is in the base class, but this is an OrderService
      edge(ownerOf(n), known ? `${ids.get(own)}.${n.name.text}` : to);
      if (to && ts.isCallExpression(n.parent) && n.parent.expression === n) sites.set(to, [...sites.get(to) ?? [], n.parent]);
    } else if (ts.isIdentifier(n) && !ts.isPropertyAccessExpression(n.parent)) {
      const d = count.has(n.text) ? declarationOf(n) : undefined;
      if (d && ids.has(d) && d.name !== n) {
        if (!isClassLike(d)) edge(ownerOf(n), ids.get(d));
        const other = unitOf.get(d);
        const query = ts.isCallExpression(n.parent) && /^(viewChild|contentChild|inject)/.test(n.parent.expression.getText());
        const test = ts.isBinaryExpression(n.parent) && n.parent.operatorToken.kind === ts.SyntaxKind.InstanceOfKeyword;
        if (unit && other?.kind === 'component' && other !== unit && !query && !test && !unit.opens.some(o => o.unit === other.name)) unit.opens.push({ unit: other.name, file: unit.file, line: lineOf(n), provenance: 'inferred' });
      }
    }
    if (ts.isNewExpression(n)) {
      const d = declarationOf(n.expression);
      if (d && ids.has(d) && ownerOf(n)) (makers[ids.get(d)] ??= new Set()).add(ownerOf(n));
    }
    if (ts.isCallExpression(n)) {
      const f = n.expression;
      if (ts.isPropertyAccessExpression(f) && VERBS.has(f.name.text) && classOf(f.expression).name === 'HttpClient') {
        const own = f.name.text === 'request', method = own ? known(n.arguments[0]) : f.name.text;
        requests.push({ method: method ?? null, address: evaluate(n.arguments[own ? 1 : 0]), owner: ownerOf(n), node: n });
      } else if (ts.isIdentifier(f) && f.text === 'fetch' && !fileOf(declarationOf(f) ?? n.getSourceFile().endOfFileToken) || f.getText() === 'window.fetch') {
        requests.push({ method: text(n.arguments[1], 'method') ?? (n.arguments[1] ? null : 'get'), address: evaluate(n.arguments[0]), owner: ownerOf(n), node: n });
      }
    }
    ts.forEachChild(n, visit);
  })(node);
}
for (const n of declared.filter(ts.isClassDeclaration)) for (const m of n.members) walk(m, unitOf.get(n));
for (const f of functions) walk(ts.isVariableDeclaration(f) ? f.initializer ?? f.name : f.body ?? f.name, unitOf.get(f));
for (const u of units) u.opens.sort((a, b) => a.unit < b.unit ? -1 : 1);

// A function that gets the address, or a part of it: one call for each place that uses it.
const calls = [];
for (const r of requests) {
  const at = n => ({ file: fileOf(n), line: lineOf(n), generated: generated.has(fileOf(n)) });
  const users = /\u0001/.test(r.address) && !generated.has(fileOf(r.node)) ? sites.get(r.owner) ?? [] : [];
  const fill = (address, args) => address.replace(/\u0001(\d+)\u0001/g, (_, i) => args ? evaluate(args[+i]).replace(/\u0001\d+\u0001/g, UNKNOWN) : UNKNOWN);
  if (users.length) for (const u of users) calls.push({ method: r.method, address: fill(r.address, u.arguments), owner: ownerOf(u), ...at(u) });
  else calls.push({ method: r.method, address: fill(r.address), owner: r.owner, ...at(r.node) });
}

// --- the routes ---

const routes = [];
const KEYS = ['component', 'loadComponent', 'loadChildren', 'children', 'redirectTo', 'canActivate', 'canMatch'];
function route(object) {
  const get = name => property(object, name);
  const within = node => { // the class or the file that a function with import() gives
    let file, one;
    (function visit(n) {
      if (ts.isCallExpression(n) && n.expression.kind === ts.SyntaxKind.ImportKeyword && n.arguments[0] && ts.isStringLiteralLike(n.arguments[0])) {
        const m = ts.resolveModuleName(n.arguments[0].text, n.getSourceFile().fileName, options, ts.sys).resolvedModule;
        file = m && ours.get(slash(m.resolvedFileName).toLowerCase());
      } else if (ts.isPropertyAccessExpression(n) && ids.has(declarationOf(n.name))) one = ids.get(declarationOf(n.name));
      ts.forEachChild(n, visit);
    })(node);
    return { file, one };
  };
  const lazy = get('loadComponent') && within(get('loadComponent')), more = get('loadChildren') && within(get('loadChildren'));
  const direct = get('component') && declarationOf(get('component'));
  let parent = object.parent?.parent;
  parent = parent && ts.isPropertyAssignment(parent) && nameOf(parent) === 'children' ? parent.parent : null;
  const names = key => get(key) && ts.isArrayLiteralExpression(get(key)) ? get(key).elements.map(e => (ts.isCallExpression(e) ? e.expression : e).getText()) : [];
  routes.push({ id: `${fileOf(object)}:${object.pos}`, parent: parent ? `${fileOf(parent)}:${parent.pos}` : null, path: known(get('path')), file: fileOf(object), line: lineOf(object),
    component: direct && ids.has(direct) ? ids.get(direct) : lazy?.one ?? null, loads: more?.file ?? null, redirect: known(get('redirectTo')) ?? null, guards: ['canActivate', 'canActivateChild', 'canMatch', 'canLoad', 'canDeactivate'].flatMap(names) });
}
for (const s of sources) (function visit(n) {
  if (ts.isObjectLiteralExpression(n) && ts.isArrayLiteralExpression(n.parent) && property(n, 'path') && KEYS.some(k => property(n, k)) && known(property(n, 'path')) !== undefined) route(n);
  ts.forEachChild(n, visit);
})(s);
const imports = Object.fromEntries(sources.filter(s => routes.some(r => r.loads === fileOf(s))).map(s => [fileOf(s), (s.imports ?? []).map(i => ts.resolveModuleName(i.text, s.fileName, options, ts.sys).resolvedModule)
  .map(m => m && ours.get(slash(m.resolvedFileName).toLowerCase())).filter(Boolean)]));

process.stdout.write(JSON.stringify({ versions: { typescript: ts.version, angular: ng.VERSION?.full ?? null }, units, routes, imports, calls, notes, below, above, overrides, makers: Object.fromEntries(Object.entries(makers).map(([k, v]) => [k, [...v].sort()])),
  callers: Object.fromEntries([...edges].map(([to, from]) => [to, [...from].sort()])), generated: [...generated].sort() }));
