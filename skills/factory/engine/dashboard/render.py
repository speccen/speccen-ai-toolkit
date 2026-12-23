"""Render a snapshot into one self-contained HTML page (inline CSS, inline SVG, a tiny search script)."""
import html
import json
import math

from factory.modes import MODES

# Context, set from snapshot["meta"] at the start of render() (render is not re-entrant).
JIRA = ""               # Jira browse URL prefix
PR = ""                 # pull request URL prefix
ENV_ORDER = []          # environment codes in release-pipeline order
ENV_LABEL = {"MERGED": "Merged"}
LANE_TIP = {}
LANE_NOTE = {}
LANE_INDEX = {}         # lane → position, for the sequential lane colors --lane-0 … --lane-6
PRD_LABEL = "PRD"
AFTER_LABELS = []
INTEGRATION = "the integration branches"
PROJECT = ""


def _set_context(meta):
    global JIRA, PR, ENV_ORDER, ENV_LABEL, LANE_TIP, LANE_NOTE, LANE_INDEX, PRD_LABEL, AFTER_LABELS
    global INTEGRATION, PROJECT
    envs = meta.get("environments", [])
    JIRA, PR = meta.get("links", {}).get("jiraBrowse", ""), meta.get("links", {}).get("pullRequest", "")
    ENV_ORDER = [e["code"] for e in envs]
    ENV_LABEL = {"MERGED": "Merged", **{e["code"]: e["label"] for e in envs}}
    LANE_TIP = {"MERGED": "Merged into an integration branch in the period, not deployed to any environment yet.",
                **{e["code"]: e.get("tip", "") for e in envs}}
    LANE_NOTE = {"MERGED": "waiting for a deploy", **{e["code"]: e.get("note", "") for e in envs}}
    LANE_INDEX = {lane: min(i, 6) for i, lane in enumerate(["MERGED"] + ENV_ORDER)}
    PRD_LABEL = ENV_LABEL.get(meta.get("production"), "production")
    AFTER_LABELS = [ENV_LABEL.get(c, c) for c in meta.get("afterProduction", [])]
    INTEGRATION = " / ".join(meta.get("integrationBranches", [])) or "the integration branches"
    PROJECT = meta.get("projectName", "")
TYPE_ORDER = ["Bug", "Story", "Task", "Epic"]  # fixed categorical order, never cycled
TYPE_SLOT = {"Story": 1, "Bug": 2, "Task": 3, "Epic": 4}  # slot 2 is red, the color people expect for a bug
TIME_NAME = {"Bug": "Bugs", "Task": "Tasks", "Story": "Stories"}  # of the time chart, clockwise from the top
MODE_SHADE = dict(zip(MODES, (.9, .75, .6, .45, .3)))  # the less the Architect is present, the lighter
RINGS = ((44, 82), (84, 122), (124, 152))  # inner and outer radius: bug or not, issue type, mode
LADDER = {"yes": ("✓", "ok"), "no": ("–", "no"), "unknown": ("?", "unk")}
STATES = [  # of a work item, in page order: state, label, icon, color, open at first, note, what belongs in it
    ("waiting", "Waiting", "⏳", "--warning", True, "someone has to act",
     "Waits for a reviewer, for the author of a pull request, or for the Architect. The row says who."),
    ("blocked", "Blocked", "⛔", "--critical", True, "the speccen run ended unfinished",
     "The speccen run stopped before it was finished. The row says why."),
    ("inProgress", "In progress", "▶", "--accent", True, "at the last refresh",
     "Work goes on, or the item is merged and on its way to production."),
    ("notStarted", "Not started", "○", "--text-secondary", False, "in the queue",
     "No bundle, branch or pull request yet."),
    ("done", "Done", "✓", "--good", False, "in production", "Reached production in the period."),
]
STEP_WORD = {"done": "Passed", "now": "Now", "todo": "To do", "unknown": "Unknown"}

