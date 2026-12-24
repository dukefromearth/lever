"use strict";

const $ = id => document.getElementById(id);
const esc = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const cap = str => str[0].toUpperCase() + str.slice(1);
const fmt = n => n.toLocaleString();
const unique = items => [...new Set(items)].sort();
const stamp = t => new Date(t).toLocaleString(undefined, {month:"short", day:"numeric", hour:"numeric", minute:"2-digit"});
const utc = t => Date.parse(t.replace(" ", "T") + "Z");
const colors = new Map([["Codex","#4058e8"], ["Gemini","#059b86"], ["Claude","#d77a2b"], ["Unknown","#8896ac"]]);
const key = agent => `<span class="key"><svg aria-hidden="true"><circle cx="4.5" cy="4.5" r="4.5" fill="${colors.get(agent)}"/></svg>${esc(agent)}</span>`;
const tally = (items, label) => items.filter(e => e.event === label || e.command === label).length;
const shortProject = p => p.replace(/^[^:]+:/,"").replace(/\/\.git$/,"").split("/").pop() || p;
const projects = new Map();
let tasks, lessons, calls, filtered, start, end, interval = false;
let tab = "lessons", page = 0, sortBy = "time", direction = -1, expanded;
const pageSize = 12;

function options(id, all, values, label = x => x) {
  const select = $(id), old = select.value;
  select.replaceChildren(new Option(all,""), ...values.map(v => new Option(label(v), v)));
  if (values.includes(old)) select.value = old;
}

function ingest(data) {
  tasks = new Map(data.tasks.map(t => [t.id,t]));
  lessons = new Map(data.lessons.map(l => [l.id,l]));
  calls = [
    ...data.tasks.map(t => ({task:t.id, time:utc(t.started), command:"start", project:t.project, agent:t.agent})),
    ...data.evidence.map(e => {
      const task = tasks.get(e.task);
      return {...e, time:utc(e.recorded), command:e.event==="saved" ? "save" : "log", project:task.project, agent:task.agent};
    }),
    ...data.lookups.map(l => ({...l, time:utc(l.recorded)}))
  ].sort((a,b) => a.time - b.time);
  const names = unique(calls.map(c => c.project));
  for (const p of names) {
    const short = shortProject(p);
    projects.set(p, names.some(k => k!==p && shortProject(k)===short) ? p : short);
  }
  const agents = unique(calls.map(c => c.agent));
  for (const agent of agents) if (!colors.has(agent)) colors.set(agent, ["#9e62ce","#db638c","#2686b3"][colors.size%3]);
  options("project","All projects",names,p => projects.get(p));
  options("agent","All agents",agents);
}

function filter() {
  const range = $("range").value, now = new Date(), midnight = new Date().setHours(0,0,0,0);
  $("dates").hidden = range !== "custom";
  end = +now;
  start = ({today:midnight, "1h":end-3600000, "24h":end-86400000, "7d":end-7*86400000,
            "30d":end-30*86400000, all:calls[0]?.time ?? midnight})[range];
  if (range === "custom") {
    start = +new Date($("from").value+"T00:00:00");
    end = Math.min(end,+new Date($("to").value+"T23:59:59.999"));
  }
  filtered = calls.filter(c => c.time >= start && c.time <= end &&
    (!$("agent").value || c.agent===$("agent").value) && (!$("project").value || c.project===$("project").value));
  if (range==="today" && filtered.length) start = Math.floor(filtered[0].time/60000)*60000;
  metrics();
  chart();
  table();
}

