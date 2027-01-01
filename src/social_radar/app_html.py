# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""Clean minimal window page (single file, no external assets)."""

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全球社交雷达</title>
<style>
*{box-sizing:border-box}
:root{--bg:#fff;--side:#f5f5f7;--text:#1d1d1f;--muted:#6e6e73;
--border:#e3e3e6;--accent:#0066cc;--chip:#ececf0;--ok:#12805c;
--warn:#b25e00;--no:#86868b}
@media (prefers-color-scheme:dark){:root{--bg:#1d1d1f;--side:#161617;
--text:#f5f5f7;--muted:#a1a1a6;--border:#38383c;--accent:#2997ff;
--chip:#2a2a2c;--ok:#30d158;--warn:#ff9f0a;--no:#86868b}}
body{margin:0;font-family:"Segoe UI",Roboto,"Microsoft YaHei",
"Noto Sans CJK SC",sans-serif;background:var(--bg);
color:var(--text);-webkit-font-smoothing:antialiased}
.app{display:flex;min-height:100vh}
aside{width:230px;background:var(--side);border-right:1px solid
var(--border);padding:22px 16px;display:flex;flex-direction:column;
gap:6px;flex-shrink:0}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;
font-size:17px;margin-bottom:4px}
.logo svg{width:34px;height:34px}
.sub{color:var(--muted);font-size:12px;line-height:1.5;margin-bottom:14px}
.nav{padding:8px 12px;border-radius:9px;cursor:pointer;font-size:14px;
border:none;background:none;color:var(--text);text-align:left;width:100%}
.nav:hover{background:var(--chip)}
.nav.active{background:var(--chip);font-weight:600}
.sidefoot{margin-top:auto;color:var(--muted);font-size:12px;
line-height:1.6}
select,input[type=text]{font:inherit;color:var(--text);
background:var(--bg);border:1px solid var(--border);border-radius:10px;
padding:9px 12px;outline:none}
select:focus,input:focus{border-color:var(--accent)}
main{flex:1;padding:34px 40px;max-width:1060px;margin:0 auto;width:100%}
h1{font-size:30px;margin:0 0 6px;letter-spacing:-.02em}
.lead{color:var(--muted);margin:0 0 24px}
.searchbox{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.searchbox input{flex:1;min-width:240px;font-size:17px;padding:13px 16px;
border-radius:13px}
.seg{display:flex;background:var(--chip);border-radius:999px;padding:3px}
.seg button{border:none;background:none;color:var(--muted);
padding:7px 16px;border-radius:999px;cursor:pointer;font-size:14px}
.seg button.active{background:var(--bg);color:var(--text);
font-weight:600;box-shadow:0 1px 4px rgba(0,0,0,.12)}
.btn{border:none;background:var(--accent);color:#fff;font-size:15px;
font-weight:600;padding:12px 26px;border-radius:999px;cursor:pointer}
.btn:disabled{opacity:.5;cursor:wait}
.btn.ghost{background:var(--chip);color:var(--text)}
.btn.small{padding:8px 16px;font-size:13px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0}
.note{color:var(--muted);font-size:13px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));
gap:12px;margin:22px 0}
.stat{background:var(--side);border:1px solid var(--border);
border-radius:14px;padding:16px}
.stat b{font-size:28px;display:block}
.stat span{color:var(--muted);font-size:13px}
.filters{display:flex;gap:8px;margin:18px 0 6px;flex-wrap:wrap}
.filters button{border:1px solid var(--border);background:var(--bg);
color:var(--muted);padding:6px 14px;border-radius:999px;cursor:pointer}
.filters button.active{background:var(--text);color:var(--bg);
border-color:var(--text);font-weight:600}
table{width:100%;border-collapse:collapse;font-size:14px}
td,th{border-bottom:1px solid var(--border);padding:10px 8px;
text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:500;font-size:12px}
a{color:var(--accent);text-decoration:none;word-break:break-all}
a:hover{text-decoration:underline}
.st-found{color:var(--ok);font-weight:600}
.st-unknown{color:var(--warn)}
.st-not_found{color:var(--no)}
.detail{color:var(--muted);font-size:13px}
.mention{border-bottom:1px solid var(--border);padding:12px 0}
.mention .meta{color:var(--muted);font-size:12px;margin:3px 0}
.mention p{margin:4px 0;color:var(--muted);font-size:14px}
h2{font-size:19px;margin:30px 0 8px}
.hidden{display:none}
.spin{display:inline-block;width:14px;height:14px;border:2px solid
var(--border);border-top-color:var(--accent);border-radius:50%;
animation:sp 0.8s linear infinite;vertical-align:-2px;margin-right:8px}
@keyframes sp{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.spin{animation:none}}
@media (max-width:820px){.app{flex-direction:column}
aside{width:auto;flex-direction:row;flex-wrap:wrap;align-items:center}
.sidefoot{display:none}main{padding:22px}}
</style></head><body>
<div class="app">
<aside>
  <div class="logo">__ICON_SVG__<span id="t-title"></span></div>
  <div class="sub" id="t-subtitle"></div>
  <button class="nav active" data-view="search" id="nav-search"></button>
  <button class="nav" data-view="platforms" id="nav-platforms"></button>
  <button class="nav" data-view="history" id="nav-history"></button>
  <div class="sidefoot">
    <div id="t-public"></div>
    <div id="version"></div>
    <select id="lang" style="margin-top:8px;width:100%"></select>
    <button class="nav" id="btn-update" style="margin-top:6px"></button>
    <div id="update-note"></div>
  </div>
</aside>
<main>
<section id="view-search">
  <h1 id="h-title"></h1>
  <p class="lead" id="h-subtitle"></p>
  <div class="row">
    <div class="seg" id="modes">
      <button data-mode="username" class="active"></button>
      <button data-mode="email"></button>
      <button data-mode="phone"></button>
      <button data-mode="keyword"></button>
      <button data-mode="brand"></button>
    </div>
    <select id="scope">
      <option value="all"></option>
      <option value="global"></option>
      <option value="china"></option>
      <option value="china-only"></option>
      <option value="dev">Dev</option>
      <option value="video">Video</option>
      <option value="social">Social</option>
      <option value="creative">Creative</option>
      <option value="forum">Forums 论坛</option>
      <option value="shopping">Shopping</option>
      <option value="life">Life</option>
      <option value="forum">Forums 论坛</option>
      <option value="shopping">Shopping</option>
      <option value="life">Life</option>
    </select>
  </div>
  <div class="searchbox">
    <input type="text" id="query" autocomplete="off">
    <button class="btn" id="btn-run"></button>
    <button class="btn ghost" id="btn-demo"></button>
  </div>
  <p class="note" id="status"></p>
  <div id="result" class="hidden">
    <div class="stats" id="stats"></div>
    <div class="row" id="downloads"></div>
    <h2 id="h-idchecks" class="hidden"></h2>
    <table id="idchecks-table" class="hidden"><thead><tr>
    <th>Check</th><th>Status</th><th>%</th><th>Detail</th></tr></thead>
    <tbody id="idchecks"></tbody></table>
    <div class="filters" id="filters">
      <button data-f="all" class="active">All</button>
      <button data-f="found"></button>
      <button data-f="unknown"></button>
      <button data-f="not_found"></button>
    </div>
    <table><thead><tr><th>Platform</th><th>Status</th><th>%</th>
    <th>Link</th><th>Detail</th></tr></thead>
    <tbody id="rows"></tbody></table>
    <h2 id="h-mentions"></h2>
    <div id="mentions"></div>
    <h2 id="h-variants"></h2>
    <p class="note" id="variants"></p>
    <p class="note" id="notes"></p>
  </div>
</section>
<section id="view-platforms" class="hidden">
  <h1 id="p-title"></h1>
  <p class="lead" id="p-count"></p>
  <table><thead><tr><th>Platform</th><th>Category</th><th>Region</th>
  </tr></thead><tbody id="platform-rows"></tbody></table>
</section>
<section id="view-history" class="hidden">
  <h1 id="hist-title"></h1>
  <div id="history-list"></div>
</section>
</main></div>
<script>
const UI=__UI_JSON__;
const LANGS=Object.keys(UI);
let lang=localStorage.getItem("sr-lang")||"zh-CN";
if(!UI[lang])lang="en";
let mode="username",filter="all",report=null;
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;",
"<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function t(k){return (UI[lang]&&UI[lang][k])||UI.en[k]||k}
function applyLang(){
  document.title=t("title");
  document.documentElement.lang=lang;
  document.documentElement.dir=(lang==="ar")?"rtl":"ltr";
  $("t-title").textContent=t("title");
  $("t-subtitle").textContent=t("subtitle");
  $("h-title").textContent=t("title");
  $("h-subtitle").textContent=t("subtitle");
  $("nav-search").textContent=t("search");
  $("nav-platforms").textContent=t("platforms");
  $("nav-history").textContent=t("history");
  $("hist-title").textContent=t("history");
  $("p-title").textContent=t("platforms");
  $("t-public").textContent=t("public_only");
  $("btn-update").textContent=t("update");
  $("query").placeholder=t("placeholder");
  $("btn-run").textContent=t("run");
  $("btn-demo").textContent=t("demo");
  document.querySelectorAll("#modes button").forEach(b=>{
    b.textContent=t(b.dataset.mode)});
  const sc=$("scope").options;
  sc[0].textContent=t("scope_all");sc[1].textContent=t("scope_global");
  sc[2].textContent=t("scope_china");
  sc[3].textContent=t("scope_china_only");
  document.querySelectorAll("#filters button").forEach(b=>{
    if(b.dataset.f!=="all")b.textContent=t(b.dataset.f)});
  $("h-mentions").textContent=t("mentions");
  $("h-idchecks").textContent=t("id_checks");
  $("h-variants").textContent=t("variants");
  if(report)render();
}
const langSel=$("lang");
LANGS.forEach(l=>{const o=document.createElement("option");
  o.value=l;o.textContent=l;langSel.appendChild(o)});
langSel.value=lang;
langSel.onchange=()=>{lang=langSel.value;
  localStorage.setItem("sr-lang",lang);applyLang()};
document.querySelectorAll(".nav[data-view]").forEach(b=>{
  b.onclick=()=>{
    document.querySelectorAll(".nav[data-view]").forEach(x=>
      x.classList.toggle("active",x===b));
    ["search","platforms","history"].forEach(v=>
      $("view-"+v).classList.toggle("hidden",v!==b.dataset.view));
    if(b.dataset.view==="platforms")loadPlatforms();
    if(b.dataset.view==="history")loadHistory();
  }});
document.querySelectorAll("#modes button").forEach(b=>{
  b.onclick=()=>{mode=b.dataset.mode;
    document.querySelectorAll("#modes button").forEach(x=>
      x.classList.toggle("active",x===b))}});
document.querySelectorAll("#filters button").forEach(b=>{
  b.onclick=()=>{filter=b.dataset.f;
    document.querySelectorAll("#filters button").forEach(x=>
      x.classList.toggle("active",x===b));renderRows()}});
async function api(path,body){
  const r=await fetch(path,{method:body?"POST":"GET",
    headers:{"Content-Type":"application/json"},
    body:body?JSON.stringify(body):undefined});
  const data=await r.json();
  if(!r.ok)throw new Error(data.error||r.status);
  return data;
}
async function run(demo){
  const q=$("query").value.trim();
  if(!demo&&!q){$("query").focus();return}
  $("btn-run").disabled=true;
  $("status").innerHTML='<span class="spin"></span>'+esc(t("running"));
  try{
    report=demo?await api("/api/demo",{}):await api("/api/search",
      {query:q,mode:mode,scope:$("scope").value,mentions:true});
    $("status").textContent="";
    render();
  }catch(e){$("status").textContent=String(e.message||e)}
  $("btn-run").disabled=false;
}
$("btn-run").onclick=()=>run(false);
$("btn-demo").onclick=()=>run(true);
$("query").addEventListener("keydown",e=>{
  if(e.key==="Enter")run(false)});
$("query").addEventListener("input",()=>{
  const v=$("query").value.trim();
  const guess=/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)?"email":
    (/^(\+?86[- ]?)?1[3-9]\d{9}$/.test(v.replace(/[\s().-]/g,""))||
     /^\+\d{8,15}$/.test(v.replace(/[\s().-]/g,"")))?"phone":null;
  if(guess&&guess!==mode){
    document.querySelectorAll("#modes button").forEach(b=>{
      if(b.dataset.mode===guess)b.click()});}});