CSS = """
:root{color-scheme:light;--surface-1:#fff;--surface-2:#fafbfc;--surface-3:#f3f6fb;--page:#f4f6f9;--grid:#e6eaf0;--border:#dde3ea;
--axis:#eceff3;--topbar:#14243b;--text-primary:#191919;--text-secondary:#666;--text-body:#333;
--key-bg:#eef3fa;--key-border:#d6e2f2;--key-text:#1b4f8f;
--warn-bg:#fff7e6;--warn-border:#f1d39a;--warning:#b26a00;--crit-bg:#fdecec;--crit-border:#f3b9b9;--critical:#c62828;
--ok-bg:#eaf5ec;--ok-border:#bfe0c5;--good:#2e7d32;--accent:#257de0;
--series-1:#257de0;--series-2:#ec4647;--series-3:#00b894;--series-4:#f2a600;
--heat-rgb:37,125,224;--heat-empty:#f3f5f8;--flow-band:#dbe8f8;--count-text:#fff;--tip-bg:#14243b;--tip-text:#fff;--shadow:0 8px 28px rgba(20,36,59,.22);
--lane-0:#a9cbef;--lane-1:#8ab8ea;--lane-2:#6aa4e4;--lane-3:#4a90de;--lane-4:#257de0;--lane-5:#1a5fae;--lane-6:#14243b;}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])){color-scheme:dark;--surface-1:#1d2126;--surface-2:#23282e;--surface-3:#272d35;--page:#121418;--grid:#191c21;--border:#343b44;
--axis:#2a3038;--topbar:#0b1320;--text-primary:#efefef;--text-secondary:#9c9c9c;--text-body:#d6d6d6;
--key-bg:#1b2a3d;--key-border:#2e4663;--key-text:#9cc4f2;
--warn-bg:#352a12;--warn-border:#6b5520;--warning:#e6a94a;--crit-bg:#3a1c1c;--crit-border:#7a3434;--critical:#f07a7a;
--ok-bg:#16301e;--ok-border:#2f5a3a;--good:#74d084;--accent:#338ced;
--series-1:#338ced;--series-2:#eb6263;--series-3:#00a888;--series-4:#d28e05;
--heat-rgb:51,140,237;--heat-empty:#252a31;--flow-band:#22344d;--count-text:#0f1216;--tip-bg:#e9eef5;--tip-text:#111;--shadow:0 8px 28px rgba(0,0,0,.55);
--lane-0:#46719f;--lane-1:#4f7fb8;--lane-2:#5a8fd0;--lane-3:#338ced;--lane-4:#5aa2f0;--lane-5:#86bbf5;--lane-6:#b4d4f9;}}
:root[data-theme="dark"]{color-scheme:dark;--surface-1:#1d2126;--surface-2:#23282e;--surface-3:#272d35;--page:#121418;--grid:#191c21;--border:#343b44;
--axis:#2a3038;--topbar:#0b1320;--text-primary:#efefef;--text-secondary:#9c9c9c;--text-body:#d6d6d6;
--key-bg:#1b2a3d;--key-border:#2e4663;--key-text:#9cc4f2;
--warn-bg:#352a12;--warn-border:#6b5520;--warning:#e6a94a;--crit-bg:#3a1c1c;--crit-border:#7a3434;--critical:#f07a7a;
--ok-bg:#16301e;--ok-border:#2f5a3a;--good:#74d084;--accent:#338ced;
--series-1:#338ced;--series-2:#eb6263;--series-3:#00a888;--series-4:#d28e05;
--heat-rgb:51,140,237;--heat-empty:#252a31;--flow-band:#22344d;--count-text:#0f1216;--tip-bg:#e9eef5;--tip-text:#111;--shadow:0 8px 28px rgba(0,0,0,.55);
--lane-0:#46719f;--lane-1:#4f7fb8;--lane-2:#5a8fd0;--lane-3:#338ced;--lane-4:#5aa2f0;--lane-5:#86bbf5;--lane-6:#b4d4f9;}
.viz-root{font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--text-primary);margin:0;
background:var(--page) repeating-linear-gradient(0deg,transparent 0 31px,var(--grid) 31px 32px),
repeating-linear-gradient(90deg,transparent 0 31px,var(--grid) 31px 32px)}
body{margin:0}
.top{background:var(--topbar);color:#fff;padding:12px 28px;display:flex;gap:18px;align-items:center;
border-bottom:3px solid var(--accent)}
.top b{font-size:17px;letter-spacing:.3px}.top .sub{color:#b9c6d8;font-size:12px;letter-spacing:1.5px;text-transform:uppercase}
.top .meta{margin-left:auto;color:#b9c6d8;font-size:12px}
.theme{background:transparent;border:1px solid #4a5d78;color:#dbe4f0;border-radius:14px;padding:3px 10px;font-size:12px;cursor:pointer}
main{max-width:1480px;margin:0 auto;padding:18px 28px 60px}
h2{font-size:12px;letter-spacing:1.6px;text-transform:uppercase;color:var(--text-secondary);margin:28px 0 10px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.tile{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:12px 16px}
.tile .lab{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--text-secondary)}
.tile .num{font-size:30px;font-weight:650;margin-top:2px}.tile .unit{font-size:12px;color:var(--text-secondary)}
.search{margin:16px 0 4px;display:flex}.search input{flex:0 1 420px;padding:9px 12px;border:1px solid var(--border);
border-radius:8px;font-size:14px;background:var(--surface-1);color:var(--text-primary)}
.banner{border-radius:8px;padding:9px 14px;margin:10px 0;font-size:13px}
.banner.crit{background:var(--crit-bg);border:1px solid var(--crit-border);color:var(--critical)}
.banner.note{background:var(--warn-bg);border:1px solid var(--warn-border);color:var(--warning)}
.board{display:grid;grid-template-columns:1fr 1fr 1.25fr;gap:14px}
.col{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:10px 12px;min-height:120px}
.col>h3{margin:2px 0 8px;font-size:13px;letter-spacing:1.3px;text-transform:uppercase}
.col>h3 span{color:var(--text-secondary);font-weight:400}
.grp{font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--text-secondary);
border-bottom:1px solid var(--border);margin:12px 0 6px;padding-bottom:2px}
.card{border:1px solid var(--border);border-radius:8px;padding:7px 9px;margin:6px 0;background:var(--surface-1)}
.card .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.key{font:12px ui-monospace,Consolas,monospace;background:var(--key-bg);border:1px solid var(--key-border);border-radius:5px;
padding:1px 6px;color:var(--key-text);text-decoration:none}
a{color:var(--key-text)}
.badge{font-size:11px;border-radius:10px;padding:1px 8px;border:1px solid var(--border);color:var(--text-secondary);background:var(--surface-2)}
.badge.phase{border-color:var(--key-border);color:var(--key-text);background:var(--key-bg)}
.badge.hold,.badge.label{border-color:var(--warn-border);color:var(--warning);background:var(--warn-bg)}
.t-dot{width:9px;height:9px;border-radius:50%;display:inline-block}
.title{margin-top:3px;color:var(--text-body);font-size:13px}
.ladder{display:flex;gap:3px;margin-top:5px}.ladder span{font-size:10.5px;border-radius:4px;padding:0 5px;border:1px solid var(--border)}
.ladder .ok{background:var(--ok-bg);border-color:var(--ok-border);color:var(--good)}.ladder .no{color:var(--text-secondary);opacity:.7}
.ladder .unk{color:var(--text-secondary);border-style:dashed}
details.lane{margin:8px 0;border:1px solid var(--border);border-radius:8px;background:var(--surface-2)}
details.lane>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;padding:7px 10px;
border-left:5px solid var(--lane);background:var(--surface-3);user-select:none}
details.lane>summary::-webkit-details-marker{display:none}
details.lane>summary::before{content:"▸";color:var(--text-secondary);font-size:11px;transition:transform .15s}
details.lane[open]>summary::before{transform:rotate(90deg)}
details.lane .ename{font-weight:650;font-size:13px;color:var(--text-primary)}
details.lane .enote{font-size:11px;color:var(--text-secondary)}
details.lane .count{margin-left:auto;min-width:22px;text-align:center;font-size:12px;font-weight:650;border-radius:10px;
padding:0 8px;background:var(--lane);color:var(--count-text)}
details.lane .count.zero{background:var(--axis);color:var(--text-secondary)}
details.lane .body{padding:2px 8px 6px}
.empty{color:var(--text-secondary);opacity:.8;font-size:12px;padding:2px 0 4px}
table.t{width:100%;border-collapse:collapse;background:var(--surface-1);border:1px solid var(--border);border-radius:10px}
table.t th,table.t td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--axis);font-size:13px;vertical-align:top}
table.t th{font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--text-secondary);background:var(--surface-2)}
.st-ok{color:var(--good)}.st-wait{color:var(--warning)}.st-fail{color:var(--critical)}
.strip{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px}
.box{min-width:92px;background:var(--surface-1);border:1px solid var(--border);border-radius:8px;padding:6px 8px}
.box .c{font-size:10px;color:var(--text-secondary);text-transform:uppercase;letter-spacing:1px}
.box .n{font-size:22px;font-weight:650}.box .d{font-size:11px;color:var(--text-secondary)}
.box.bn{border-color:var(--warn-border);background:var(--warn-bg)}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:14px}
.chart{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:12px 14px}
.chart h4{margin:0 0 2px;font-size:14px}.chart .q{font-size:12px;color:var(--text-secondary);margin-bottom:6px}
.legend{display:flex;gap:12px;font-size:12px;color:var(--text-secondary);margin:4px 0}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px}
details{margin-top:6px;font-size:12px}details summary{cursor:pointer;color:var(--text-secondary)}
svg text{font:11px system-ui,sans-serif;fill:var(--text-secondary)}
svg text.v{fill:var(--text-body)}
svg line.ax{stroke:var(--axis)}
@media (min-width:980px){.chart.wide{grid-column:span 2}}
.rings{display:block;max-width:620px;margin:0 auto}.rings+.q{text-align:center}
.rings polyline{fill:none;stroke:var(--text-secondary);stroke-opacity:.6}
.rings .on{fill:#111}.rings .sum{font-size:17px;font-weight:650;fill:var(--text-primary)}
.hidden{display:none!important}
.tabs{display:flex;flex-wrap:wrap;align-items:flex-end;gap:0 18px;border-bottom:1px solid var(--border);margin:6px 0 16px}
.tabs button{background:none;border:0;border-bottom:3px solid transparent;margin-bottom:-1px;padding:9px 14px;font:inherit;
font-weight:600;color:var(--text-secondary);cursor:pointer}
.tabs button:hover{color:var(--text-primary)}
.tabs button[aria-selected="true"]{color:var(--text-primary);border-bottom-color:var(--accent)}
.tabs button:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:6px}
.tabs .search{flex:0 1 420px;margin:0 0 8px auto}.tabs .search input{flex:1;min-width:0}
[role=tabpanel] .tiles{margin-bottom:14px}
.badge.blocked{border-color:var(--crit-border);color:var(--critical);background:var(--crit-bg);font-weight:650}
.card.blocked{border-color:var(--crit-border);border-left:4px solid var(--critical);background:var(--crit-bg)}
.items table.t{table-layout:fixed;border:0;margin:2px 0}
.items .age{width:104px}.items .who{width:170px}.items .pr{width:84px}
.item{cursor:pointer}.item:hover{background:var(--surface-2)}
.item:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
.item .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.item .detail{color:var(--text-secondary)}.blocked .detail{color:var(--critical)}
.steps{display:flex;gap:2px;margin-top:3px}
.steps span{flex:0 1 20px;height:14px;display:flex;align-items:center}
.steps span::before{content:"";flex:1;height:6px;border-radius:3px;background:var(--border)}
.steps .done::before{background:var(--good)}
.steps .now::before{height:12px;background:var(--lane)}
.steps .unknown::before{background:none;outline:1px dashed var(--text-secondary);outline-offset:-1px}
@media (max-width:800px){.items table.t,.items tbody,.items tr,.items td{display:block}
.items tr:not(.item),.items td:empty{display:none}.items table.t td{border:0;padding:3px 10px}
.items .item{border-bottom:1px solid var(--axis);padding:6px 0}
.items td:nth-child(3)::before{content:"At this step: "}.items td:nth-child(4)::before{content:"Waits for: "}}
[data-tip]{position:relative}
[data-tip]:hover::after,[data-tip]:focus-visible::after{content:attr(data-tip);position:absolute;left:0;top:calc(100% + 6px);
z-index:30;width:max-content;max-width:300px;white-space:normal;background:var(--tip-bg);color:var(--tip-text);
padding:6px 9px;border-radius:6px;font:400 12px/1.4 system-ui,sans-serif;letter-spacing:0;text-transform:none;
box-shadow:var(--shadow);pointer-events:none}
.ladder [data-tip]:hover::after{left:50%;transform:translateX(-50%)}
.card[data-key]{cursor:pointer;transition:border-color .12s,box-shadow .12s}
.card[data-key]:hover,.card[data-key]:focus-visible{border-color:var(--accent);box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 25%,transparent);outline:none}
.pop{position:fixed;inset:0 0 0 auto;margin:0;height:100vh;width:min(460px,92vw);max-height:none;border:0;
border-left:1px solid var(--border);background:var(--surface-1);color:var(--text-primary);padding:18px 20px;
box-shadow:var(--shadow);overflow:auto}
.pop::backdrop{background:rgba(10,16,26,.35)}
.pop h3{margin:6px 0 2px;font-size:17px}.pop .meta{color:var(--text-secondary);font-size:12px;margin-bottom:10px}
.pop h4{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--text-secondary);margin:16px 0 6px}
.pop table{width:100%;border-collapse:collapse}.pop td{padding:4px 6px;border-bottom:1px solid var(--axis);font-size:13px;vertical-align:top}
.pop td:first-child{color:var(--text-secondary);width:38%}
.pop .close{position:absolute;right:14px;top:12px;background:transparent;border:1px solid var(--border);color:var(--text-secondary);
border-radius:6px;cursor:pointer;padding:2px 8px}
"""

