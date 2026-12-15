/**
 * app.js — Rodman Historic Feats v3
 *
 * Pages: index, ranking, timeline, career
 * Features:
 *   - Animated value counters
 *   - Share button
 *   - Sound design (Web Audio API)
 *   - Did You Know panel (per feat, static)
 *   - Head-to-Head comparison drawer
 *   - Timeline animated bar chart
 *   - Career Arc animated line chart (SVG)
 */

// Same origin: the backend serves this file, so relative URLs work on any host or port.
const API_BASE = "";

// ============================================================
// STATIC DATA
// ============================================================

/** One wild fact per feat — shown in the Did You Know panel */
const DID_YOU_KNOW = {
  rebounding_titles: {
    headline: "Seven. Consecutive. Titles.",
    fact: "Rodman won the rebounding crown in 1991–92 with Detroit — a team that was his rival. He then moved to San Antonio and kept winning. Then Chicago. The titles followed him across three franchises, three coaches, and three different offensive systems. Since 1973–74 the next best is Moses Malone, with six.",
    emoji: "👑",
  },
  season_rpg: {
    headline: "Shorter than most power forwards. Didn't care.",
    fact: "Rodman's 18.7 RPG in 1991–92 is the highest league-leading average of the last 50 seasons. He pulled this off at 6'7\" — shorter than almost every center and most power forwards he competed against. His secret: he watched film obsessively and calculated where each teammate's shot would land before it left their hands.",
    emoji: "📐",
  },
  offensive_rebounds_season: {
    headline: "He studied shooters like a scientist.",
    fact: "Rodman once explained that he mentally mapped every teammate's shooting arc and spin to predict the direction of a missed shot. He didn't just outwork people for offensive rebounds — he outthought them. He would position himself before the ball left the shooter's hands, often while defenders were still watching the flight path.",
    emoji: "🧪",
  },
  consecutive_titles: {
    headline: "He was 36. Still averaging 15 RPG.",
    fact: "The streak ended after the 1997–98 season — not because someone outrebounded him, but because Rodman was aging out of the game. He was 36 years old in that final title season and still pulled 15 RPG. Nobody else in NBA history has more than five in a row: Moses Malone, from 1980–81 to 1984–85.",
    emoji: "🕰️",
  },
};


/** Career stats for head-to-head comparison. Shown when user clicks a ranking entry. */
const PLAYER_STATS = {
  "Dennis Rodman": {
    seasons: 14, career_rpg: 13.1, best_rpg: 18.7,
    career_ppg: 7.3,  career_apg: 1.8,  career_spg: 0.7, career_bpg: 0.6,
    reb_titles: 7, championships: 5, all_defensive: 8,
    note: "6'7\" PF / SF — The Worm",
  },
  "Wilt Chamberlain": {
    seasons: 14, career_rpg: 22.9, best_rpg: 27.2,
    career_ppg: 30.1, career_apg: 4.4,  career_spg: null, career_bpg: null,
    reb_titles: 11, championships: 2, all_defensive: 0,
    note: "7'1\" C — The Big Dipper (pre-1980 era)",
  },
  "Moses Malone": {
    seasons: 21, career_rpg: 12.2, best_rpg: 17.6,
    career_ppg: 20.3, career_apg: 1.4,  career_spg: 0.8, career_bpg: 1.3,
    reb_titles: 6, championships: 1, all_defensive: 0,
    note: "6'10\" C — Chairman of the Boards",
  },
  "Hakeem Olajuwon": {
    seasons: 18, career_rpg: 11.1, best_rpg: 14.0,
    career_ppg: 21.8, career_apg: 2.5,  career_spg: 1.7, career_bpg: 3.1,
    reb_titles: 2, championships: 2, all_defensive: 5,
    note: "7'0\" C — The Dream",
  },
  "Dikembe Mutombo": {
    seasons: 18, career_rpg: 10.3, best_rpg: 13.0,
    career_ppg: 9.8,  career_apg: 1.5,  career_spg: 0.5, career_bpg: 3.3,
    reb_titles: 2, championships: 0, all_defensive: 8,
    note: "7'2\" C — Finger Wag",
  },
  "Kevin Garnett": {
    seasons: 21, career_rpg: 10.0, best_rpg: 13.9,
    career_ppg: 17.8, career_apg: 3.7,  career_spg: 1.3, career_bpg: 1.4,
    reb_titles: 4, championships: 1, all_defensive: 9,
    note: "6'11\" PF — The Big Ticket",
  },
  "Dwight Howard": {
    seasons: 19, career_rpg: 11.8, best_rpg: 14.5,
    career_ppg: 16.9, career_apg: 1.5,  career_spg: 0.9, career_bpg: 2.1,
    reb_titles: 5, championships: 0, all_defensive: 5,
    note: "6'10\" C — Superman",
  },
  "Andre Drummond": {
    seasons: 12, career_rpg: 13.8, best_rpg: 17.8,
    career_ppg: 14.0, career_apg: 1.6,  career_spg: 1.2, career_bpg: 1.6,
    reb_titles: 4, championships: 0, all_defensive: 0,
    note: "6'10\" C",
  },
  "Bill Russell": {
    seasons: 13, career_rpg: 22.5, best_rpg: 24.7,
    career_ppg: 15.1, career_apg: 4.3,  career_spg: null, career_bpg: null,
    reb_titles: 4, championships: 11, all_defensive: 0,
    note: "6'10\" C — 11 rings (pre-1980 era)",
  },
};

