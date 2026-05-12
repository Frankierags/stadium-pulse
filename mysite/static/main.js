const leagueEl = document.getElementById("league");
const teamEl = document.getElementById("team");
const resetBtn = document.getElementById("resetBtn");
const continueBtn = document.getElementById("continueBtn");

const miniValue = document.getElementById("miniValue");
const previewPill = document.getElementById("previewPill");

const homeTeam = document.getElementById("homeTeam");
const awayTeam = document.getElementById("awayTeam");
const homeMeta = document.getElementById("homeMeta");
const awayMeta = document.getElementById("awayMeta");
const homeScore = document.getElementById("homeScore");
const awayScore = document.getElementById("awayScore");
const gameStatus = document.getElementById("gameStatus");

const TEAMS = {
  MLB: [
    "Arizona Diamondbacks","Atlanta Braves","Baltimore Orioles","Boston Red Sox","Chicago Cubs",
    "Chicago White Sox","Cincinnati Reds","Cleveland Guardians","Colorado Rockies","Detroit Tigers",
    "Houston Astros","Kansas City Royals","Los Angeles Angels","Los Angeles Dodgers","Miami Marlins",
    "Milwaukee Brewers","Minnesota Twins","New York Mets","New York Yankees","Oakland Athletics",
    "Philadelphia Phillies","Pittsburgh Pirates","San Diego Padres","San Francisco Giants","Seattle Mariners",
    "St. Louis Cardinals","Tampa Bay Rays","Texas Rangers","Toronto Blue Jays","Washington Nationals"
  ],
  NFL: [
    "Arizona Cardinals","Atlanta Falcons","Baltimore Ravens","Buffalo Bills","Carolina Panthers",
    "Chicago Bears","Cincinnati Bengals","Cleveland Browns","Dallas Cowboys","Denver Broncos",
    "Detroit Lions","Green Bay Packers","Houston Texans","Indianapolis Colts","Jacksonville Jaguars",
    "Kansas City Chiefs","Las Vegas Raiders","Los Angeles Chargers","Los Angeles Rams","Miami Dolphins",
    "Minnesota Vikings","New England Patriots","New Orleans Saints","New York Giants","New York Jets",
    "Philadelphia Eagles","Pittsburgh Steelers","San Francisco 49ers","Seattle Seahawks","Tampa Bay Buccaneers",
    "Tennessee Titans","Washington Commanders"
  ],
  NHL: [
    "Anaheim Ducks","Arizona Coyotes","Boston Bruins","Buffalo Sabres","Calgary Flames",
    "Carolina Hurricanes","Chicago Blackhawks","Colorado Avalanche","Columbus Blue Jackets","Dallas Stars",
    "Detroit Red Wings","Edmonton Oilers","Florida Panthers","Los Angeles Kings","Minnesota Wild",
    "Montreal Canadiens","Nashville Predators","New Jersey Devils","New York Islanders","New York Rangers",
    "Ottawa Senators","Philadelphia Flyers","Pittsburgh Penguins","San Jose Sharks","Seattle Kraken",
    "St. Louis Blues","Tampa Bay Lightning","Toronto Maple Leafs","Vancouver Canucks","Vegas Golden Knights",
    "Washington Capitals","Winnipeg Jets"
  ]
};

const LEAGUE_THEMES = {
  MLB: { a: "#1E88E5", b: "#E53935", bg1: "#070A12", bg2: "#050816" },
  NFL: { a: "#00A3FF", b: "#22C55E", bg1: "#070A12", bg2: "#050816" },
  NHL: { a: "#7C5CFF", b: "#00D4FF", bg1: "#070A12", bg2: "#050816" },
};