SCRIPT = """
(function(){
  var tabs=[].slice.call(document.querySelectorAll('[role=tab]'));
  function show(tab){tabs.forEach(function(t){var on=t===tab; t.setAttribute('aria-selected',on); t.tabIndex=on?0:-1;
    document.getElementById(t.getAttribute('aria-controls')).hidden=!on;});}
  tabs.forEach(function(t,i){
    t.addEventListener('click',function(){show(t);});
    t.addEventListener('keydown',function(ev){
      var step={ArrowRight:1,ArrowLeft:-1}[ev.key]; if(!step) return;
      var next=tabs[(i+step+tabs.length)%tabs.length]; show(next); next.focus();});
  });
})();
(function(){
  var payload=JSON.parse(document.getElementById('sf-data').textContent), pop=document.getElementById('pop');
  var data=payload.items, JIRA=payload.meta.links.jira, PRURL=payload.meta.links.pr, ENV=payload.meta.envs;
  function e(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function d(t){return t?e(t.slice(0,10)):'–';}
  function row(k,v){return v?'<tr><td>'+k+'</td><td>'+v+'</td></tr>':'';}
  function open(key){
    var c=data[key]; if(!c) return;
    var h='<button class="close" type="button" data-close>Esc ✕</button>';
    h+='<a class="key" target="_blank" rel="noopener" href="'+JIRA+e(c.key)+'">'+e(c.key)+'</a>';
    h+='<h3>'+e(c.title)+'</h3><div class="meta">'+e(c.type)+(c.status?' · '+e(c.status):'')+'</div>';
    if(c.blocked) h+='<div class="banner crit">⛔ Blocked: '+e(c.blocked)+'</div>';
    h+='<table>';
    var LN=payload.meta.lanes;
    h+=row('Station',e(c.station||(c.lane?'Release · '+(LN[c.lane]||c.lane):'Queue')));
    h+=row('Acceptance',e(c.acceptance));h+=row('Created',d(c.created));
    h+=row('Merged into',e((c.mergedInto||[]).join(', ')));h+=row('Merged at',c.mergedAt?d(c.mergedAt):'');
    h+=row('Integrated in',e((c.integratedIn||[]).join(', ')));
    h+=row('Labels',e((c.labels||[]).join(', ')));h+='</table>';
    if(c.environments&&c.mergedInto&&c.mergedInto.length){h+='<h4>Environments</h4><table>';
      ENV.forEach(function(p){var s=c.environments[p[0]];var l=(c.landedAt||{})[p[0]];
        h+=row(p[1],s==='yes'?'✓ landed '+d(l):(s==='no'?'– not yet':'? unknown'));});h+='</table>';}
    if(c.bundles&&c.bundles.length){h+='<h4>speccen bundles</h4><table>';
      c.bundles.forEach(function(b){h+=row('Phase '+('0'+b.phase).slice(-2)+' · '+e(b.mode),e(b.bundle)+'<br>'+e(b.phaseStatus)+(b.pendingArchitectAction?'<br>'+e(b.pendingArchitectAction):''));});h+='</table>';}
    if(c.prs&&c.prs.length){h+='<h4>Pull requests</h4><table>';
      c.prs.forEach(function(p){h+=row('<a target="_blank" rel="noopener" href="'+PRURL+p.id+'">PR '+p.id+'</a>',e(p.status)+' → '+e(p.target)+(p.isDraft?' (draft)':''));});h+='</table>';}
    if(c.branches&&c.branches.length){h+='<h4>Branches</h4><div>'+c.branches.map(e).join('<br>')+'</div>';}
    if(c.labelCheck&&c.labelCheck.length){h+='<h4>Label checks</h4><div>'+c.labelCheck.map(e).join('<br>')+'</div>';}
    pop.innerHTML=h;
    if(pop.showPopover){pop.showPopover();}else{pop.style.display='block';}
  }
  document.addEventListener('click',function(ev){
    if(ev.target.closest('[data-close]')){ if(pop.hidePopover) pop.hidePopover(); else pop.style.display='none'; return; }
    if(ev.target.closest('a,button,summary')) return;
    var c=ev.target.closest('[data-key]'); if(c) open(c.getAttribute('data-key'));
  });
  document.addEventListener('keydown',function(ev){
    if(ev.key!=='Enter'||ev.target.closest('a,button,summary')) return; var c=ev.target.closest('[data-key]');
    if(c){ev.preventDefault();open(c.getAttribute('data-key'));}
  });
})();
(function(){
  var order=['auto','light','dark'], names={auto:'Auto',light:'Light',dark:'Dark'};
  function stored(t){ try{ return t?localStorage.setItem('sf-theme',t):localStorage.getItem('sf-theme'); }catch(refused){ return null; } }
  var btn=document.getElementById('theme'), saved=stored()||'auto';
  function apply(t){ if(t==='auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme',t); btn.textContent='◐ '+names[t]; }
  apply(saved);
  btn.addEventListener('click',function(){ saved=order[(order.indexOf(saved)+1)%3];
    stored(saved); apply(saved); });
})();
document.getElementById('search').addEventListener('input',function(e){
  var q=e.target.value.trim().toLowerCase();
  document.querySelectorAll('[data-search]').forEach(function(el){
    el.classList.toggle('hidden', q && el.getAttribute('data-search').indexOf(q)<0);
  });
  if(q){document.querySelectorAll('details.lane').forEach(function(d){
    if(d.querySelector('[data-search]:not(.hidden)')) d.open=true;
  });}
});
"""