/** Rodman's career stats by season — used in career.html */
const CAREER_DATA = [
  { season: "86-87", team: "DET", rpg: 4.3,  champion: false, title: false },
  { season: "87-88", team: "DET", rpg: 8.7,  champion: false, title: false },
  { season: "88-89", team: "DET", rpg: 9.4,  champion: true,  title: false },
  { season: "89-90", team: "DET", rpg: 9.7,  champion: true,  title: false },
  { season: "90-91", team: "DET", rpg: 12.5, champion: false, title: false },
  { season: "91-92", team: "DET", rpg: 18.7, champion: false, title: true  },
  { season: "92-93", team: "DET", rpg: 18.3, champion: false, title: true  },
  { season: "93-94", team: "SAS", rpg: 17.3, champion: false, title: true  },
  { season: "94-95", team: "SAS", rpg: 16.8, champion: false, title: true  },
  { season: "95-96", team: "CHI", rpg: 14.9, champion: true,  title: true  },
  { season: "96-97", team: "CHI", rpg: 16.1, champion: true,  title: true  },
  { season: "97-98", team: "CHI", rpg: 15.0, champion: true,  title: true  },
  { season: "98-99", team: "LAL", rpg: 11.2, champion: false, title: false },
  { season: "99-00", team: "DAL", rpg: 14.3, champion: false, title: false },
];

/** Rebounding title streak data — used in timeline.html */
const TITLE_STREAK = [
  { season: "1991–92", team: "DET", rpg: 18.7, champion: false },
  { season: "1992–93", team: "DET", rpg: 18.3, champion: false },
  { season: "1993–94", team: "SAS", rpg: 17.3, champion: false },
  { season: "1994–95", team: "SAS", rpg: 16.8, champion: false },
  { season: "1995–96", team: "CHI", rpg: 14.9, champion: true  },
  { season: "1996–97", team: "CHI", rpg: 16.1, champion: true  },
  { season: "1997–98", team: "CHI", rpg: 15.0, champion: true  },
];

const TEAM_COLORS = { DET: "#C8102E", SAS: "#C4CED4", CHI: "#CE1141" };


// ============================================================
// SOUND ENGINE
// ============================================================