function metrics() {
  const counts = ["start","find","show","save","log"].map(command => [command,tally(filtered,command)]);
  const values = [
    ["Total calls",filtered.length,"M2 12h5l3-8 4 16 3-8h5"],
    ["Task starts",counts[0][1],"M9 6h12M9 12h12M9 18h12M3 6h1M3 12h1M3 18h1"],
    ["Lookups",counts[1][1]+counts[2][1],"M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6"],
    ["Saves",counts[3][1],"M5 4q0-1 1-1h12q1 0 1 1v17l-7-5-7 5Z"],
    ["Helped",tally(filtered,"helped"),"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-13 0 3 3 5-6"],
    ["Hurt",tally(filtered,"hurt"),"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-12-3 6 6m0-6-6 6"]
  ];
  $("metrics").innerHTML = values.map(([name,n,d]) => `<div class="metric"><span><svg viewBox="0 0 24 24"><path d="${d}"/></svg>${name}</span><b>${fmt(n)}</b></div>`).join("");
  const agents = unique(filtered.map(c=>c.agent));
  const max = Math.max(1,...counts.map(c=>c[1]));
  $("commands").innerHTML = counts.sort((a,b)=>b[1]-a[1]).map(([name,n]) => {
    let offset=0, parts="", bars="";
    for (const agent of agents) {
      const num = filtered.filter(c=>c.agent===agent && c.command===name).length;
      const width = 100*num/max, color = colors.get(agent);
      if (agents.length>1 && agents.length<=3) parts += `<small title="${esc(agent)}"><i></i>${fmt(num)}</small>`;
      if (num) bars += `<rect x="${offset}%" width="${width}%" height="7" fill="${color}"><title>${esc(agent)} · ${fmt(num)}</title></rect>`;
      offset+=width;
    }
    return `<div class="command"><span>${name}${parts}<b>${fmt(n)}</b></span><svg>${bars}</svg></div>`;
  }).join("");
  for (const dot of $("commands").querySelectorAll("i")) dot.style.backgroundColor=colors.get(dot.parentElement.title);
}