def esc(value):
    return html.escape("" if value is None else str(value))


def _date(value):
    return esc(value[:10]) if value else "–"


def type_dot(typ):
    slot = TYPE_SLOT.get(typ)
    color = f"var(--series-{slot})" if slot else "var(--text-secondary)"
    return f'<span class="t-dot" style="background:{color}" title="{esc(typ)}"></span>'


def key_chip(key, in_jira=True):
    if not key:
        return ""
    return f'<a class="key" href="{JIRA}{esc(key)}" target="_blank" rel="noopener">{esc(key)}</a>'


LADDER_TIP = {"yes": "landed {date} (the first deploy that contains it)",
              "no": "not landed: the last successful deploy does not contain it",
              "unknown": "unknown: no deploy data, or the commit is outside the 90-day git history"}


def ladder(envs, landed=None):
    cells = []
    for env in ENV_ORDER:
        state = envs.get(env, "unknown")
        mark, cls = LADDER[state]
        tip = f"{ENV_LABEL.get(env, env)}: " + LADDER_TIP[state].format(date=_date((landed or {}).get(env)))
        cells.append(f'<span class="{cls}" data-tip="{esc(tip)}">{esc(ENV_LABEL.get(env, env))} {mark}</span>')
    return '<div class="ladder">' + "".join(cells) + "</div>"


def card(c, extra=""):
    search = esc(f"{c['key']} {c['title']}".lower())
    badges = [f'<span class="badge">{esc(c["type"])}</span>']
    if c.get("station"):
        badges.append(f'<span class="badge phase">{esc(c["station"])}</span>')
    if c.get("acceptance"):
        badges.append(f'<span class="badge">{esc(c["acceptance"])}</span>')
    blocked = c.get("blocked")
    if blocked:
        badges.insert(0, '<span class="badge blocked">⛔ Blocked</span>')
    if c.get("onHold"):
        badges.append('<span class="badge hold">⏸ On hold</span>')
    for problem in c.get("labelCheck", []):
        badges.append(f'<span class="badge label" title="{esc(problem)}">⚠ label out of date</span>')
    if not c.get("inJira", True):
        badges.append('<span class="badge" title="not in the Jira data set">not in Jira data</span>')
    mark = f'<div class="card blocked" data-tip="{esc("Blocked: " + blocked)}"' if blocked else '<div class="card"'
    return (f'{mark} data-search="{search}" data-key="{esc(c["key"])}" tabindex="0" role="button" '
            f'aria-label="Details of {esc(c["key"])}{", blocked" if blocked else ""}"><div class="row">{type_dot(c["type"])}{key_chip(c["key"])}'
            f'{"".join(badges)}</div><div class="title">{esc(c["title"])}</div>{extra}</div>')


def board(snap):
    cols = snap["columns"]
    backlog_n = sum(len(v) for v in cols["backlog"].values())
    out = ['<section class="board">']
    # Backlog
    hint = "grouped by label" if snap["labelsInUse"] else "grouped by type · pipeline labels not in Jira yet"
    out.append(f'<div class="col"><h3>Queue <span>({backlog_n}) · {hint}</span></h3>')
    for group, cards in cols["backlog"].items():
        out.append(f'<div class="grp">{esc(group)} · {len(cards)}</div>')
        out.extend(card(c) for c in cards)
    if not backlog_n:
        out.append('<div class="empty">Nothing waiting.</div>')
    out.append("</div>")
    # Iteration
    out.append(f'<div class="col"><h3>Iteration <span>({len(cols["iteration"])})</span></h3>')
    out.extend(card(c) for c in sorted(cols["iteration"], key=lambda c: c["station"]))
    if not cols["iteration"]:
        out.append('<div class="empty">No work in progress in this period.</div>')
    out.append("</div>")
    # Release
    total = sum(len(v) for v in cols["release"].values())
    out.append(f'<div class="col"><h3>Release <span>({total})</span></h3>')
    for lane in ["MERGED"] + ENV_ORDER:
        cards = cols["release"].get(lane, [])
        note = LANE_NOTE.get(lane, "")
        is_open = " open" if cards else ""
        zero = " zero" if not cards else ""
        out.append(f'<details class="lane"{is_open} style="--lane:var(--lane-{LANE_INDEX.get(lane, 6)})"><summary data-tip="{esc(LANE_TIP.get(lane, ""))}">'
                   f'<span class="ename">{esc(ENV_LABEL.get(lane, lane))}</span><span class="enote">{esc(note)}</span>'
                   f'<span class="count{zero}">{len(cards)}</span></summary><div class="body">')
        out.extend(card(c, ladder(c["environments"], c.get("landedAt"))) for c in cards)
        if not cards:
            out.append('<div class="empty">Nothing landed here in this period.</div>')
        out.append("</div></details>")
    out.append("</div></section>")
    return "".join(out)


def steps_bar(steps):
    """One segment per step. Its tooltip names it; the label gives the whole route in words."""
    if not steps:
        return ""
    route = [(word, [name for name, status in steps if status == key]) for key, word in STEP_WORD.items()]
    spoken = ". ".join(f"{word}: {', '.join(names)}" for word, names in route if names)
    return f'<div class="steps" role="img" aria-label="{esc(spoken)}">' + "".join(
        f'<span class="{status}" data-tip="{esc(name)}: {STEP_WORD[status].lower()}"></span>' for name, status in steps) + "</div>"


def _age(days):
    if days is None:
        return "–"
    return "&lt; 1 day" if days < 1 else "1 day" if round(days) == 1 else f"{round(days)} days"


def item_row(i):
    badges = [f'<span class="badge">{esc(i["type"])}</span>']
    if i["acceptance"]:
        badges.append(f'<span class="badge">{esc(i["acceptance"])}</span>')
    if i["onHold"]:
        badges.append('<span class="badge hold">⏸ On hold</span>')
    detail = esc(_clip(i["detail"], 120))  # the standard sentences of the workflow fit
    if len(i["detail"]) > 120:
        detail = f'<span data-tip="{esc(i["detail"])}">{detail}</span>'
    link = f'<a href="{PR}{i["pr"]}" target="_blank" rel="noopener">PR {i["pr"]}</a>' if i["pr"] else ""
    return (f'<tr class="item" data-search="{esc((i["key"] + " " + i["title"]).lower())}" data-key="{esc(i["key"])}" tabindex="0">'
            f'<td><div class="row">{type_dot(i["type"])}{key_chip(i["key"])}{"".join(badges)}</div>'
            f'<div class="title">{esc(i["title"])}</div></td>'
            f'<td><b>{esc(i["step"])}</b> <span class="detail">{detail}</span>{steps_bar(i["steps"])}</td>'
            f'<td>{_age(i["ageDays"])}</td><td>{esc(", ".join(i["waitingOn"])) or "–"}</td><td>{link}</td></tr>')


def work_items(snap):
    """The second view: every item of the board as a row, grouped by the state it is in."""
    groups = {state: [i for i in snap["items"] if i["state"] == state] for state, *_ in STATES}
    out = [_tiles([(label, len(groups[state]), note, tip) for state, label, _, _, _, note, tip in STATES]), '<div class="items">']
    for state, label, icon, color, is_open, note, tip in STATES:
        rows = groups[state]
        out.append(f'<details class="lane"{" open" if rows and is_open else ""} style="--lane:var({color})">'
                   f'<summary data-tip="{esc(tip)}"><span class="ename">{icon} {label}</span><span class="enote">{note}</span>'
                   f'<span class="count{"" if rows else " zero"}">{len(rows)}</span></summary><div class="body {state}">')
        if rows:
            out.append('<table class="t"><tr><th>Item</th><th>Where it stands</th><th class="age">At this step</th>'
                       '<th class="who">Waits for</th><th class="pr"></th></tr>'
                       + "".join(item_row(i) for i in rows) + "</table>")
        else:
            out.append('<div class="empty">Nothing here.</div>')
        out.append("</div></details>")
    return "".join(out) + "</div>"


