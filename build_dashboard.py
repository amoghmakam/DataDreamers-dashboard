import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
BASE = ROOT / "upload" if (ROOT / "upload").exists() else ROOT
OUT = ROOT / "output" / "dashboard" if (ROOT / "upload").exists() else ROOT
OUT.mkdir(parents=True, exist_ok=True)

albums = pd.read_csv(BASE / "albums_clean.csv")
genres = pd.read_csv(BASE / "album_genres.csv")

album_data = albums.to_json(orient="records")
genre_data = genres.to_json(orient="records")

payload = "window.ALBUMS = " + album_data + ";\n"
payload += "window.GENRES = " + genre_data + ";\n"

html = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sound Check: RYM Top 5,000 Albums</title>
<style>
  :root { --ink:#152238; --muted:#637083; --blue:#2667a8; --teal:#1c8c8a; --gold:#d99b2b; --bg:#f5f7fa; --card:#fff; --line:#dce3ec; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font-family:Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; }
  main { max-width:1500px; margin:auto; padding:28px 34px 44px; }
  header { background:linear-gradient(125deg,#152238,#214d7d); color:white; border-radius:18px; padding:28px 32px; box-shadow:0 8px 28px #1d35571a; }
  h1 { margin:0 0 7px; font-size:clamp(26px,4vw,42px); letter-spacing:-.03em; }
  header p { margin:0; color:#dbe8f5; font-size:16px; max-width:900px; line-height:1.5; }
  .controls { margin:18px 0; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:15px 18px; display:flex; flex-wrap:wrap; gap:14px; align-items:end; }
  label { font-size:12px; font-weight:750; color:var(--muted); display:flex; flex-direction:column; gap:6px; }
  select { min-width:150px; border:1px solid #bfcbd9; border-radius:8px; padding:9px 10px; color:var(--ink); background:#fff; font-size:14px; }
  button { border:0; border-radius:8px; background:var(--blue); color:white; padding:10px 15px; font-weight:700; cursor:pointer; }
  button:hover { background:#194e83; }
  .kpis { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px; margin:18px 0; }
  .kpi { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px 18px; }
  .kpi .label { color:var(--muted); font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.05em; }
  .kpi .value { font-size:28px; font-weight:800; margin-top:6px; }
  .kpi .sub { color:var(--muted); font-size:12px; margin-top:3px; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; min-width:0; }
  .wide { grid-column:1/-1; }
  h2 { font-size:18px; margin:0 0 4px; }
  .explain { margin:0 0 12px; color:var(--muted); font-size:13px; line-height:1.45; }
  canvas { display:block; width:100%; height:330px; }
  .legend { display:flex; gap:16px; color:var(--muted); font-size:12px; margin-top:5px; flex-wrap:wrap; }
  .dot { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:5px; }
  footer { margin-top:18px; color:var(--muted); font-size:12px; line-height:1.5; }
  @media (max-width:850px) { main{padding:16px;} .grid{grid-template-columns:1fr;} .wide{grid-column:auto;} .kpis{grid-template-columns:repeat(2,1fr);} }
  @media (max-width:480px) { .kpis{grid-template-columns:1fr 1fr;} .kpi .value{font-size:21px;} }
</style>
</head>
<body>
<main>
  <header>
    <h1>Sound Check: The RYM Top 5,000 Albums</h1>
    <p>Explore how average ratings, genres, and audience attention vary across the most-rated albums on Rate Your Music. Use the controls to compare a period, genre, or minimum rating-count threshold.</p>
  </header>
  <section class="controls" aria-label="Dashboard filters">
    <label>Decade<select id="decade"><option value="All">All decades</option></select></label>
    <label>Genre<select id="genre"><option value="All">All genres</option></select></label>
    <label>Minimum rating count<select id="minRatings"><option value="0">No minimum</option><option value="1000">1,000+</option><option value="5000">5,000+</option><option value="10000">10,000+</option><option value="25000">25,000+</option></select></label>
    <button id="reset">Reset filters</button>
  </section>
  <section class="kpis" aria-label="Summary metrics">
    <div class="kpi"><div class="label">Albums shown</div><div class="value" id="kAlbums">-</div><div class="sub">after filters</div></div>
    <div class="kpi"><div class="label">Average rating</div><div class="value" id="kRating">-</div><div class="sub">0.5 to 5.0 scale</div></div>
    <div class="kpi"><div class="label">Most common genre</div><div class="value" id="kGenre">-</div><div class="sub">among albums shown</div></div>
    <div class="kpi"><div class="label">Median release year</div><div class="value" id="kYear">-</div><div class="sub">among albums shown</div></div>
  </section>
  <section class="grid">
    <article class="card wide"><h2>Average rating across release decades</h2><p class="explain">This overview shows how the average rating changes over time. Hover over a point for the average rating and the number of albums in that decade.</p><canvas id="timeChart" aria-label="Average rating by decade"></canvas></article>
    <article class="card"><h2>Genre presence and average rating</h2><p class="explain">Bars show the number of albums associated with each genre. Color shows the genre's average rating. Genres with fewer than 5 albums are hidden to reduce unstable comparisons.</p><canvas id="genreChart" aria-label="Top genres by album count and average rating"></canvas></article>
    <article class="card"><h2>Audience attention versus average rating</h2><p class="explain">Each point is an album. The horizontal axis uses a logarithmic scale because rating counts range widely. Albums without a rating count are excluded from this view, not treated as zero.</p><canvas id="scatterChart" aria-label="Rating count versus average rating"></canvas><div class="legend"><span><i class="dot" style="background:#2667a8"></i>album</span><span><i class="dot" style="background:#d99b2b"></i>hover for details</span></div></article>
  </section>
  <footer><strong>Data note:</strong> The dataset is the instructor-modified Rate Your Music top 5,000 albums file. The ranking is based on number of ratings, not average rating. Silent Hill 2 has no rating count, so it is represented as missing data instead of zero.</footer>
</main>
<script>
''' + payload + r'''
const $ = id => document.getElementById(id);
const colors = ['#2667a8','#1c8c8a','#d99b2b','#8a5aa8','#d15c4b','#457b5b','#7b6b4f','#4b6f8d'];
const fmt = n => Number(n).toLocaleString('en-US');
const avg = a => a.length ? a.reduce((s,x)=>s+x,0)/a.length : null;
const unique = a => [...new Set(a)];
function setup(){
  const decades=unique(ALBUMS.map(x=>x.decade)).sort(); decades.forEach(x=>$('decade').insertAdjacentHTML('beforeend',`<option>${x}</option>`));
  const gs=unique(GENRES.map(x=>x.genre)).sort(); gs.forEach(x=>$('genre').insertAdjacentHTML('beforeend',`<option>${esc(x)}</option>`));
  ['decade','genre','minRatings'].forEach(id=>$(id).addEventListener('change',render)); $('reset').onclick=()=>{ $('decade').value='All'; $('genre').value='All'; $('minRatings').value='0'; render();};
  render();
}
function esc(s){ return String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'); }
function filtered(){
  const d=$('decade').value, g=$('genre').value, m=Number($('minRatings').value);
  let ids=null;
  if(g!=='All') ids=new Set(GENRES.filter(x=>x.genre===g).map(x=>x.position));
  return ALBUMS.filter(x=>(d==='All'||x.decade===d)&&(ids===null||ids.has(x.position))&&(x.rating_count===null||x.rating_count>=m));
}
function render(){ const data=filtered(); updateKpis(data); drawTime(data); drawGenres(data); drawScatter(data); }
function updateKpis(data){
  $('kAlbums').textContent=fmt(data.length); $('kRating').textContent=data.length?avg(data.map(x=>x.avg_rating)).toFixed(2):'—'; $('kYear').textContent=data.length?Math.round(data.map(x=>x.release_year).sort((a,b)=>a-b)[Math.floor(data.length/2)]):'—';
  const counts={}; data.forEach(x=>(counts[x.main_genre]=(counts[x.main_genre]||0)+1)); const top=Object.entries(counts).sort((a,b)=>b[1]-a[1])[0]; $('kGenre').textContent=top?top[0]:'—';
}
function canvas(id){ const c=$(id), r=c.getBoundingClientRect(), dpr=window.devicePixelRatio||1; c.width=r.width*dpr; c.height=330*dpr; const ctx=c.getContext('2d'); ctx.scale(dpr,dpr); return {c,ctx,w:r.width,h:330}; }
function base(ctx,w,h){ctx.clearRect(0,0,w,h);ctx.font='12px system-ui';ctx.fillStyle='#637083';ctx.strokeStyle='#dce3ec';}
function axes(ctx,x,y,w,h,xlabels,ylabels){ctx.strokeStyle='#dce3ec';ctx.lineWidth=1; for(let i=0;i<=4;i++){let yy=y+h-i*h/4;ctx.beginPath();ctx.moveTo(x,yy);ctx.lineTo(x+w,yy);ctx.stroke();ctx.fillStyle='#637083';ctx.fillText(ylabels[i],4,yy+4);} xlabels.forEach((t,i)=>{let xx=x+i*w/(Math.max(1,xlabels.length-1));ctx.fillStyle='#637083';ctx.textAlign='center';ctx.fillText(t,xx,y+h+22);});ctx.textAlign='left';}
function drawTime(data){const {ctx,w,h}=canvas('timeChart');base(ctx,w,h);const groups={}; data.forEach(x=>(groups[x.decade]??=[]).push(x.avg_rating));const labels=Object.keys(groups).sort();if(!labels.length){ctx.fillText('No albums match these filters.',20,40);return;}const vals=labels.map(k=>avg(groups[k]));const min=3,max=4.2,x=54,y=20,ww=w-78,hh=h-60;axes(ctx,x,y,ww,hh,labels,['3.0','3.3','3.6','3.9','4.2']);ctx.strokeStyle='#2667a8';ctx.lineWidth=3;ctx.beginPath();vals.forEach((v,i)=>{let xx=x+i*ww/(Math.max(1,vals.length-1)), yy=y+hh-(v-min)/(max-min)*hh;i?ctx.lineTo(xx,yy):ctx.moveTo(xx,yy);});ctx.stroke();vals.forEach((v,i)=>{let xx=x+i*ww/(Math.max(1,vals.length-1)), yy=y+hh-(v-min)/(max-min)*hh;ctx.fillStyle='#2667a8';ctx.beginPath();ctx.arc(xx,yy,5,0,Math.PI*2);ctx.fill();ctx.fillStyle='#152238';ctx.textAlign='center';ctx.fillText(v.toFixed(2),xx,yy-11);});ctx.textAlign='left';}
function drawGenres(data){const {ctx,w,h}=canvas('genreChart');base(ctx,w,h);const allowed=new Set(data.map(x=>x.position));const map={};GENRES.forEach(r=>{if(!allowed.has(r.position))return;(map[r.genre]??=[]).push(r.avg_rating);});const rows=Object.entries(map).map(([genre,v])=>({genre,n:v.length,r:avg(v)})).filter(x=>x.n>=5).sort((a,b)=>b.n-a.n).slice(0,12);if(!rows.length){ctx.fillText('No genres match these filters.',20,40);return;}const maxN=rows[0].n,x=112,y=22,ww=w-x-22,bh=Math.min(22,(h-50)/rows.length-5);rows.forEach((r,i)=>{let yy=y+i*(bh+5),bw=r.n/maxN*ww;ctx.fillStyle='#2667a8';ctx.fillRect(x,yy,bw,bh);ctx.fillStyle='#152238';ctx.textAlign='right';ctx.fillText(r.genre.length>17?r.genre.slice(0,16)+'…':r.genre,x-7,yy+bh-5);ctx.textAlign='left';ctx.fillStyle='#fff';if(bw>45)ctx.fillText(fmt(r.n),x+bw-35,yy+bh-5);ctx.fillStyle='#152238';ctx.fillText(r.r.toFixed(2),Math.min(x+bw+7,w-30),yy+bh-5);});}
function drawScatter(data){const {ctx,w,h}=canvas('scatterChart');base(ctx,w,h);const rows=data.filter(x=>x.rating_count!==null);if(!rows.length){ctx.fillText('No albums with rating counts match these filters.',20,40);return;}const x=54,y=18,ww=w-78,hh=h-58, minX=Math.log10(Math.max(1,Math.min(...rows.map(r=>r.rating_count)))),maxX=Math.log10(Math.max(...rows.map(r=>r.rating_count))),minY=1.5,maxY=4.5;axes(ctx,x,y,ww,hh,['10²','10³','10⁴','10⁵'],['1.5','2.25','3.0','3.75','4.5']);rows.forEach(r=>{let xx=x+(Math.log10(r.rating_count)-minX)/(maxX-minX)*ww,yy=y+hh-(r.avg_rating-minY)/(maxY-minY)*hh;ctx.fillStyle='#2667a8aa';ctx.beginPath();ctx.arc(xx,yy,3,0,Math.PI*2);ctx.fill();});ctx.fillStyle='#637083';ctx.fillText('Rating count (log scale)',x+ww/2-52,h-5);}
window.addEventListener('resize',render); setup();
</script>
</body></html>'''

(OUT / "sound_check_dashboard.html").write_text(html, encoding="utf-8")
print(OUT / "sound_check_dashboard.html")
