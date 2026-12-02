"""Rebuild the Sound Check dashboard from the cleaned album tables.

Run from this folder with the system Python (pandas is not required):

    python3 build_dashboard.py

The script writes index.html, a single page with the data embedded in it.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent


def blank_to_none(value):
    value = (value or "").strip()
    return value or None


def to_number(value):
    value = blank_to_none(value)
    if value is None:
        return None
    number = float(value)
    if number.is_integer():
        return int(number)
    return number


def load_albums(path):
    genres_by_position = defaultdict(list)
    with path.joinpath("album_genres.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            genres_by_position[int(row["position"])].append(row["genre"])

    albums = []
    with path.joinpath("albums_clean.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            position = int(row["position"])
            seen = set()
            genres = []
            for genre in genres_by_position.get(position, []):
                if genre not in seen:
                    seen.add(genre)
                    genres.append(genre)
            descriptors = [part.strip() for part in (row["descriptors"] or "").split(",") if part.strip()]
            albums.append({
                "position": position,
                "release_name": row["release_name"],
                "artist_name": row["artist_name"],
                "release_year": int(row["release_year"]),
                "decade": row["decade"],
                "main_genre": row["main_genre"],
                "genres": genres,
                "descriptors": descriptors,
                "avg_rating": to_number(row["avg_rating"]),
                "rating_count": to_number(row["rating_count"]),
                "review_count": to_number(row["review_count"]),
            })
    return albums


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sound Check: RYM Top 5,000 Albums</title>
<style>
  :root {
    --ink:#152238; --muted:#4d5b6b; --blue:#0072B2; --amber:#E69F00;
    --bg:#f4f7fb; --card:#fff; --line:#d5deea; --focus:#E69F00;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font-family:Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; }
  main { max-width:1500px; margin:auto; padding:28px 34px 48px; }
  header { background:linear-gradient(125deg,#152238,#214d7d); color:white; border-radius:18px; padding:28px 32px; }
  h1 { margin:0 0 8px; font-size:clamp(26px,4vw,42px); letter-spacing:-.03em; }
  header p { margin:0; color:#e4eef8; font-size:16px; max-width:920px; line-height:1.5; }
  .controls { margin:18px 0 8px; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:15px 18px; display:flex; flex-wrap:wrap; gap:14px; align-items:end; }
  label { font-size:12px; font-weight:750; color:var(--muted); display:flex; flex-direction:column; gap:6px; }
  label .hint { font-weight:500; font-size:11px; max-width:230px; line-height:1.35; }
  select, input[type="search"] { min-width:160px; border:1px solid #bfcbd9; border-radius:8px; padding:9px 10px; color:var(--ink); background:#fff; font-size:14px; }
  input[type="search"] { min-width:200px; }
  button, select, input { font-family:inherit; }
  button { border:0; border-radius:8px; background:var(--blue); color:white; padding:10px 15px; font-weight:700; cursor:pointer; }
  button:hover { background:#005a8c; }
  select:focus, input:focus, button:focus { outline:3px solid var(--focus); outline-offset:2px; }
  .status { margin:8px 2px 0; color:var(--muted); font-size:14px; min-height:1.3em; }
  .kpis { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px; margin:14px 0; }
  .kpi { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px 18px; }
  .kpi .label { color:var(--muted); font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.04em; }
  .kpi .value { font-size:28px; font-weight:800; margin-top:6px; }
  .kpi .sub { color:var(--muted); font-size:12px; margin-top:3px; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; min-width:0; }
  .wide { grid-column:1 / -1; }
  h2 { font-size:18px; margin:0 0 4px; }
  .section-label { margin:22px 0 8px; font-size:13px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); }
  .explain, .finding { margin:0 0 12px; color:var(--muted); font-size:13px; line-height:1.45; }
  .finding { color:var(--ink); background:#f3f8fc; border-left:4px solid var(--blue); padding:8px 10px; border-radius:0 8px 8px 0; }
  canvas { display:block; width:100%; }
  .legend { display:flex; gap:16px; color:var(--muted); font-size:12px; margin-top:8px; flex-wrap:wrap; align-items:center; }
  .swatch { display:inline-block; width:72px; height:10px; border-radius:99px; background:linear-gradient(90deg,#d6e6f2,#08306b); margin-right:6px; vertical-align:middle; }
  .dot { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:5px; background:var(--blue); }
  .callout { margin-top:10px; background:#fff8e8; border:1px solid #f0d48a; border-radius:10px; padding:10px 12px; font-size:14px; line-height:1.45; }
  .callout strong { font-weight:800; }
  .table-wrap { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:14px; }
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }
  th { font-size:12px; color:var(--muted); font-weight:750; }
  td.num, th.num { text-align:right; }
  .missing { color:#8a5a00; font-weight:800; }
  .tooltip { position:fixed; z-index:5; pointer-events:none; background:#152238; color:white; padding:8px 10px; border-radius:8px; font-size:13px; line-height:1.4; max-width:280px; display:none; }
  footer { margin-top:18px; color:var(--muted); font-size:12px; line-height:1.5; }
  @media (max-width:850px) {
    main { padding:16px; }
    .grid { grid-template-columns:1fr; }
    .wide { grid-column:auto; }
    .kpis { grid-template-columns:1fr 1fr; }
  }
</style>
</head>
<body>
<main>
  <header>
    <h1>Sound Check: The RYM Top 5,000 Albums</h1>
    <p>Compare average ratings, genres, and how many people rated the most popular albums on Rate Your Music. The list ranks albums by number of ratings, not by the score.</p>
  </header>
  <section class="controls" aria-label="Dashboard filters">
    <label>Decade
      <select id="decade"><option value="All">All decades</option></select>
    </label>
    <label>Genre
      <span class="hint">Long menu. Click a bar in the genre chart, or scroll the list.</span>
      <select id="genre"><option value="All">All genres</option></select>
    </label>
    <label>Descriptor
      <span class="hint">Mood words from the site, such as melancholic.</span>
      <select id="descriptor"><option value="All">All descriptors</option></select>
    </label>
    <label>Artist
      <span class="hint">Part of a name works. Cure finds The Cure.</span>
      <input id="artist" type="search" list="artistList" placeholder="Try Cure or Radiohead" autocomplete="off">
      <datalist id="artistList"></datalist>
    </label>
    <label>Minimum number of ratings
      <span class="hint">How many people rated it. This is not the 0.5 to 5 score.</span>
      <select id="minRatings">
        <option value="0">No minimum</option>
        <option value="4000">4,000+</option>
        <option value="10000">10,000+</option>
        <option value="25000">25,000+</option>
      </select>
    </label>
    <button id="reset" type="button">Reset filters</button>
  </section>
  <p class="status" id="status" aria-live="polite"></p>
  <section class="kpis" aria-label="Summary metrics">
    <div class="kpi"><div class="label">Albums shown</div><div class="value" id="kAlbums">–</div><div class="sub">after filters</div></div>
    <div class="kpi"><div class="label">Average rating</div><div class="value" id="kRating">–</div><div class="sub">0.5 to 5.0 scale</div></div>
    <div class="kpi"><div class="label">Most common genre</div><div class="value" id="kGenre">–</div><div class="sub">main genre of albums shown</div></div>
    <div class="kpi"><div class="label">Median release year</div><div class="value" id="kYear">–</div><div class="sub">among albums shown</div></div>
  </section>

  <p class="section-label">Overview</p>
  <section class="grid">
    <article class="card wide">
      <h2>Average rating by release decade</h2>
      <p class="explain">Each point is the mean average rating of albums released in that decade. Click a point to filter the whole dashboard to that decade. Hover for the album count.</p>
      <p class="finding" id="timeNote"></p>
      <canvas id="timeChart" aria-label="Average rating by decade"></canvas>
    </article>
  </section>

  <p class="section-label">Details</p>
  <section class="grid">
    <article class="card">
      <h2>Genre presence and average rating</h2>
      <p class="explain">Bar length is the number of albums tagged with that genre. One album can have several genres, so these counts can add up to more than the number of albums shown. Color repeats the average rating, and both numbers are printed. Click a bar to filter every view to that genre.</p>
      <p class="finding" id="genreNote"></p>
      <canvas id="genreChart" aria-label="Genres by album count and average rating"></canvas>
      <div class="legend"><span><i class="swatch"></i>Light blue is a lower average, dark blue is a higher average</span></div>
    </article>
    <article class="card">
      <h2>Audience attention versus average rating</h2>
      <p class="explain">Each point is an album. The horizontal axis is a log scale: 10k means 10,000 ratings, and each step is about ten times the one before it. A missing rating count is not drawn as zero. Hover a point for the album name.</p>
      <p class="finding" id="scatterNote"></p>
      <canvas id="scatterChart" aria-label="Rating count versus average rating"></canvas>
      <div class="legend"><span><i class="dot"></i>Album with a rating count</span></div>
      <div class="callout" id="missingNote"></div>
    </article>
    <article class="card wide">
      <h2>Albums in this selection</h2>
      <p class="explain" id="tableExplain">The highest-rated albums in the current filter. A missing rating count is labeled “No data” and is never shown as zero.</p>
      <div class="table-wrap">
        <table>
          <caption class="explain" id="tableCaption"></caption>
          <thead>
            <tr>
              <th>Album</th><th>Artist</th><th class="num">Year</th><th>Main genre</th>
              <th class="num">Average rating</th><th class="num">Rating count</th>
            </tr>
          </thead>
          <tbody id="albumRows"></tbody>
        </table>
      </div>
    </article>
  </section>
  <footer>Data: instructor-modified Rate Your Music top 5,000 albums, cleaned for this project. The ranking is based on number of ratings. One album, Silent Hill 2, has no rating count after cleaning, so the dashboard shows “No data” instead of zero.</footer>
</main>
<div class="tooltip" id="tip" role="tooltip"></div>
<script>
const DATA = __DASHBOARD_DATA__;
const ALBUMS = DATA.albums;
const $ = id => document.getElementById(id);
const fmt = n => Number(n).toLocaleString("en-US");
const prettyDescriptor = value => ({ malevocals: "male vocals", femalevocals: "female vocals" })[value] || value;
const albumWord = n => `${fmt(n)} album${n === 1 ? "" : "s"}`;
const avg = values => values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : null;
const unique = values => [...new Set(values)];
const hits = { time: [], genre: [], scatter: [] };
let hoverKey = "";

function esc(value) {
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function setup() {
  unique(ALBUMS.map(album => album.decade)).sort().forEach(decade => {
    $("decade").insertAdjacentHTML("beforeend", `<option value="${esc(decade)}">${esc(decade)}</option>`);
  });
  const genreCounts = {};
  ALBUMS.forEach(album => album.genres.forEach(genre => { genreCounts[genre] = (genreCounts[genre] || 0) + 1; }));
  Object.keys(genreCounts).sort((a, b) => a.localeCompare(b)).forEach(genre => {
    $("genre").insertAdjacentHTML("beforeend", `<option value="${esc(genre)}">${esc(genre)}</option>`);
  });
  const descriptorCounts = {};
  ALBUMS.forEach(album => album.descriptors.forEach(descriptor => { descriptorCounts[descriptor] = (descriptorCounts[descriptor] || 0) + 1; }));
  Object.entries(descriptorCounts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).forEach(([descriptor, count]) => {
    $("descriptor").insertAdjacentHTML("beforeend", `<option value="${esc(descriptor)}">${esc(prettyDescriptor(descriptor))} (${fmt(count)})</option>`);
  });
  unique(ALBUMS.map(album => album.artist_name)).sort((a, b) => a.localeCompare(b)).forEach(artist => {
    $("artistList").insertAdjacentHTML("beforeend", `<option value="${esc(artist)}"></option>`);
  });
  ["decade", "genre", "descriptor", "minRatings"].forEach(id => $(id).addEventListener("change", render));
  $("artist").addEventListener("input", render);
  $("reset").addEventListener("click", () => {
    $("decade").value = "All";
    $("genre").value = "All";
    $("descriptor").value = "All";
    $("artist").value = "";
    $("minRatings").value = "0";
    render();
  });
  document.querySelectorAll("canvas").forEach(canvas => {
    canvas.addEventListener("mousemove", event => onHover(canvas, event));
    canvas.addEventListener("mouseleave", () => { hoverKey = ""; $("tip").style.display = "none"; });
    canvas.addEventListener("click", event => onClick(canvas, event));
  });
  window.addEventListener("resize", render);
  render();
}

function inScope() {
  const decade = $("decade").value;
  const genre = $("genre").value;
  const descriptor = $("descriptor").value;
  const artist = $("artist").value.trim().toLowerCase();
  return ALBUMS.filter(album => {
    if (decade !== "All" && album.decade !== decade) return false;
    if (genre !== "All" && !album.genres.includes(genre)) return false;
    if (descriptor !== "All" && !album.descriptors.includes(descriptor)) return false;
    if (artist && !album.artist_name.toLowerCase().includes(artist)) return false;
    return true;
  });
}

function applyMinimum(albums) {
  const minimum = Number($("minRatings").value);
  if (!minimum) return albums;
  return albums.filter(album => album.rating_count !== null && album.rating_count >= minimum);
}

function render() {
  const scope = inScope();
  const data = applyMinimum(scope);
  const hiddenMissing = scope.filter(album => album.rating_count === null && !data.includes(album));
  updateStatus(data);
  updateKpis(data);
  drawTime(data);
  drawGenres(data);
  drawScatter(data);
  updateMissing(data, hiddenMissing);
  updateTable(data);
}

function updateStatus(data) {
  const parts = [`${fmt(data.length)} albums`];
  if ($("decade").value !== "All") parts.push($("decade").value);
  if ($("genre").value !== "All") parts.push($("genre").value);
  if ($("descriptor").value !== "All") parts.push(prettyDescriptor($("descriptor").value));
  if ($("artist").value.trim()) parts.push($("artist").value.trim());
  const minimum = Number($("minRatings").value);
  if (minimum) parts.push(`${fmt(minimum)}+ ratings`);
  $("status").textContent = parts.join(" · ");
}

function updateKpis(data) {
  $("kAlbums").textContent = fmt(data.length);
  const rating = avg(data.map(album => album.avg_rating));
  $("kRating").textContent = rating === null ? "–" : rating.toFixed(2);
  const years = data.map(album => album.release_year).sort((a, b) => a - b);
  $("kYear").textContent = years.length ? years[Math.floor(years.length / 2)] : "–";
  const counts = {};
  data.forEach(album => { counts[album.main_genre] = (counts[album.main_genre] || 0) + 1; });
  const top = Object.entries(counts).sort((a, b) => b[1] - a[1])[0];
  $("kGenre").textContent = top ? top[0] : "–";
}

function canvasBox(id, height) {
  const canvas = $(id);
  const width = canvas.getBoundingClientRect().width || 600;
  const ratio = window.devicePixelRatio || 1;
  canvas.style.height = height + "px";
  canvas.width = Math.max(1, Math.round(width * ratio));
  canvas.height = Math.round(height * ratio);
  const context = canvas.getContext("2d");
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, width, height);
  context.font = "12px ui-sans-serif, system-ui, sans-serif";
  context.lineWidth = 1;
  return { context, width, height };
}

function emptyMessage(context, text) {
  context.fillStyle = "#4d5b6b";
  context.fillText(text, 16, 36);
}

function ratingColor(value, low, high) {
  const span = high - low || 1;
  const t = Math.max(0, Math.min(1, (value - low) / span));
  const red = Math.round(214 + (8 - 214) * t);
  const green = Math.round(230 + (48 - 230) * t);
  const blue = Math.round(242 + (107 - 242) * t);
  return `rgb(${red}, ${green}, ${blue})`;
}

function drawTime(data) {
  const groups = {};
  data.forEach(album => { (groups[album.decade] ??= []).push(album.avg_rating); });
  const rows = Object.keys(groups).sort().map(decade => ({ decade, avg: avg(groups[decade]), n: groups[decade].length }));
  const { context, width, height } = canvasBox("timeChart", 320);
  hits.time = [];
  if (!rows.length) {
    emptyMessage(context, "No albums match these filters.");
    $("timeNote").textContent = "No decade average is available for this selection.";
    return;
  }
  const best = rows.slice().sort((a, b) => b.avg - a.avg)[0];
  let note;
  if (rows.length === 1) {
    note = `Only the ${best.decade} are shown, because the decade filter is on. The average is ${best.avg.toFixed(2)} from ${albumWord(best.n)}. Reset filters to compare the other decades.`;
  } else {
    note = `${best.decade} has the highest average rating in this selection (${best.avg.toFixed(2)} from ${albumWord(best.n)}).`;
    if (best.n < 50) note += " That decade includes relatively few albums, so the average is less stable.";
  }
  $("timeNote").textContent = note;

  const values = rows.map(row => row.avg);
  let min = Math.min(...values);
  let max = Math.max(...values);
  if (max - min < 0.2) { min -= 0.1; max += 0.1; }
  else { const pad = (max - min) * 0.2; min -= pad; max += pad; }
  const left = 54, top = 24, plotW = width - 78, plotH = height - 64;
  context.strokeStyle = "#d5deea";
  context.fillStyle = "#4d5b6b";
  context.textAlign = "right";
  for (let step = 0; step <= 4; step += 1) {
    const value = min + (max - min) * step / 4;
    const y = top + plotH - (value - min) / (max - min) * plotH;
    context.beginPath();
    context.moveTo(left, y);
    context.lineTo(left + plotW, y);
    context.stroke();
    context.fillText(value.toFixed(2), left - 8, y + 4);
  }
  context.textAlign = "center";
  rows.forEach((row, index) => {
    const x = left + (rows.length === 1 ? plotW / 2 : index * plotW / (rows.length - 1));
    context.fillStyle = "#4d5b6b";
    context.fillText(row.decade, x, top + plotH + 22);
    hits.time.push({ x, y: top + plotH - (row.avg - min) / (max - min) * plotH, row });
  });
  context.beginPath();
  context.strokeStyle = "#0072B2";
  context.lineWidth = 3;
  hits.time.forEach((point, index) => index ? context.lineTo(point.x, point.y) : context.moveTo(point.x, point.y));
  context.stroke();
  hits.time.forEach(point => {
    context.fillStyle = "#0072B2";
    context.beginPath();
    context.arc(point.x, point.y, 6, 0, Math.PI * 2);
    context.fill();
    context.fillStyle = "#152238";
    context.fillText(point.row.avg.toFixed(2), point.x, point.y - 12);
  });
  context.textAlign = "left";
  context.fillStyle = "#4d5b6b";
  context.fillText("Average rating (0.5 to 5)", left, 14);
}

function drawGenres(data) {
  const counts = {};
  data.forEach(album => {
    album.genres.forEach(genre => {
      (counts[genre] ??= []).push(album.avg_rating);
    });
  });
  const threshold = data.length >= 30 ? 5 : 1;
  let rows = Object.entries(counts).map(([genre, values]) => ({ genre, n: values.length, rating: avg(values) }));
  rows = rows.filter(row => row.n >= threshold).sort((a, b) => b.n - a.n).slice(0, 12);
  const height = Math.max(220, rows.length * 28 + 36);
  const { context, width } = canvasBox("genreChart", height);
  hits.genre = [];
  if (!rows.length) {
    emptyMessage(context, "No genres match these filters.");
    $("genreNote").textContent = "No genre comparison is available for this selection.";
    return;
  }
  const best = rows.slice().sort((a, b) => b.rating - a.rating)[0];
  $("genreNote").textContent = `${best.genre} has the highest average rating among the genres shown (${best.rating.toFixed(2)} across ${albumWord(best.n)}).`;
  const low = Math.min(...rows.map(row => row.rating));
  const high = Math.max(...rows.map(row => row.rating));
  const labelW = 150, left = labelW + 8, top = 8, plotW = width - left - 92, barH = 18;
  const maxN = rows[0].n;
  rows.forEach((row, index) => {
    const y = top + index * 28;
    const barW = Math.max(2, row.n / maxN * plotW);
    context.fillStyle = ratingColor(row.rating, low, high);
    context.fillRect(left, y, barW, barH);
    context.fillStyle = "#152238";
    context.textAlign = "right";
    context.fillText(row.genre.length > 22 ? row.genre.slice(0, 21) + "…" : row.genre, left - 8, y + 13);
    context.textAlign = "left";
    context.fillText(`${fmt(row.n)}   ${row.rating.toFixed(2)}`, left + barW + 6, y + 13);
    hits.genre.push({ x: left, y, w: Math.max(barW, 24), h: barH, row });
  });
}

function drawScatter(data) {
  const rows = data.filter(album => album.rating_count !== null);
  const { context, width, height } = canvasBox("scatterChart", 330);
  hits.scatter = [];
  if (!rows.length) {
    emptyMessage(context, "No albums with a rating count match these filters.");
    $("scatterNote").textContent = "No comparison of attention and rating is available for this selection.";
    return;
  }
  const ordered = rows.slice().sort((a, b) => a.rating_count - b.rating_count);
  const mid = Math.floor(ordered.length / 2);
  const lower = avg(ordered.slice(0, mid).map(album => album.avg_rating));
  const upper = avg(ordered.slice(mid).map(album => album.avg_rating));
  $("scatterNote").textContent = mid
    ? `In this selection, albums in the upper half of rating count average ${upper.toFixed(2)}, compared with ${lower.toFixed(2)} for the lower half.`
    : "Only one album with a rating count is in this selection.";
  const minX = Math.log10(Math.max(1, Math.min(...rows.map(album => album.rating_count))));
  const maxX = Math.log10(Math.max(...rows.map(album => album.rating_count)));
  const minY = Math.min(...rows.map(album => album.avg_rating));
  const maxY = Math.max(...rows.map(album => album.avg_rating));
  const y0 = minY - 0.15;
  const y1 = maxY + 0.15;
  const left = 54, top = 24, plotW = width - 78, plotH = height - 62;
  const xFor = value => left + (Math.log10(value) - minX) / (maxX - minX || 1) * plotW;
  const yFor = value => top + plotH - (value - y0) / (y1 - y0) * plotH;
  context.strokeStyle = "#d5deea";
  context.fillStyle = "#4d5b6b";
  context.textAlign = "right";
  for (let step = 0; step <= 4; step += 1) {
    const value = y0 + (y1 - y0) * step / 4;
    const y = yFor(value);
    context.beginPath();
    context.moveTo(left, y);
    context.lineTo(left + plotW, y);
    context.stroke();
    context.fillText(value.toFixed(2), left - 8, y + 4);
  }
  context.textAlign = "center";
  const xTicks = [];
  for (let power = Math.ceil(minX); power <= Math.floor(maxX); power += 1) xTicks.push(10 ** power);
  if (!xTicks.length) xTicks.push(rows[0].rating_count);
  xTicks.forEach(tick => {
    context.fillStyle = "#4d5b6b";
    context.fillText(tick >= 1000 ? `${Math.round(tick / 1000)}k` : fmt(tick), xFor(tick), top + plotH + 20);
  });
  rows.forEach(album => {
    const x = xFor(album.rating_count);
    const y = yFor(album.avg_rating);
    context.fillStyle = "rgba(0,114,178,0.45)";
    context.beginPath();
    context.arc(x, y, 3.5, 0, Math.PI * 2);
    context.fill();
    hits.scatter.push({ x, y, album });
  });
  context.textAlign = "left";
  context.fillStyle = "#4d5b6b";
  context.fillText("Average rating", 8, 14);
  context.textAlign = "center";
  context.fillText("Rating count (log scale)", left + plotW / 2, height - 8);
}

function updateMissing(data, hiddenMissing) {
  const shown = data.filter(album => album.rating_count === null);
  const note = $("missingNote");
  if (shown.length) {
    note.innerHTML = shown.map(album => `<strong>${esc(album.release_name)}</strong> by ${esc(album.artist_name)} has an average rating of ${album.avg_rating.toFixed(2)} and ${album.review_count === null ? "no review count" : `${fmt(album.review_count)} reviews`}. Rating count: <strong>No data</strong>. It is not plotted at zero.`).join("<br>");
  } else if (hiddenMissing.length) {
    note.innerHTML = hiddenMissing.map(album => `<strong>${esc(album.release_name)}</strong> is hidden by the minimum rating count because its rating count is missing, not because the count is zero. Rating count: <strong>No data</strong>.`).join("<br>");
  } else {
    note.textContent = "Every album in this selection has a rating count.";
  }
}

function updateTable(data) {
  const missing = data.filter(album => album.rating_count === null);
  const ranked = data.filter(album => album.rating_count !== null).sort((a, b) => b.avg_rating - a.avg_rating || a.release_name.localeCompare(b.release_name));
  const shown = missing.concat(ranked.slice(0, 12));
  $("tableCaption").textContent = data.length
    ? `Showing ${fmt(shown.length)} of ${fmt(data.length)} albums. Albums with no rating count are listed first, then the highest average ratings.`
    : "No albums match these filters.";
  $("albumRows").innerHTML = shown.map(album => `<tr>
    <td>${esc(album.release_name)}</td>
    <td>${esc(album.artist_name)}</td>
    <td class="num">${album.release_year}</td>
    <td>${esc(album.main_genre)}</td>
    <td class="num">${album.avg_rating.toFixed(2)}</td>
    <td class="num">${album.rating_count === null ? '<span class="missing">No data</span>' : fmt(album.rating_count)}</td>
  </tr>`).join("");
}

function pointer(canvas, event) {
  const rect = canvas.getBoundingClientRect();
  return { x: event.clientX - rect.left, y: event.clientY - rect.top };
}

function hitAt(canvas, point) {
  const key = canvas.id === "timeChart" ? "time" : canvas.id === "genreChart" ? "genre" : "scatter";
  if (key === "genre") {
    return hits.genre.find(hit => point.x >= hit.x && point.x <= hit.x + hit.w && point.y >= hit.y && point.y <= hit.y + hit.h) || null;
  }
  let nearest = null;
  let best = 14;
  hits[key].forEach(hit => {
    const distance = Math.hypot(hit.x - point.x, hit.y - point.y);
    if (distance < best) { best = distance; nearest = hit; }
  });
  return nearest;
}

function onHover(canvas, event) {
  const hit = hitAt(canvas, pointer(canvas, event));
  const tip = $("tip");
  if (!hit) { tip.style.display = "none"; hoverKey = ""; canvas.style.cursor = "default"; return; }
  canvas.style.cursor = canvas.id === "scatterChart" ? "default" : "pointer";
  let html = "";
  let key = "";
  if (hit.row && hit.row.decade) {
    key = hit.row.decade;
    html = `<strong>${esc(hit.row.decade)}</strong><br>Average rating ${hit.row.avg.toFixed(2)}<br>${fmt(hit.row.n)} albums`;
  } else if (hit.row) {
    key = hit.row.genre;
    html = `<strong>${esc(hit.row.genre)}</strong><br>${fmt(hit.row.n)} albums<br>Average rating ${hit.row.rating.toFixed(2)}`;
  } else {
    key = String(hit.album.position);
    const count = hit.album.rating_count === null ? "No data" : fmt(hit.album.rating_count);
    html = `<strong>${esc(hit.album.release_name)}</strong><br>${esc(hit.album.artist_name)}<br>Average rating ${hit.album.avg_rating.toFixed(2)}<br>Rating count ${count}`;
  }
  if (key !== hoverKey) hoverKey = key;
  tip.innerHTML = html;
  tip.style.display = "block";
  tip.style.left = Math.min(event.clientX + 14, window.innerWidth - 300) + "px";
  tip.style.top = (event.clientY + 14) + "px";
}

function onClick(canvas, event) {
  const hit = hitAt(canvas, pointer(canvas, event));
  if (!hit || !hit.row) return;
  if (hit.row.decade) $("decade").value = hit.row.decade;
  if (hit.row.genre) $("genre").value = hit.row.genre;
  render();
}

setup();
</script>
</body>
</html>
"""


def main():
    albums = load_albums(ROOT)
    payload = json.dumps({"albums": albums}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = TEMPLATE.replace("__DASHBOARD_DATA__", payload)
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    missing = sum(album["rating_count"] is None for album in albums)
    print(f"Wrote {out} with {len(albums)} albums; rating_count missing: {missing}")


if __name__ == "__main__":
    main()