def kpi_tiles(snap):
    k = snap["kpis"]
    tiles = [("Queue", k["backlog"], "items waiting",
              "Not started: in the active or next sprint, or carrying a ready-label, with no bundle, branch or PR yet."),
             ("Iteration", k["iteration"], "in progress",
              "Work in the period: a speccen bundle, a branch, an open PR, or merged into a sprint or stream branch."),
             ("Released", k["released"], "reached an environment",
              f"Merged into {INTEGRATION}, and deployed to at least one environment, in the period."),
             (f"On {PRD_LABEL}", k["onPrd"], "in production",
              f"Items whose first deploy to {PRD_LABEL}"
              + (f" (or {', '.join(AFTER_LABELS)}, after it)" if AFTER_LABELS else "") + " happened in the period.")]
    return _tiles(tiles)


def _tiles(tiles):
    return '<div class="tiles">' + "".join(
        f'<div class="tile" data-tip="{esc(t)}" tabindex="0"><div class="lab">{esc(a)}</div><div class="num">{esc(b)}</div>'
        f'<div class="unit">{esc(c)}</div></div>' for a, b, c, t in tiles) + "</div>"


def velocity_tiles(snap):
    k = snap["kpis"]

    def fmt(v, unit=""):
        return "–" if v is None else f"{v}{unit}"
    tiles = [("Completed", fmt(k["completed"]), f"merged into {INTEGRATION}",
              "Jira items merged into an integration branch in the period (PR completion time)."),
             (f"{PRD_LABEL} deploys", fmt(k["prdDeploys"]), "in the period",
              f"Successful deploy stages to {PRD_LABEL} that finished in the period."),
             ("Lead time", fmt(k["leadTimeDays"], " d"), "median, created → merged",
              "Median days from Jira creation to the merge, for items merged in the period."),
             (f"Merge → {PRD_LABEL}", fmt(k["mergeToPrdDays"], " d"), "median",
              f"Median days from merge to the first {PRD_LABEL} deploy that contains the item."),
             ("Deploys OK", fmt(k["deploySuccessRate"], " %"), "succeeded / finished stages",
              "Share of deploy stages that succeeded, of those that finished (succeeded or failed) in the period."),
             ("Agentic share", fmt(k["agenticShare"], " %"), "commits co-authored by Claude",
              "Commits in the period with a 'Co-Authored-By: Claude' trailer, of all commits on the tracked branches.")]
    return _tiles(tiles)


def needs_team(snap):
    rows = snap["needsTeam"]
    if not rows:
        return '<div class="empty">Nobody is being waited on.</div>'
    out = ['<table class="t"><tr><th>Item</th><th>Waiting on</th><th>Who</th></tr>']
    for n in rows:
        link = n.get("link", "")
        what = esc(n["what"])
        if link.startswith("pr:"):
            what = f'<a href="{PR}{esc(link[3:])}" target="_blank" rel="noopener">{what}</a>'
        out.append(f'<tr data-search="{esc(((n.get("key") or "") + " " + n["title"]).lower())}">'
                   f'<td>{key_chip(n.get("key"))} {esc(n["title"])}</td><td>{what}</td><td data-tip="Who the item waits for now">{esc(", ".join(n["who"]))}</td></tr>')
    out.append("</table>")
    return "".join(out)


STATE_TIP = {
    "ready": "Both the software build and the data release are there: testing can start.",
    "failed": "The latest software or data stage for this environment failed.",
    "waits for software": "The latest software stage is still pending, running or waiting for approval.",
    "waits for data": "The latest data stage is still pending, running or waiting for approval.",
    "no data": "No successful software and data stage found in the look-back window.",
}


def release_cycle(snap):
    rc = snap["releaseCycle"]
    head = f"Sprint {esc(rc['sprint'])}"
    task = rc.get("releaseTask")
    if task:
        head += (f' · latest release task {key_chip(task["key"])} {esc(task["title"])} · '
                 f'{task["done"]}/{task["total"]} steps done')
    state_cls = {"ready": ("st-ok", "✓ ready to test"), "failed": ("st-fail", "✗ failed"),
                 "waits for software": ("st-wait", "⏳ waits for software"),
                 "waits for data": ("st-wait", "⏳ waits for data"), "no data": ("", "–")}
    out = [f'<div class="q">{head}</div><table class="t"><tr><th>Environment</th><th>Software build</th>'
           '<th>Data release</th><th>State</th></tr>']
    for r in rc["rows"]:
        sw = f'{esc(r["software"]["run"])} · {_date(r["software"]["finished"])}' if r["software"] else "–"
        dt = f'{esc(r["data"]["run"])} · {_date(r["data"]["finished"])}' if r["data"] else "–"
        if r.get("softwareLatest") in ("waitingForApproval", "pending", "inProgress"):
            sw += f' <span class="st-wait">⏳ {esc(r["softwareLatest"])}</span>'
        cls, text = state_cls.get(r["state"], ("", r["state"]))
        if "sameWindow" in r:
            text += " · same window ✓" if r["sameWindow"] else ' · <span class="st-wait">⚠ not the same window</span>'
        out.append(f'<tr><td data-tip="{esc(LANE_TIP.get(r["env"], ""))}">{esc(r["label"])}</td><td>{sw}</td><td>{dt}</td>'
                   f'<td class="{cls}" data-tip="{esc(STATE_TIP.get(r["state"], ""))}">{text}</td></tr>')
    out.append("</table>")
    return "".join(out)


def _box_tip(b, label):
    tip = f"{b['count']} item(s) in {b['column']} · {label} now"
    if b.get("medianDays") is not None:
        tip += f", median {b['medianDays']} days at this station"
    if b.get("bottleneck"):
        tip += ". Bottleneck: the most items waiting outside the Queue."
    return tip


def pipeline_strip(snap):
    boxes = []
    for b in snap["pipeline"]:
        label = ENV_LABEL.get(b["stage"], b["stage"])
        days = f'<div class="d">{b["medianDays"]} d median</div>' if b.get("medianDays") is not None else ""
        boxes.append(f'<div class="box{" bn" if b.get("bottleneck") else ""}" data-tip="{esc(_box_tip(b, label))}" tabindex="0">'
                     f'<div class="c">{esc(b["column"])}</div><div>{esc(label)}</div><div class="n">{b["count"]}</div>'
                     f'{days}{"<div class=d>⚠ bottleneck</div>" if b.get("bottleneck") else ""}</div>')
    return '<div class="strip">' + "".join(boxes) + "</div>"


# ── charts (inline SVG, one axis each, hover = <title>) ─────────────────────