const Sound = (() => {
  let ctx = null;
  let enabled = true;
  try {
    const s = localStorage.getItem("rodman_sound");
    if (s !== null) enabled = s === "true";
  } catch (_) {}

  function getCtx() {
    if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }
  function setEnabled(val) {
    enabled = val;
    try { localStorage.setItem("rodman_sound", String(val)); } catch (_) {}
  }
  function playCrowdHum(dur = 1.2) {
    if (!enabled) return;
    const c = getCtx(), n = c.sampleRate * dur;
    const buf = c.createBuffer(1, n, c.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * 0.15;
    const src = c.createBufferSource(); src.buffer = buf;
    const bpf = c.createBiquadFilter(); bpf.type = "bandpass"; bpf.frequency.value = 800; bpf.Q.value = 0.4;
    const gain = c.createGain();
    gain.gain.setValueAtTime(0, c.currentTime);
    gain.gain.linearRampToValueAtTime(0.4, c.currentTime + 0.3);
    gain.gain.linearRampToValueAtTime(0, c.currentTime + dur);
    src.connect(bpf); bpf.connect(gain); gain.connect(c.destination);
    src.start(); src.stop(c.currentTime + dur);
  }
  function playBuzzer() {
    if (!enabled) return;
    const c = getCtx(), osc = c.createOscillator(), gain = c.createGain();
    osc.type = "square";
    osc.frequency.setValueAtTime(220, c.currentTime);
    osc.frequency.exponentialRampToValueAtTime(110, c.currentTime + 0.5);
    gain.gain.setValueAtTime(0.18, c.currentTime);
    gain.gain.linearRampToValueAtTime(0, c.currentTime + 0.5);
    osc.connect(gain); gain.connect(c.destination);
    osc.start(); osc.stop(c.currentTime + 0.5);
  }
  function playChime() {
    if (!enabled) return;
    const c = getCtx();
    [523, 659, 784].forEach((freq, i) => {
      const osc = c.createOscillator(), gain = c.createGain();
      osc.type = "sine"; osc.frequency.value = freq;
      const t = c.currentTime + i * 0.1;
      gain.gain.setValueAtTime(0.12, t);
      gain.gain.exponentialRampToValueAtTime(0.001, t + 0.6);
      osc.connect(gain); gain.connect(c.destination);
      osc.start(t); osc.stop(t + 0.6);
    });
  }
  return { playCrowdHum, playBuzzer, playChime, setEnabled, get enabled() { return enabled; } };
})();

function initSoundToggle() {
  const btn = document.getElementById("soundToggle");
  const icon = document.getElementById("soundIcon");
  if (!btn) return;
  const upd = () => {
    icon.textContent = Sound.enabled ? "🔊" : "🔇";
    btn.setAttribute("aria-pressed", String(Sound.enabled));
  };
  upd();
  btn.addEventListener("click", () => {
    Sound.setEnabled(!Sound.enabled);
    upd();
    if (Sound.enabled) Sound.playCrowdHum(0.6);
  });
}


// ============================================================
// ANIMATED COUNTER
// ============================================================

const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function formatValue(value, decimals) {
  return decimals > 0 ? value.toFixed(decimals) : value.toLocaleString("en-US");
}

function animateCounter(el, end, decimals = 0, ms = 1000) {
  if (REDUCED_MOTION) return;   // the final value is already in the markup
  const start = performance.now();
  const ease = t => 1 - Math.pow(1 - t, 3);
  function step(now) {
    const p = Math.min((now - start) / ms, 1);
    const v = p < 1 ? end * ease(p) : end;
    el.textContent = formatValue(decimals > 0 ? v : Math.floor(v), decimals);
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}


// ============================================================
// PAGE ROUTER
// ============================================================

const path = window.location.pathname;
initSoundToggle();

if      (path.includes("ranking"))  initRankingPage();
else if (path.includes("timeline")) initTimelinePage();
else if (path.includes("career"))   initCareerPage();
else                                 initIndexPage();


// ============================================================
// INDEX PAGE
// ============================================================

window.addEventListener("pageshow", () => {
  document.getElementById("loadingOverlay")?.classList.remove("visible");
});

async function initIndexPage() {
  const grid    = document.getElementById("featsGrid");
  const overlay = document.getElementById("loadingOverlay");
  try {
    const data = await apiFetch("/api/feats");
    renderFeatCards(data.feats, grid, overlay);
  } catch (err) {
    grid.innerHTML = `
      <div class="error-state" style="grid-column:1/-1">
        <div class="error-icon">⚠️</div>
        <h3>Couldn't Load the Feats</h3>
        <p>Something went wrong on our side. Please reload the page.</p>
      </div>`;
  }
}

function renderFeatCards(feats, grid, overlay) {
  grid.innerHTML = "";
  feats.forEach(feat => {
    const card = document.createElement("a");
    card.className = "feat-card";
    card.href = `/ranking?feat=${encodeURIComponent(feat.id)}`;
    card.innerHTML = `
      <span class="feat-icon" aria-hidden="true">${esc(feat.icon)}</span>
      <div class="feat-title">${esc(feat.title)}</div>
      <div class="feat-subtitle">${esc(feat.subtitle)}</div>
      <p class="feat-description">${esc(feat.description)}</p>
      <span class="feat-arrow" aria-hidden="true">→</span>
    `;
    card.addEventListener("click", () => {
      Sound.playBuzzer();
      overlay.classList.add("visible");
    });
    grid.appendChild(card);
  });
}


// ============================================================
// RANKING PAGE
// ============================================================

async function initRankingPage() {
  const params  = new URLSearchParams(window.location.search);
  const featId  = params.get("feat");
  const overlay = document.getElementById("loadingOverlay");
  const header  = document.getElementById("rankingHeader");
  const list    = document.getElementById("rankingList");
  const errorEl = document.getElementById("errorState");

  if (!featId) { showError(errorEl, list, "No feat was selected."); return; }
  overlay.classList.add("visible");

  try {
    const data = await apiFetch(`/api/feats/${encodeURIComponent(featId)}/ranking`);
    overlay.classList.remove("visible");
    renderRankingHeader(data, header);
    renderRankingList(data, list);
    renderDidYouKnow(featId);
    initH2HDrawer();
  } catch (err) {
    overlay.classList.remove("visible");
    showError(errorEl, list, err.status === 404
      ? "This feat doesn't exist."
      : "Something went wrong on our side. Please try again.");
  }
}

function renderRankingHeader(data, container) {
  container.innerHTML = `
    <span class="feat-icon-lg" aria-hidden="true">${esc(data.icon)}</span>
    <h1>${esc(data.title)}</h1>
    <p class="subtitle">${esc(data.subtitle)}</p>
    <div class="header-actions">
      <span class="source-badge snapshot">Source: ${esc(data.source)} · checked ${esc(data.as_of)}</span>
      <button class="share-btn" id="shareBtn"><span id="shareLabel">⬡ Share</span></button>
    </div>
    <p class="scope-note">${esc(data.scope)}</p>
  `;
  document.getElementById("shareBtn").addEventListener("click", handleShare);
}

function handleShare() {
  const url = window.location.href;
  const label = document.getElementById("shareLabel");
  const btn   = document.getElementById("shareBtn");
  const copy = () => {
    label.textContent = "✓ Copied!";
    btn.classList.add("share-copied");
    Sound.playChime();
    setTimeout(() => { label.textContent = "⬡ Share"; btn.classList.remove("share-copied"); }, 2200);
  };
  navigator.clipboard ? navigator.clipboard.writeText(url).then(copy).catch(() => fallbackCopy(url, copy))
                      : fallbackCopy(url, copy);
}
function fallbackCopy(text, cb) {
  const i = document.createElement("input"); i.value = text;
  document.body.appendChild(i); i.select(); document.execCommand("copy");
  document.body.removeChild(i); cb();
}

function renderRankingList(data, container) {
  container.innerHTML = "";
  if (!data.ranking?.length) {
    container.innerHTML = `<p style="color:var(--text-muted);text-align:center;padding:2rem;">No ranking data.</p>`;
    return;
  }
  data.ranking.forEach((player, index) => {
    const isFirst  = player.rank === 1;
    const isRodman = player.is_rodman;
    let classes = "ranking-item";
    if (isFirst)  classes += " rank-first";
    if (isRodman) classes += " is-rodman";

    const wormBadge  = isRodman ? `<div><span class="worm-badge">🐛 The Worm</span></div>` : "";
    const teamLabel  = player.team ? `<div class="player-team">${esc(player.team)}</div>` : "";
    const period     = player.season || player.seasons;
    const seasonInfo = period ? `<div class="player-team">${esc(period)}</div>` : "";
    const hasH2H     = !isRodman && Object.hasOwn(PLAYER_STATS, player.player);
    const h2hHint    = hasH2H ? `<span class="h2h-hint">⚡ vs Rodman</span>` : "";

    const item = document.createElement("div");
    item.className = classes;

    item.innerHTML = `
      <div class="rank-number">${esc(player.rank)}</div>
      <div class="player-info">
        <div class="player-name">${esc(player.player)}</div>
        ${wormBadge}${teamLabel}${seasonInfo}
      </div>
      <div class="player-value" style="text-align:right;">
        <span class="value-number">${esc(formatValue(player.value, data.decimals))}</span>
        <span class="value-unit">${esc(data.unit)}</span>
        <div>${h2hHint}</div>
      </div>
    `;

    if (hasH2H) {
      // The whole row opens the comparison, so it has to work as a button.
      item.style.cursor = "pointer";
      item.tabIndex = 0;
      item.setAttribute("role", "button");
      item.setAttribute("aria-label", `Compare ${player.player} with Dennis Rodman`);
      item.addEventListener("click", () => openH2H(player.player, item));
      item.addEventListener("keydown", e => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openH2H(player.player, item); }
      });
    }

    container.appendChild(item);

    setTimeout(() => {
      item.classList.add("visible");
      setTimeout(() => {
        const el = item.querySelector(".value-number");
        animateCounter(el, player.value, data.decimals);
        if (isFirst && isRodman) Sound.playChime();
      }, 150);
    }, 70 * index);
  });
}