function chart() {
  if (!filtered) return;
  const plot = $("plot"), w = plot.clientWidth, h = plot.clientHeight, left = 36, right = w-18, bottom = h-28;
  $("tip").hidden = true;
  $("legend").replaceChildren();
  if (!filtered.length || right<=left) {
    plot.innerHTML = '<text x="50%" y="50%" text-anchor="middle">No calls in this selection</text>';
    plot.onpointermove = null;
    return;
  }
  const span = Math.max(1,end-start), agents = unique(filtered.map(c=>c.agent));
  const series = agents.map(agent => ({agent, color:colors.get(agent), events:filtered.filter(e=>e.agent===agent)}));
  $("legend").innerHTML = series.map(s=>`<span class="key">${key(s.agent)}<b>${fmt(s.events.length)}</b></span>`).join("");
  const slots = Math.max(3,Math.floor((right-left)/Math.max(22,agents.length*9)));
  const step = [1,5,10,15,30,60,180,360,720,1440,10080,43200].map(m=>m*60000).find(v=>span/v<=slots) || Math.ceil(span/slots);
  const bins = Math.ceil(span/step);
  for (const s of series) {
    s.bars = Array(bins).fill(0);
    for (const c of s.events) s.bars[Math.min(bins-1,Math.floor((c.time-start)/step))]++;
  }
  const max = Math.max(...series.map(s=>interval ? Math.max(...s.bars) : s.events.length));
  const unit = 10**Math.floor(Math.log10(max/4));
  const tick = Math.ceil(unit*[1,2,2.5,5,10].find(n=>n*unit>=max/4));
  const top = Math.ceil(max/tick)*tick;
  // Preserve the time scale when the most recent interval is incomplete.
  const width = right-left, slot = width/(interval ? bins : 1);
  const axisSpan = interval ? step*bins : span;
  const x = t => left+width*(t-start)/span, y = n => bottom-(bottom-10)*n/top;
  const clock = t => new Date(t).toLocaleTimeString([], {hourCycle:"h23",hour:"2-digit",minute:"2-digit"});
  const date = t => new Date(t).toLocaleDateString([], {month:"short",day:"numeric"});
  let svg = "";
  for (let n=0;n<=top;n+=tick) {
    svg += `<path d="M${left} ${y(n)}H${right}" stroke="#e8edf4"/><text x="${left-9}" y="${y(n)+4}" text-anchor="end">${fmt(n)}</text>`;
  }
  const steps = Math.max(1,Math.min(Math.ceil(axisSpan/60000),Math.floor(width/82)));
  for (let i=0;i<=steps;i++) {
    const t = start+axisSpan*i/steps;
    svg += `<text x="${left+width*i/steps}" y="${h-5}" text-anchor="${i===0?'start':i===steps?'end':'middle'}">${axisSpan>172800000?date(t):clock(t)}</text>`;
  }
  series.forEach(({color,events,bars},i) => {
    if (interval) {
      const bar = slot*.8/agents.length;
      bars.forEach((n,j) => { if (n) svg += `<rect x="${left+slot*(j+.1)+i*bar}" y="${y(n)}" width="${bar*.93}" height="${bottom-y(n)}" rx="1.5" fill="${color}"/>`; });
    } else {
      const line = `M${left} ${bottom}`+events.map((e,j)=>`H${x(e.time).toFixed(1)}V${y(j+1).toFixed(1)}`).join("")+`H${right}`;
      svg += `<linearGradient id="fill${i}" x2="0" y2="1"><stop stop-color="${color}" stop-opacity=".12"/><stop offset="1" stop-color="${color}" stop-opacity=".015"/></linearGradient>
        <path d="${line} V${bottom}Z" fill="url(#fill${i})"/><path d="${line}" fill="none" stroke="${color}" stroke-width="2.3" stroke-linejoin="round"/>
        <circle cx="${right}" cy="${y(events.length)}" r="3.6" fill="${color}"/>`;
    }
  });
  plot.innerHTML = svg+'<path id="cursor" stroke="#94a0b3" stroke-dasharray="3 3"/>';
  plot.onpointermove = e => {
    const px = Math.min(right,Math.max(left,e.clientX-plot.getBoundingClientRect().left));
    const j = Math.min(bins-1, Math.floor((px-left)/slot));
    const time = start+(interval ? j*step : (px-left)/width*span);
    const tip = $("tip");
    $("cursor").setAttribute("d",`M${px} 10V${bottom}`);
    tip.innerHTML = (interval ? stamp(time)+" – "+stamp(Math.min(end,time+step)) : stamp(time)) +
      series.map(s=>`<span class="key">${key(s.agent)}<b>${fmt(interval?s.bars[j]:s.events.filter(c=>c.time<=time).length)}</b></span>`).join("");
    tip.hidden = false;
    tip.style.top = "8px";
    tip.style.left = Math.max(0,px+tip.offsetWidth+15>w?px-tip.offsetWidth-12:px+12)+"px";
  };
  plot.onpointerleave = () => { $("tip").hidden = true; $("cursor")?.removeAttribute("d"); };
}