def _axis_max(values):
    top = max(values + [1])
    step = 1 if top <= 5 else 2 if top <= 10 else 5 if top <= 25 else 10 if top <= 50 else 50
    return ((top + step - 1) // step) * step, step


def bar_chart(categories, series, w=520, h=220):
    """series: [(name, slot, [values per category])] stacked; 2px surface gap between segments."""
    totals = [sum(s[2][i] for s in series) for i in range(len(categories))]
    top, step = _axis_max(totals)
    left, bottom, right, topm = 34, 26, 8, 10
    pw, ph = w - left - right, h - bottom - topm
    bw = pw / max(len(categories), 1) * 0.56
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for v in range(0, top + 1, step):
        y = topm + ph - ph * v / top
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y:.1f}" y2="{y:.1f}" class="ax"/>'
                   f'<text x="{left - 6}" y="{y + 4:.1f}" text-anchor="end">{v}</text>')
    for i, cat in enumerate(categories):
        x = left + pw * (i + 0.5) / len(categories) - bw / 2
        y = topm + ph
        for name, slot, values in series:
            v = values[i]
            if not v:
                continue
            hh = ph * v / top
            out.append(f'<rect x="{x:.1f}" y="{y - hh:.1f}" width="{bw:.1f}" height="{max(hh - 2, 1):.1f}" rx="3" '
                       f'fill="var(--series-{slot})"><title>{esc(cat)} · {esc(name)}: {v}</title></rect>')
            y -= hh
        out.append(f'<text x="{x + bw / 2:.1f}" y="{h - 8}" text-anchor="middle">{esc(cat)}</text>')
        if totals[i]:
            out.append(f'<text x="{x + bw / 2:.1f}" y="{y - 4:.1f}" text-anchor="middle" class="v">{totals[i]}</text>')
    out.append("</svg>")
    return "".join(out)


def heatmap(rows, cols, values, w=520):
    cell_w, cell_h, left, topm = (w - 90) / max(len(cols), 1), 26, 84, 18
    top = max([v for row in values for v in row] + [1])
    h = topm + cell_h * len(rows) + 6
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for j, c in enumerate(cols):
        out.append(f'<text x="{left + cell_w * (j + 0.5):.1f}" y="12" text-anchor="middle">{esc(c)}</text>')
    for i, r in enumerate(rows):
        y = topm + cell_h * i
        out.append(f'<text x="{left - 8}" y="{y + 17}" text-anchor="end">{esc(r)}</text>')
        for j, c in enumerate(cols):
            v = values[i][j]
            # sequential: one hue (blue), light → dark
            alpha = 0.08 + 0.85 * (v / top) if v else 0
            fill = f"rgba(var(--heat-rgb),{alpha:.2f})" if v else "var(--heat-empty)"
            out.append(f'<rect x="{left + cell_w * j + 1:.1f}" y="{y + 1}" width="{cell_w - 2:.1f}" height="{cell_h - 2}" '
                       f'rx="4" fill="{fill}"><title>{esc(r)} · {esc(c)}: {v} deploys</title></rect>')
            if v:
                out.append(f'<text x="{left + cell_w * (j + 0.5):.1f}" y="{y + 17}" text-anchor="middle" '
                           f'class="v" style="{"fill:#fff" if alpha > 0.5 else ""}">{v}</text>')
    out.append("</svg>")
    return "".join(out)


def hbar_chart(labels, values, unit="d", w=520, slot=1):
    vals = [v or 0 for v in values]
    top, _ = _axis_max([int(v) + 1 for v in vals])
    left, row = 110, 26
    h = row * len(labels) + 8
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 4 + row * i
        out.append(f'<text x="{left - 8}" y="{y + 15}" text-anchor="end">{esc(lab)}</text>')
        if v is None:
            out.append(f'<text x="{left + 4}" y="{y + 15}">no data yet</text>')
            continue
        bw = (w - left - 50) * v / top
        out.append(f'<rect x="{left}" y="{y + 4}" width="{max(bw, 2):.1f}" height="14" rx="3" fill="var(--series-{slot})">'
                   f'<title>{esc(lab)}: {v} {unit}</title></rect>'
                   f'<text x="{left + bw + 6:.1f}" y="{y + 15}" class="v">{v} {unit}</text>')
    out.append("</svg>")
    return "".join(out)


def _clip(text, n):
    return text if len(text) <= n else text[:n - 1] + "…"


def short_station(name):
    if name.startswith("Integrated in "):
        return "Integrated · " + name.rsplit("/", 2)[-2 if name.endswith("/main") else -1]
    return name


def scatter(points, stations, w=520, h=220):
    left, bottom, topm = 176, 24, 8
    ph = h - bottom - topm
    row = ph / max(len(stations), 1)
    top, step = _axis_max([int(p["ageDays"] or 0) + 1 for p in points] or [1])
    pw = w - left - 14
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    for i, s in enumerate(stations):
        y = topm + row * (i + 0.5)
        out.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{esc(_clip(short_station(s), 26))}<title>{esc(s)}</title></text>'
                   f'<line x1="{left}" x2="{w - 14}" y1="{y:.1f}" y2="{y:.1f}" class="ax"/>')
    for v in range(0, top + 1, step):
        x = left + pw * v / top
        out.append(f'<text x="{x:.1f}" y="{h - 6}" text-anchor="middle">{v}d</text>')
    for p in points:
        if p["ageDays"] is None:
            continue
        i = stations.index(p["station"])
        x, y = left + pw * p["ageDays"] / top, topm + row * (i + 0.5)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="var(--series-1)" stroke="var(--surface-1)" stroke-width="2">'
                   f'<title>{esc(p["key"])} · {esc(p["station"])} · {p["ageDays"]} days</title></circle>')
    out.append("</svg>")
    return "".join(out)


def flow(snap, w=520, h=150):
    k = snap["kpis"]
    steps = [("Queue", k["backlog"]), ("Iteration", k["iteration"]),
             ("Release", k["released"] + len(snap["columns"]["release"]["MERGED"])), (f"On {PRD_LABEL}", k["onPrd"])]
    top = max([v for _, v in steps] + [1])
    bw, gap = 90, (w - 4 * 90) / 3
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">']
    prev = None
    for i, (name, v) in enumerate(steps):
        x = i * (bw + gap)
        bh = max(110 * v / top, 3)
        y = 10 + (110 - bh) / 2
        if prev:
            px, py, ph = prev
            out.append(f'<path d="M{px + bw},{py} L{x},{y} L{x},{y + bh} L{px + bw},{py + ph} Z" fill="var(--flow-band)"/>')
        out.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="var(--series-1)">'
                   f'<title>{name}: {v}</title></rect>'
                   f'<text x="{x + bw / 2}" y="{h - 14}" text-anchor="middle" class="v">{name} · {v}</text>')
        prev = (x, y, bh)
    out.append("</svg>")
    return "".join(out)


# ── the time chart: three rings around the total ─────────────────────────────

def _hours(minutes):
    return f"{round(minutes / 60, 1):g} h" if minutes > 2 or not minutes else "<0.1 h"


def _percent(part, whole):
    return f"{int(100 * part / whole + .5)}%" if 100 * part >= whole else "<1%"


def _on_circle(cx, cy, radius, turn):
    """A point on a circle. `turn` goes clockwise; 0 and 1 are at the top."""
    return cx + radius * math.sin(math.tau * turn), cy - radius * math.cos(math.tau * turn)


def _slice_path(cx, cy, inner, outer, start, end):
    """A piece of a ring, 2 units away from its neighbors; a thin piece keeps two thirds of its width.

    Each edge is drawn in two arcs, because one arc cannot be a full circle.
    """
    share, middle = end - start, (start + end) / 2
    o, i = (min(1 / (math.tau * radius), share / 6) if share < 1 else 0 for radius in (outer, inner))
    a, b, c, d, e, f = ("{:.2f},{:.2f}".format(*_on_circle(cx, cy, *point)) for point in (
        (outer, start + o), (outer, middle), (outer, end - o), (inner, end - i), (inner, middle), (inner, start + i)))
    out, back = f"A{outer},{outer} 0 0 1", f"A{inner},{inner} 0 0 0"
    return f"M{a} {out} {b} {out} {c} L{d} {back} {e} {back} {f} Z"