// ============================================================
// DID YOU KNOW PANEL
// ============================================================

function renderDidYouKnow(featId) {
  const panel = document.getElementById("dykPanel");
  const dyk   = DID_YOU_KNOW[featId];
  if (!panel || !dyk) return;

  panel.style.display = "block";
  panel.innerHTML = `
    <div class="dyk-icon" aria-hidden="true">${dyk.emoji}</div>
    <div class="dyk-body">
      <div class="dyk-label">DID YOU KNOW?</div>
      <div class="dyk-headline">${dyk.headline}</div>
      <p class="dyk-fact">${dyk.fact}</p>
    </div>
  `;

  // Animate in after a short delay so it doesn't compete with the ranking
  setTimeout(() => panel.classList.add("dyk-visible"), 900);
}


// ============================================================
// HEAD-TO-HEAD COMPARISON DRAWER
// ============================================================

function initH2HDrawer() {
  const overlay = document.getElementById("h2hOverlay");
  const close   = document.getElementById("h2hClose");
  overlay?.addEventListener("click", closeH2H);
  close?.addEventListener("click", closeH2H);
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeH2H(); });
}

let h2hOpener = null;

function openH2H(playerName, opener) {
  const rodman   = PLAYER_STATS["Dennis Rodman"];
  const opponent = PLAYER_STATS[playerName];
  if (!rodman || !opponent) return;
  h2hOpener = opener || null;

  Sound.playBuzzer();

  const content = document.getElementById("h2hContent");
  const drawer  = document.getElementById("h2hDrawer");
  const overlay = document.getElementById("h2hOverlay");

  const stats = [
    { label: "Career RPG",        rodman: rodman.career_rpg,   opp: opponent.career_rpg,   higher: true,  fmt: v => v?.toFixed(1) ?? "N/A" },
    { label: "Best Season RPG",   rodman: rodman.best_rpg,     opp: opponent.best_rpg,     higher: true,  fmt: v => v?.toFixed(1) ?? "N/A" },
    { label: "Reb Titles",        rodman: rodman.reb_titles,   opp: opponent.reb_titles,   higher: true,  fmt: v => v ?? "0" },
    { label: "Championships",     rodman: rodman.championships, opp: opponent.championships, higher: true, fmt: v => v ?? "0" },
    { label: "Career PPG",        rodman: rodman.career_ppg,   opp: opponent.career_ppg,   higher: true,  fmt: v => v?.toFixed(1) ?? "N/A" },
    { label: "All-Defensive",     rodman: rodman.all_defensive, opp: opponent.all_defensive, higher: true, fmt: v => v ?? "N/A" },
    { label: "Career BPG",        rodman: rodman.career_bpg,   opp: opponent.career_bpg,   higher: true,  fmt: v => v?.toFixed(1) ?? "N/A" },
    { label: "Seasons Played",    rodman: rodman.seasons,      opp: opponent.seasons,      higher: false, fmt: v => v ?? "N/A" },
  ];

  const rows = stats.map(s => {
    const rv = s.rodman, ov = s.opp;
    const rodmanWins = rv != null && ov != null && (s.higher ? rv > ov : rv < ov);
    const oppWins    = rv != null && ov != null && (s.higher ? ov > rv : ov < rv);
    return `
      <tr>
        <td class="h2h-val ${rodmanWins ? 'h2h-winner' : ''}">${s.fmt(rv)}</td>
        <td class="h2h-stat-label">${s.label}</td>
        <td class="h2h-val ${oppWins ? 'h2h-winner' : ''}">${s.fmt(ov)}</td>
      </tr>`;
  }).join("");

  content.innerHTML = `
    <div class="h2h-header">
      <div class="h2h-player h2h-rodman">
        <div class="h2h-name">Dennis Rodman</div>
        <div class="h2h-note">${rodman.note}</div>
        <span class="worm-badge" style="margin-top:0.4rem;display:inline-flex;">🐛 The Worm</span>
      </div>
      <div class="h2h-vs">VS</div>
      <div class="h2h-player">
        <div class="h2h-name">${esc(playerName)}</div>
        <div class="h2h-note">${opponent.note}</div>
      </div>
    </div>
    <table class="h2h-table"><tbody>${rows}</tbody></table>
    <p class="h2h-footer">Highlighted values = better stat. Career regular season stats.</p>
  `;

  overlay.classList.add("active");
  drawer.classList.add("open");
  document.getElementById("h2hClose")?.focus();
}