const fields = {
  lessons: ["id","lesson","project","scope","helped","hurt","seen","time"],
  tasks: ["id","task","project","agent","saved","helped","time"],
  activity: ["time","agent","project","command","event","details"]
};
const badge = text => `<span class="badge ${text}">${text}</span>`;
function records() {
  const selected = $("status").value;
  if (tab==="activity") return filtered.map((c,id) => {
    const details = c.note || lessons.get(c.lesson)?.cue || tasks.get(c.task)?.summary || "";
    return {...c,id,details,event:c.event||"", text:[details,c.agent,c.project,c.command,c.event,c.lesson,c.task].join(" ")};
  }).filter(c=>!selected || selected===c.event || selected===c.command);
  const grouped = new Map();
  for (const c of filtered) {
    const id = tab==="lessons" ? c.lesson : c.task;
    if (id==null) continue;
    if (!grouped.has(id)) grouped.set(id,[]);
    grouped.get(id).push(c);
  }
  const rows = [];
  for (const [id,events] of grouped) {
    const task = tasks.get(id), lesson = lessons.get(id);
    const latest = events[events.length-1];
    const row = {id,events,project:latest.project,time:latest.time,helped:tally(events,"helped"),hurt:tally(events,"hurt"),seen:tally(events,"seen")};
    if (tab==="lessons") {
      if (!lesson) continue;
      row.scope = lesson.scope.includes(":") ? "Project" : cap(lesson.scope);
      if ($("scope").value && $("scope").value!==row.scope) continue;
      if (selected && !({Active:!lesson.retired,Retired:lesson.retired,Helped:row.helped,Hurt:row.hurt,"No verdict":!row.helped&&!row.hurt})[selected]) continue;
      row.lesson = lesson.cue;
      row.retired = lesson.retired;
      row.text = [id,row.lesson,lesson.move, ...events.map(e=>e.note)].join(" ");
    } else {
      row.agent = task.agent;
      row.task = task.summary;
      row.saved = tally(events,"save");
      row.text = [id,row.task,row.agent].join(" ");
    }
    rows.push(row);
  }
  return rows;
}

const labels = {id:"ID", time:"Last activity"};
function cell(row,k) {
  const value = row[k];
  if (k==="time") return `<td class="muted">${esc(tab==="activity"?new Date(value).toLocaleString():stamp(value))}</td>`;
  if (k==="id") return `<td><button aria-expanded="${expanded===value}" aria-label="Details for ${value}">#${value}</button></td>`;
  if (k==="project") return `<td class="project muted" title="${esc(value)}">${esc(projects.get(value))}</td>`;
  if (k==="agent") return `<td>${key(value)}</td>`;
  if (k==="scope") return `<td>${badge(value)}</td>`;
  if (k==="event" || k==="command") return `<td>${esc(value||"—")}</td>`;
  if (k==="details") return `<td class="subject"><button aria-expanded="${expanded===row.id}" aria-label="Call details"></button>${esc(value||"—")}</td>`;
  if (typeof value==="number") return `<td class="num ${!value?"muted":k==="helped"?"positive":k==="hurt"?"negative":""}">${value||"–"}</td>`;
  return `<td class="subject">${row.retired?badge("Retired")+" ":""}${esc(value)}</td>`;
}

function detail(row) {
  const lesson = lessons.get(tab==="lessons" ? row.id : row.lesson);
  const title = lesson ? `<b>#${lesson.id} · ${esc(lesson.cue)}</b><p>${esc(lesson.move)}</p>` : "";
  const events = row.events || [row];
  return title + events.slice().reverse().map(c => {
    const refs = [c.agent,projects.get(c.project),c.task && "Task #"+c.task,c.lesson && "Lesson #"+c.lesson,
                  c.event||c.command,c.recovered && "Session history",new Date(c.time).toLocaleString()].filter(Boolean);
    return `<div class="muted">${esc(refs.join(" · "))}</div><p>${esc(c.note||tasks.get(c.task)?.summary||"")}</p>`;
  }).join("");
}