def _fits(lines, inner, outer, start, end):
    """Whether lines of text in the middle of a slice stay inside it, by the estimated size of the text."""
    x, y = _on_circle(0, 0, (inner + outer) / 2, (start + end) / 2)
    half_w, half_h = max(28, 5 * max(map(len, lines))) / 2, (13 * len(lines) - 5) / 2
    corners = [(x + i * half_w, y + j * half_h) for i in (-1, 1) for j in (-1, 1)]
    return all(inner - 4 <= math.hypot(*c) <= outer + 4 and start <= math.atan2(c[0], -c[1]) / math.tau % 1 <= end
               for c in corners)


def _spread(wanted, low, high, gap=13):
    """Heights between `low` and `high`, at least `gap` apart and together as close as possible to the `wanted` ones."""
    groups = []  # [mean, size] of names that touch and move together, each height taken without the gaps before it
    for i, y in enumerate(wanted):
        groups.append([y - i * gap, 1])
        while len(groups) > 1 and groups[-2][0] > groups[-1][0]:
            mean, size = groups.pop()
            groups[-1] = [(groups[-1][0] * groups[-1][1] + mean * size) / (groups[-1][1] + size), groups[-1][1] + size]
    last = high - gap * (len(wanted) - 1)
    heights = [min(max(mean, low), last) for mean, size in groups for _ in range(size)]
    return [y + i * gap for i, y in enumerate(heights)]


def _names_outside(turns, texts, cx, cy, edge, h):
    """The name beside each outer slice, on its own side of the ring; a line leads to a name that had to move."""
    out = [""] * len(turns)
    for side, anchor in ((1, "start"), (-1, "end")):
        own = sorted((_on_circle(cx, cy, edge + 8, t)[1], n) for n, t in enumerate(turns) if (t < .5) == (side == 1))
        for y, (wanted, n) in zip(_spread([y for y, _ in own], 8, h - 8), own):
            clear = math.sqrt(max(0, (edge + 4) ** 2 - max(0, abs(y - cy) - 5) ** 2))  # of the ring, at this height
            x = cx + side * max(6, clear, abs(_on_circle(0, 0, edge + 8, turns[n])[0]))
            if abs(y - wanted) > 3:
                points = (_on_circle(cx, cy, edge + 1, turns[n]), _on_circle(cx, cy, edge + 5, turns[n]), (x - side * 3, y))
                out[n] = '<polyline points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py in points) + '"/>'
            out[n] += f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="{anchor}" class="v">{esc(texts[n])}</text>'
    return out


def doughnut(minutes, w=520, h=352):
    """The svg, and a legend when a name does not fit in its slice. `minutes`: {issue type: {mode: minutes}}.

    Every slice lies directly outside the slice it is a part of: bug or not, then the issue type, then the mode.
    """
    cx, cy = w / 2, h / 2
    own = {typ: sum(minutes[typ].values()) for typ in TIME_NAME}
    total = sum(own.values())
    color = {typ: f"var(--series-{TYPE_SLOT[typ]})" for typ in TIME_NAME}
    rings = ([("Bugs", own["Bug"], color["Bug"], 1, ""), ("Non-bugs", total - own["Bug"], "var(--text-secondary)", .3, "")],
             [(name, own[typ], color[typ], 1, "") for typ, name in TIME_NAME.items()],
             [(f"{name} · {mode.capitalize()}", m, color[typ], MODE_SHADE[mode], f" · {_percent(m, own[typ])} of {typ.lower()} time")
              for typ, name in TIME_NAME.items() for mode, m in minutes[typ].items()])
    out, colors, unnamed = [], {}, False
    for (inner, outer), ring in zip(RINGS, rings):
        ring, start, spans = [s for s in ring if s[1]], 0, []
        for _, m, *_ in ring:
            spans.append((start / total, (start + m) / total))
            start += m
        texts = [name.split(" · ")[-1] for name, *_ in ring]
        if outer == RINGS[-1][1]:
            labels = _names_outside([(a + b) / 2 for a, b in spans], [f"{t} {_percent(s[1], total)}" for t, s in zip(texts, ring)],
                                    cx, cy, outer, h)
        else:
            labels = []
            for text, (_, m, fill, shade, _), span in zip(texts, ring, spans):
                colors[text] = f"background:{fill};opacity:{shade}"
                lines = text.replace("-", "- ").split() + [_percent(m, total)]
                if _fits(lines, inner, outer, *span):
                    x, y = _on_circle(cx, cy, (inner + outer) / 2, sum(span) / 2)
                    labels.append(f'<text text-anchor="middle" class="{"on" if shade == 1 else "v"}">' + "".join(
                        f'<tspan x="{x:.1f}" y="{y + 4 + 13 * (i - (len(lines) - 1) / 2):.1f}">{esc(line)}</tspan>'
                        for i, line in enumerate(lines)) + "</text>")
                else:
                    labels.append("")
                    unnamed = True
        for (name, m, fill, shade, of_type), span, label in zip(ring, spans, labels):
            out.append(f"<g><title>{esc(f'{name}: {_hours(m)} · {_percent(m, total)} of all time{of_type}')}</title>"
                       f'<path d="{_slice_path(cx, cy, inner, outer, *span)}" fill="{fill}" fill-opacity="{shade}"/>{label}</g>')
    summary = ", ".join(f"{name.lower()} {_percent(own[typ], total)}" for typ, name in TIME_NAME.items() if own[typ])
    svg = (f'<svg class="rings" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{esc(f"{_hours(total)}: {summary}")}">'
           + "".join(out) + f'<text text-anchor="middle"><tspan x="{cx}" y="{cy - 13}">Total</tspan>'
           f'<tspan x="{cx}" y="{cy + 6}" class="sum">{esc(_hours(total))}</tspan><tspan x="{cx}" y="{cy + 21}">100%</tspan></text></svg>')
    legend = "".join(f'<span><i style="{style}"></i>{name}</span>' for name, style in colors.items())
    return svg, f'<div class="legend">{legend}</div>' if unnamed else ""


def time_spent(snap):
    """The chart that shows where the time in speccen runs goes."""
    t, sprints = snap["velocity"]["timeSpent"], snap["velocity"]["sprints"]
    title = "Time spent per issue type and mode"
    question = f"Active time in speccen runs, S{sprints[0]['sprint']}–S{sprints[-1]['sprint']} ({t['from']} – {t['to']})"
    stale = [name for name in ("jira", "speccen") if name in snap["staleSources"]]
    if stale:
        return chart(title, question, f'<div class="empty">No data: stale source {" and ".join(stale)}.</div>')
    minutes, runs, own = t["minutes"], t["runs"], {typ: sum(per.values()) for typ, per in t["minutes"].items()}
    total = sum(own.values())
    note = (f"This is an estimate from the times in the bundle logs: a pause of more than {t['idleLimitMinutes']:g} minutes does not count. "
            f"{runs['included']} bundle{'' if runs['included'] == 1 else 's'} included · {runs['notIncluded']} not included"
            + (f" ({_hours(t['notIncludedMinutes'])}, no bug, task or story in Jira)" if runs["notIncluded"] else "")
            + f" · {runs['notMeasured']} not measured" + (" (fewer than two times in the log)" if runs["notMeasured"] else "") + ".")
    if not total:
        return chart(title, question, f'<div class="empty">No measured time in these sprints.</div><div class="q">{esc(note)}</div>')

    def row(name, m, of_type=None):
        return [name, _hours(m), _percent(m, total), _percent(m, of_type) if of_type else ""]
    rows = []
    for typ, name in TIME_NAME.items():
        if typ == "Task" and total > own["Bug"]:
            rows.append(row("Non-bugs", total - own["Bug"]))
        if own[typ]:
            rows.append(row(name, own[typ]))
            rows += [row(f"{name} · {mode.capitalize()}", m, own[typ]) for mode, m in minutes[typ].items()]
    svg, legend = doughnut(minutes)
    return chart(title, question, f'{svg}<div class="q">Inside to outside: bug or non-bug, issue type, speccen mode</div>'
                 f'<div class="q">{esc(note)}</div>', legend,
                 table(["Slice", "Hours", "Of all time", "Of its type"], rows + [row("Total", total)]), wide=True)