function closeH2H() {
  const drawer = document.getElementById("h2hDrawer");
  if (!drawer?.classList.contains("open")) return;
  drawer.classList.remove("open");
  document.getElementById("h2hOverlay")?.classList.remove("active");
  h2hOpener?.focus();
  h2hOpener = null;
}


// ============================================================
// TIMELINE PAGE — Animated bar chart
// ============================================================

function initTimelinePage() {
  const container = document.getElementById("timelineChart");
  if (!container) return;

  const maxRpg = Math.max(...TITLE_STREAK.map(d => d.rpg));

  container.innerHTML = TITLE_STREAK.map((d, i) => {
    const pct       = ((d.rpg / (maxRpg * 1.1)) * 100).toFixed(1);
    const color     = d.champion ? "var(--gold)" : TEAM_COLORS[d.team] || "var(--red)";
    const badge     = d.champion ? `<span class="bar-badge">💍 Champion</span>` : "";
    const teamLabel = `<span class="bar-team">${d.team}</span>`;

    return `
      <div class="bar-row" style="animation-delay:${i * 0.12}s">
        <div class="bar-season">${d.season}</div>
        <div class="bar-track">
          <div class="bar-fill"
               data-width="${pct}"
               style="background: ${color}; width: 0%;">
            <span class="bar-value">${d.rpg} RPG</span>
          </div>
        </div>
        <div class="bar-meta">${teamLabel}${badge}</div>
      </div>`;
  }).join("");

  // Trigger bar animations after a frame
  requestAnimationFrame(() => {
    container.querySelectorAll(".bar-fill").forEach((bar, i) => {
      setTimeout(() => {
        bar.style.width = bar.dataset.width + "%";
      }, 200 + i * 120);
    });
  });
}