const TEAM_THEMES = {
  // --- CHICAGO (your core) ---
  "Chicago Bears":       { a: "#0B162A", b: "#C83803", bg1: "#070A12", bg2: "#02040A" },
  "Chicago Blackhawks":  { a: "#CF0A2C", b: "#000000", bg1: "#070A12", bg2: "#03030A" },
  "Arizona Diamondbacks": { a: "#A71930", b: "#E3D4AD", bg1: "#070A12", bg2: "#03030A" },
  "Atlanta Braves": { a: "#CE1141", b: "#13274F", bg1: "#070A12", bg2: "#03030A" },
  "Baltimore Orioles": { a: "#DF4601", b: "#000000", bg1: "#070A12", bg2: "#03030A" },
  "Boston Red Sox": { a: "#BD3039", b: "#0C2340", bg1: "#070A12", bg2: "#03030A" },
  "Chicago Cubs": { a: "#0E3386", b: "#CC3433", bg1: "#060A14", bg2: "#030510" },
  "Chicago White Sox": { a: "#27251F", b: "#C4CED4", bg1: "#070A12", bg2: "#03030A" },
  "Cincinnati Reds": { a: "#C6011F", b: "#FFFFFF", bg1: "#070A12", bg2: "#03030A" },
  "Cleveland Guardians": { a: "#00385D", b: "#E50022", bg1: "#070A12", bg2: "#03030A" },
  "Colorado Rockies": { a: "#33006F", b: "#C4CED4", bg1: "#070A12", bg2: "#03030A" },
  "Detroit Tigers": { a: "#0C2340", b: "#FA4616", bg1: "#070A12", bg2: "#03030A" },
  "Houston Astros": { a: "#002D62", b: "#EB6E1F", bg1: "#070A12", bg2: "#03030A" },
  "Kansas City Royals": { a: "#004687", b: "#BD9B60", bg1: "#070A12", bg2: "#03030A" },
  "Los Angeles Angels": { a: "#BA0021", b: "#003263", bg1: "#070A12", bg2: "#03030A" },
  "Los Angeles Dodgers": { a: "#005A9C", b: "#FFFFFF", bg1: "#070A12", bg2: "#030510" },
  "Miami Marlins": { a: "#00A3E0", b: "#EF3340", bg1: "#070A12", bg2: "#03030A" },
  "Milwaukee Brewers": { a: "#12284B", b: "#FFC52F", bg1: "#070A12", bg2: "#03030A" },
  "Minnesota Twins": { a: "#002B5C", b: "#D31145", bg1: "#070A12", bg2: "#03030A" },
  "New York Mets": { a: "#002D72", b: "#FF5910", bg1: "#070A12", bg2: "#03030A" },
  "New York Yankees": { a: "#0C2340", b: "#C4CED4", bg1: "#070A12", bg2: "#03030A" },
  "Oakland Athletics": { a: "#003831", b: "#EFB21E", bg1: "#070A12", bg2: "#03030A" },
  "Philadelphia Phillies": { a: "#E81828", b: "#002D72", bg1: "#070A12", bg2: "#03030A" },
  "Pittsburgh Pirates": { a: "#FDB827", b: "#27251F", bg1: "#070A12", bg2: "#03030A" },
  "San Diego Padres": { a: "#2F241D", b: "#FFC425", bg1: "#070A12", bg2: "#03030A" },
  "San Francisco Giants": { a: "#FD5A1E", b: "#27251F", bg1: "#070A12", bg2: "#03030A" },
  "Seattle Mariners": { a: "#0C2C56", b: "#005C5C", bg1: "#070A12", bg2: "#03030A" },
  "St. Louis Cardinals": { a: "#C41E3A", b: "#FDB827", bg1: "#070A12", bg2: "#03030A" },
  "Tampa Bay Rays": { a: "#092C5C", b: "#8FBCE6", bg1: "#070A12", bg2: "#03030A" },
  "Texas Rangers": { a: "#003278", b: "#C0111F", bg1: "#070A12", bg2: "#03030A" },
  "Toronto Blue Jays": { a: "#134A8E", b: "#E8291C", bg1: "#070A12", bg2: "#03030A" },
  "Washington Nationals": { a: "#AB0003", b: "#14225A", bg1: "#070A12", bg2: "#03030A" },
};


function applyTheme({ a, b, bg1, bg2 } = {}) {
  const root = document.documentElement;

  root.style.setProperty("--team-a", a || "#7C5CFF");
  root.style.setProperty("--team-b", b || "#00D4FF");
  root.style.setProperty("--team-bg1", bg1 || "#070A12");
  root.style.setProperty("--team-bg2", bg2 || "#050816");
}



function setTeamsForLeague(league) {
  teamEl.innerHTML = "";
  const opt = document.createElement("option");
  opt.value = "";
  opt.textContent = "Select a team";
  opt.disabled = true;
  opt.selected = true;
  teamEl.appendChild(opt);

  (TEAMS[league] || []).forEach(t => {
    const o = document.createElement("option");
    o.value = t;
    o.textContent = t;
    teamEl.appendChild(o);
  });

  teamEl.disabled = false;
}

function updateSelectionUI() {
  const league = leagueEl.value || "";
  const team = teamEl.value || "";

  const hasBoth = Boolean(league && team);
  continueBtn.disabled = !hasBoth;

  if (!league && !team) {
    miniValue.textContent = "None";
    previewPill.textContent = "No team selected";
    gameStatus.textContent = "Choose a league and team to begin.";
    homeTeam.textContent = "Home";
    awayTeam.textContent = "Away";
    homeMeta.textContent = "—";
    awayMeta.textContent = "—";
    homeScore.textContent = "—";
    awayScore.textContent = "—";
    return;
  }

  if (league && !team) {
    miniValue.textContent = league;
    previewPill.textContent = `${league} selected`;
    gameStatus.textContent = `Pick a team in ${league}.`;
    return;
  }

    // Theme logic
  if (team && TEAM_THEMES[team]) {
    applyTheme(TEAM_THEMES[team]);
  } else if (league && LEAGUE_THEMES[league]) {
    applyTheme(LEAGUE_THEMES[league]);
  } else {
    applyTheme(); // default
  }



  miniValue.textContent = `${league} · ${team}`;
  previewPill.textContent = `${league} · ${team}`;

  const list = TEAMS[league] || [];
  const opponent = list.find(x => x !== team) || "Opponent";

  homeTeam.textContent = team;
  awayTeam.textContent = opponent;
  homeMeta.textContent = "Next game";
  awayMeta.textContent = "Upcoming";
  homeScore.textContent = "—";
  awayScore.textContent = "—";
  gameStatus.textContent = "UI is ready. Next: wire this to live scores.";
}

leagueEl.addEventListener("change", () => {
  setTeamsForLeague(leagueEl.value);
  updateSelectionUI();
});

teamEl.addEventListener("change", updateSelectionUI);

resetBtn.addEventListener("click", () => {
  leagueEl.selectedIndex = 0;
  teamEl.innerHTML = `<option value="" selected disabled>Select a team</option>`;
  teamEl.disabled = true;
  updateSelectionUI();
});

continueBtn.addEventListener("click", () => {
  const league = leagueEl.value;
  const team = teamEl.value;

  const url = `/game?league=${encodeURIComponent(league)}&team=${encodeURIComponent(team)}`;
  window.location.href = url;
});


updateSelectionUI();