def table(headers, rows):
    head = "".join(f"<th>{esc(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<details><summary>Table view</summary><table class="t"><tr>{head}</tr>{body}</table></details>'


def chart(title, question, svg, legend="", tbl="", wide=False):
    return (f'<div class="chart{" wide" if wide else ""}"><h4>{esc(title)}</h4><div class="q">{esc(question)}</div>'
            f'{legend}{svg}{tbl}</div>')


def velocity(snap):
    v = snap["velocity"]
    sprints = v["sprints"]
    cats = [f"S{s['sprint']}" for s in sprints]
    types = [t for t in TYPE_ORDER if any(s["completed"].get(t) for s in sprints)] or ["Task"]
    series = [(t, TYPE_SLOT[t], [s["completed"].get(t, 0) for s in sprints]) for t in types]
    legend = '<div class="legend">' + "".join(
        f'<span><i style="background:var(--series-{TYPE_SLOT[t]})"></i>{t}</span>' for t in types) + "</div>"
    charts = [chart("Completed per sprint", f"Items merged into {INTEGRATION}, by type",
                    bar_chart(cats, series), legend if len(types) > 1 else "",
                    table(["Sprint"] + types, [[c] + [s[2][i] for s in series] for i, c in enumerate(cats)]))]
    commits = [s["commits"] for s in sprints]
    charts.append(chart("Git activity per sprint", "Commits on the tracked branches (one series, one axis)",
                        bar_chart(cats, [("Commits", 1, commits)]),
                        tbl=table(["Sprint", "Commits", "Co-authored by Claude"],
                                  [[c, s["commits"], s["claudeCommits"]] for c, s in zip(cats, sprints)])))
    envs = list(ENV_ORDER)
    values = [[s["deploys"][e] for s in sprints] for e in envs]
    charts.append(chart("Releases per environment", "Successful deploy stages per sprint (components pipeline)",
                        heatmap([ENV_LABEL[e] for e in envs], cats, values),
                        tbl=table(["Environment"] + cats, [[ENV_LABEL[e]] + values[i] for i, e in enumerate(envs)])))
    stair = v["staircase"]
    steps = list(stair)
    labels = [("merge → " if i == 0 else "→ ") + ENV_LABEL.get(e, e) for i, e in enumerate(steps)]
    vals = [stair[e] for e in steps]
    charts.append(chart("Environment staircase", "Median days from merge to the first deploy that contains the item",
                        hbar_chart(labels, vals), tbl=table(["Step", "Median days"], list(zip(labels, vals)))))
    charts.append(time_spent(snap))
    pd = v["phaseDurations"]
    phase_names = {"1": "01 Analysis", "2": "02 Code analysis", "3": "03 Review", "4": "04 Spec", "5": "05 Impl",
                   "6": "06 Close-out", "7": "07 Retro"}
    phases = sorted({p for per_phase in pd.values() for p in per_phase}, key=int)
    rows = [[phase_names.get(p, p)] + [per_phase.get(p) for per_phase in pd.values()] for p in phases]
    svg = "".join(f'<div class="q">{esc(m.capitalize())}</div>' + hbar_chart([r[0] for r in rows], [r[i] for r in rows], unit="h")
                  for i, m in enumerate(pd, 1)) or '<div class="empty">No phase history yet.</div>'
    charts.append(chart("speccen phase durations", "Median hours per phase (from the bundle logs), per mode", svg,
                        tbl=table(["Phase"] + [m.capitalize() for m in pd], rows)))
    aging = v["aging"]
    stations = sorted({p["station"] for p in aging}) or ["–"]
    charts.append(chart("Aging work in progress", "Days at the current station, one dot per item",
                        scatter(aging, stations) if aging else '<div class="empty">No work in progress.</div>',
                        tbl=table(["Item", "Station", "Days"], [[p["key"], p["station"], p["ageDays"]] for p in aging])))
    charts.append(chart("Flow in the period", "Items per column, left to right", flow(snap)))
    return '<div class="charts">' + "".join(charts) + "</div>"


def _details(snap):
    cards = [c for g in snap["columns"]["backlog"].values() for c in g] + list(snap["columns"]["iteration"]) + \
        [c for lane in snap["columns"]["release"].values() for c in lane]
    keep = ("key", "type", "title", "status", "acceptance", "station", "lane", "labels", "bundles", "branches", "prs",
            "mergedInto", "integratedIn", "mergedAt", "environments", "landedAt", "labelCheck", "created", "blocked")
    data = {c["key"]: {k: c.get(k) for k in keep} for c in cards}
    payload = {"items": data, "meta": {"links": {"jira": JIRA, "pr": PR},
                                       "envs": [[c, ENV_LABEL.get(c, c)] for c in ENV_ORDER],
                                       "lanes": ENV_LABEL}}
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


def render(snap):
    _set_context(snap.get("meta", {}))
    period = snap["period"]
    banners = []
    if snap["staleSources"]:
        banners.append(f'<div class="banner crit">⚠ Stale source: {esc(", ".join(snap["staleSources"]))}. '
                       'Its data is left out of this page; everything else is current.</div>')
    for row in snap["releaseCycle"]["rows"]:
        if row["softwareLatest"] == "failed":
            banners.append(f'<div class="banner crit">✗ The latest deploy to {esc(row["label"])} failed.</div>')
    for note in snap["observations"]:
        banners.append(f'<div class="banner note">ℹ {esc(note)}</div>')
    read = " · ".join(f"{n} {esc((t or '–')[11:16])}" for n, t in snap["readAt"].items())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Software Factory · {esc(PROJECT)}</title><style>{CSS}</style>
<noscript><style>#view-items{{display:block!important}}</style></noscript></head>
<body class="viz-root">
<div class="top"><b>Software Factory</b><span class="sub">{esc(PROJECT)}</span>
<button class="theme" id="theme" type="button" aria-label="Color theme">Auto</button>
<span class="meta">{_date(period['from'])} – {_date(period['to'])} ({period['days']} days) · generated {esc(snap['generatedAt'][:16].replace('T', ' '))} UTC · read {read}</span></div>
<main>
{''.join(banners)}
<div class="tabs"><div role="tablist" aria-label="Views">
<button type="button" role="tab" id="tab-workflow" aria-controls="view-workflow" aria-selected="true">Workflow</button>
<button type="button" role="tab" id="tab-items" aria-controls="view-items" aria-selected="false" tabindex="-1">Work items</button></div>
<div class="search"><input id="search" type="search" placeholder="Search task/bug…" aria-label="Search task or bug"></div></div>
<section id="view-workflow" role="tabpanel" aria-labelledby="tab-workflow">
{kpi_tiles(snap)}
{board(snap)}
</section>
<section id="view-items" role="tabpanel" aria-labelledby="tab-items" hidden>
{work_items(snap)}
</section>
<h2>Release cycle · software + master data</h2>
{release_cycle(snap)}
<h2>Needs development team</h2>
{needs_team(snap)}
<h2>Factory velocity</h2>
{velocity_tiles(snap)}
<h2>Pipeline</h2>
{pipeline_strip(snap)}
<h2>Charts · last {len(snap['velocity']['sprints'])} sprints</h2>
{velocity(snap)}
</main>
<div id="pop" class="pop" popover role="dialog" aria-label="Item details"></div>
<script type="application/json" id="sf-data">{_details(snap)}</script>
<script>{SCRIPT}</script>
</body></html>"""