function table() {
  const terms = $("search").value.trim().toLowerCase().split(/\s+/);
  const rows = records().filter(row=>terms.every(t=>row.text.toLowerCase().includes(t)));
  rows.sort((a,b)=>direction*(typeof a[sortBy]==="number" ? a[sortBy]-b[sortBy] : a[sortBy].localeCompare(b[sortBy])) || b.id-a.id);
  const cols = fields[tab];
  $("columns").innerHTML = "<tr>"+cols.map(k => {
    const name = k==="time" && tab==="activity" ? "Time" :
      k==="project" && tab==="lessons" ? "Last project" : labels[k]||cap(k);
    return `<th class="${["helped","hurt","seen","saved"].includes(k)?"num":""}"><button data-sort="${k}">${name}${sortBy===k?(direction===1?" ↑":" ↓"):""}</button></th>`;
  }).join("")+"</tr>";
  page = Math.max(0,Math.min(page,Math.ceil(rows.length/pageSize)-1));
  const first = page*pageSize, visible = rows.slice(first,first+pageSize);
  $("rows").innerHTML = visible.map(r=>`<tr class="record" data-row="${r.id}">${cols.map(k=>cell(r,k)).join("")}</tr>`+
    (expanded===r.id?`<tr class="detail"><td colspan="${cols.length}">${detail(r)}</td></tr>`:"")).join("") ||
    `<tr><td colspan="${cols.length}" class="empty">No matching ${tab==="activity"?"calls":tab}</td></tr>`;
  $("count").textContent = rows.length ? `${first+1}–${first+visible.length} of ${fmt(rows.length)}` : "0 results";
  $("prev").disabled = !page;
  $("next").disabled = first+visible.length >= rows.length;
}

function selectTab(id) {
  tab = id; page = 0; expanded = null; sortBy = "time"; direction = -1;
  for (const btn of document.querySelectorAll("nav button")) btn.setAttribute("aria-pressed",String(btn.id===tab));
  $("search").value = "";
  $("search").placeholder = "Search "+tab;
  $("scope").hidden = tab!=="lessons";
  $("status").hidden = tab==="tasks";
  if (tab==="lessons") options("status","All statuses",["Active","Retired","Helped","Hurt","No verdict"]);
  if (tab==="activity") options("status","All actions",["start","find","show","save","log","helped","hurt","seen","retire","restore"]);
  if (filtered) table();
}

for (const id of Object.keys(fields)) $(id).onclick = ()=>selectTab(id);
for (const id of ["project","agent","range","from","to"]) $(id).onchange = ()=>{ page=0; expanded=null; filter(); };
for (const id of ["scope","status","search"]) $(id).oninput = ()=>{ page=0; expanded=null; table(); };
for (const id of ["total","interval"]) $(id).onclick = ()=>{
  interval = id==="interval";
  $("total").setAttribute("aria-pressed",String(!interval));
  $("interval").setAttribute("aria-pressed",String(interval));
  chart();
};
$("columns").onclick = e=>{
  const k = e.target.dataset.sort;
  if (!k) return;
  direction = sortBy===k ? -direction : (["task","lesson","project","agent","scope"].includes(k)?1:-1);
  sortBy=k; page=0; table();
};
$("rows").onclick = e=>{
  const tr = e.target.closest(".record");
  if (!tr || !window.getSelection().isCollapsed) return;
  const id = Number(tr.dataset.row);
  expanded = expanded===id ? null : id;
  table();
  $("rows").querySelector(`[data-row="${id}"] button`)?.focus({preventScroll:true});
};
$("prev").onclick = ()=>{ page--; table(); };
$("next").onclick = ()=>{ page++; table(); };
const now = new Date();
$("from").value = $("to").value = new Date(+now-now.getTimezoneOffset()*60000).toISOString().slice(0,10);
selectTab("lessons");
new ResizeObserver(chart).observe($("chart"));
let loading = false, previous;
async function refresh() {
  if (loading) return;
  loading = true;
  try {
    const response = await fetch("data");
    if (!response.ok) throw Error();
    const raw = await response.text();
    if (raw!==previous) {
      ingest(JSON.parse(raw));
      if (tab==="activity") expanded = null;
      previous=raw;
    }
    filter();
    $("live").textContent = "Live · "+new Date().toLocaleTimeString();
    $("live").className = "";
  } catch (error) {
    $("live").textContent = "Refresh failed";
    $("live").className = "error";
    console.error(error);
  } finally { loading=false; }
}
$("refresh").onclick = refresh;
refresh();
setInterval(()=>{ if(!document.hidden) refresh(); },15000);
document.addEventListener("visibilitychange",()=>{if(!document.hidden) refresh();});