// ============================================================
// CAREER ARC PAGE — SVG line chart
// ============================================================

function initCareerPage() {
  const wrapper = document.getElementById("careerChart");
  const cards   = document.getElementById("seasonCards");
  if (!wrapper) return;

  drawCareerChart(wrapper);
  renderSeasonCards(cards);
}

function drawCareerChart(container) {
  const W = container.clientWidth || 800;
  const H = 320;
  const PAD = { top: 30, right: 24, bottom: 50, left: 48 };
  const cW = W - PAD.left - PAD.right;
  const cH = H - PAD.top  - PAD.bottom;

  const xs = CAREER_DATA.map((_, i) => PAD.left + (i / (CAREER_DATA.length - 1)) * cW);
  const maxRpg = 20;
  const ys = CAREER_DATA.map(d => PAD.top + cH - (d.rpg / maxRpg) * cH);

  // Build polyline path
  const linePath = xs.map((x, i) => `${i === 0 ? "M" : "L"}${x},${ys[i]}`).join(" ");

  // Y-axis gridlines
  const gridLines = [5, 10, 15, 20].map(v => {
    const y = PAD.top + cH - (v / maxRpg) * cH;
    return `
      <line x1="${PAD.left}" y1="${y}" x2="${PAD.left + cW}" y2="${y}"
            stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
      <text x="${PAD.left - 6}" y="${y + 4}" text-anchor="end"
            font-size="10" fill="var(--text-muted)" font-family="var(--font-mono)">${v}</text>`;
  }).join("");

  // X-axis labels
  const xLabels = CAREER_DATA.map((d, i) => `
    <text x="${xs[i]}" y="${H - 10}" text-anchor="middle"
          font-size="9" fill="var(--text-muted)" font-family="var(--font-mono)"
          transform="rotate(-35 ${xs[i]} ${H - 10})">${d.season}</text>`
  ).join("");

  // Data points
  const points = CAREER_DATA.map((d, i) => {
    const r     = d.champion && d.title ? 8 : d.champion ? 7 : d.title ? 7 : 5;
    const color = d.champion && d.title ? "var(--gold)"
                : d.champion            ? "var(--gold)"
                : d.title               ? "var(--red)"
                : "var(--red)";
    const stroke = d.champion ? "var(--gold)" : "var(--red)";
    const inner  = d.champion ? `<circle cx="${xs[i]}" cy="${ys[i]}" r="3" fill="var(--black)"/>` : "";
    return `
      <circle cx="${xs[i]}" cy="${ys[i]}" r="${r}"
              fill="${color}" stroke="${stroke}" stroke-width="2"
              class="career-point" data-index="${i}" tabindex="0" role="img"
              aria-label="${d.season}, ${d.team}: ${d.rpg} rebounds per game${d.title ? ", rebounding title" : ""}${d.champion ? ", NBA champion" : ""}"
              style="cursor:pointer; transition: r 0.15s;"/>
      ${inner}`;
  }).join("");

  // Shaded area under the line
  const areaPath = linePath
    + ` L${xs[xs.length-1]},${PAD.top + cH} L${xs[0]},${PAD.top + cH} Z`;

  container.innerHTML = `
    <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg"
         style="width:100%;height:auto;overflow:visible;">
      <defs>
        <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"   stop-color="var(--red)" stop-opacity="0.25"/>
          <stop offset="100%" stop-color="var(--red)" stop-opacity="0"/>
        </linearGradient>
        <filter id="glow">
          <feGaussianBlur stdDeviation="2" result="blur"/>
          <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
      </defs>

      ${gridLines}

      <!-- Area fill -->
      <path d="${areaPath}" fill="url(#areaGrad)"/>

      <!-- Main line -->
      <path d="${linePath}" fill="none" stroke="var(--red)" stroke-width="2.5"
            filter="url(#glow)" stroke-linecap="round" stroke-linejoin="round"
            class="career-line"/>

      ${points}
      ${xLabels}

      <!-- Y-axis label -->
      <text x="${PAD.left - 32}" y="${PAD.top + cH / 2}" text-anchor="middle"
            font-size="10" fill="var(--text-muted)" font-family="var(--font-mono)"
            transform="rotate(-90 ${PAD.left - 32} ${PAD.top + cH / 2})">RPG</text>
    </svg>`;

  // Draw the line animating in
  const line = container.querySelector(".career-line");
  if (line) {
    const len = line.getTotalLength?.() || 1000;
    line.style.strokeDasharray  = len;
    line.style.strokeDashoffset = len;
    requestAnimationFrame(() => {
      line.style.transition = "stroke-dashoffset 1.8s ease";
      line.style.strokeDashoffset = "0";
    });
  }

  // Tooltip on hover
  const tooltip = document.getElementById("chartTooltip");
  container.querySelectorAll(".career-point").forEach(pt => {
    const show = () => {
      const idx = parseInt(pt.dataset.index, 10);
      const d   = CAREER_DATA[idx];
      const badges = [];
      if (d.champion) badges.push("💍 Champion");
      if (d.title)    badges.push("👑 Reb Title");
      tooltip.innerHTML = `
        <strong>${d.season} — ${d.team}</strong><br>
        ${d.rpg} RPG${badges.length ? "<br>" + badges.join(" · ") : ""}
      `;
      tooltip.style.display = "block";
      const rect = container.getBoundingClientRect();
      const dot  = pt.getBoundingClientRect();
      tooltip.style.left = (dot.right - rect.left + 8) + "px";
      tooltip.style.top  = (dot.top   - rect.top  - 10) + "px";
    };
    const hide = () => { tooltip.style.display = "none"; };
    pt.addEventListener("mouseenter", show);
    pt.addEventListener("mouseleave", hide);
    pt.addEventListener("focus", show);
    pt.addEventListener("blur", hide);
    pt.addEventListener("click", () => { show(); Sound.playChime(); });
  });
}