function stat(v,label){return '<div class="stat"><b>'+v+
  '</b><span>'+esc(label)+'</span></div>'}
function render(){
  if(!report)return;
  const s=report.summary;
  $("result").classList.remove("hidden");
  $("stats").innerHTML=stat(s.checked,t("checked"))+
    stat(s.found,t("found"))+stat(s.unknown,t("unknown"))+
    stat(s.not_found,t("not_found"))+stat(s.mentions,t("mentions"));
  $("downloads").innerHTML=["md","html","json","csv"].map(f=>
    '<button class="btn ghost small" data-fmt="'+f+'">'+
    esc(t("download"))+" ."+f+"</button>").join("");
  document.querySelectorAll("#downloads button").forEach(b=>{
    b.onclick=()=>download(b.dataset.fmt)});
  const checks=report.identifier_checks||[];
  $("h-idchecks").classList.toggle("hidden",!checks.length);
  $("idchecks-table").classList.toggle("hidden",!checks.length);
  $("idchecks").innerHTML=checks.map(c=>"<tr><td>"+esc(c.name)+
    "</td><td class='st-"+c.status+"'>"+esc(t(c.status))+
    "</td><td>"+c.confidence+"%</td><td class='detail'>"+
    esc(c.detail)+(c.url?" <a href='"+esc(c.url)+
    "' target='_blank' rel='noopener'>"+esc(t("open"))+"</a>":"")+
    "</td></tr>").join("");
  renderRows();
  $("mentions").innerHTML=report.mentions.map(m=>
    '<div class="mention"><a href="'+esc(m.url)+
    '" target="_blank" rel="noopener">'+esc(m.title||m.url)+
    '</a><div class="meta">'+esc(m.source)+" · "+esc(m.date)+
    " · "+esc(m.sentiment)+'</div><p>'+esc(m.snippet)+
    "</p></div>").join("")||'<p class="note">—</p>';
  $("variants").textContent=(report.variants||[]).join("  ·  ");
  $("notes").textContent=(report.notes||[]).join(" ");
}
function renderRows(){
  if(!report)return;
  $("rows").innerHTML=report.results
    .filter(r=>filter==="all"||r.status===filter)
    .map(r=>"<tr><td>"+esc(r.name)+"</td><td class='st-"+r.status+
      "'>"+esc(t(r.status))+"</td><td>"+r.confidence+
      "%</td><td><a href='"+esc(r.url)+
      "' target='_blank' rel='noopener'>"+esc(r.url)+
      "</a></td><td class='detail'>"+
      esc((r.title+" "+r.detail).trim())+"</td></tr>").join("");
}
async function download(fmt){
  const d=await api("/api/export",{report:report,format:fmt});
  const bytes=Uint8Array.from(atob(d.data_b64),c=>c.charCodeAt(0));
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([bytes],
    {type:"application/octet-stream"}));
  a.download=d.filename;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),4000);
}
async function loadPlatforms(){
  const d=await api("/api/platforms");
  $("p-count").textContent=d.platforms.length+" platforms";
  $("platform-rows").innerHTML=d.platforms.map(p=>
    "<tr><td>"+esc(p.name)+"</td><td>"+esc(p.category)+
    "</td><td>"+esc(p.region)+"</td></tr>").join("");
}
async function loadHistory(){
  const d=await api("/api/history");
  $("history-list").innerHTML=d.items.map(i=>
    '<div class="mention"><b>'+esc(i.query)+'</b>'+
    '<div class="meta">'+esc(i.mode)+" · "+esc(i.generated_at)+
    " · found "+i.found+" / "+i.checked+"</div></div>").join("")
    ||'<p class="note">—</p>';
}
$("btn-update").onclick=async()=>{
  $("update-note").textContent="…";
  try{const d=await api("/api/update");
    $("update-note").textContent=d.update?
      ("v"+d.latest+" available"):("v"+d.current+" · latest");
  }catch(e){$("update-note").textContent=""}};
api("/api/state").then(d=>{
  $("version").textContent="v"+d.version+" · "+d.platforms+
    " platforms";}).catch(()=>{});
setInterval(()=>fetch("/api/ping").catch(()=>{}),5000);
applyLang();
if(new URLSearchParams(location.search).has("demo")){
  $("query").value="octocat";run(true);}
</script></body></html>
"""