function renderSeasonCards(container) {
  if (!container) return;
  container.innerHTML = CAREER_DATA.map((d, i) => {
    const badges = [];
    if (d.champion) badges.push(`<span class="season-badge champ-badge">💍</span>`);
    if (d.title)    badges.push(`<span class="season-badge title-badge">👑</span>`);
    return `
      <div class="season-card ${d.champion ? 'is-champion' : ''} ${d.title ? 'is-title' : ''}"
           style="animation-delay:${i * 0.04}s">
        <div class="season-year">${d.season}</div>
        <div class="season-team">${d.team}</div>
        <div class="season-rpg">${d.rpg}</div>
        <div class="season-rpg-label">RPG</div>
        <div class="season-badges">${badges.join("")}</div>
      </div>`;
  }).join("");
}


// ============================================================
// SHARED UTILITIES
// ============================================================

async function apiFetch(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) {
    const err = new Error(`HTTP ${res.status}`);
    err.status = res.status;
    throw err;
  }
  return res.json();
}

/** Escape a value before putting it into an HTML template. */
function esc(value) {
  return String(value).replace(/[&<>"']/g, c => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));
}

function showError(errorEl, listEl, message) {
  if (listEl)  listEl.innerHTML = "";
  if (errorEl) {
    errorEl.style.display = "block";
    const p = errorEl.querySelector("p");
    if (p && message) p.textContent = message;
  }
}
