from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime, timedelta
from threading import Timer

WLED_IP = "http://192.168.137.159"  # replace once you get WLED IP
LED_COUNT = 300  # change to your actual LED count
quarter = LED_COUNT // 4
half = LED_COUNT // 2

TEAM_THEMES = {
    "Arizona Diamondbacks": {"a": "#A71930", "b": "#E3D4AD"},
    "Atlanta Braves": {"a": "#CE1141", "b": "#13274F"},
    "Baltimore Orioles": {"a": "#DF4601", "b": "#000000"},
    "Boston Red Sox": {"a": "#BD3039", "b": "#0C2340"},
    "Chicago Cubs": {"a": "#0E3386", "b": "#CC3433"},
    "Chicago White Sox": {"a": "#27251F", "b": "#C4CED4"},
    "Cincinnati Reds": {"a": "#C6011F", "b": "#FFFFFF"},
    "Cleveland Guardians": {"a": "#00385D", "b": "#E50022"},
    "Colorado Rockies": {"a": "#33006F", "b": "#C4CED4"},
    "Detroit Tigers": {"a": "#0C2340", "b": "#FA4616"},
    "Houston Astros": {"a": "#002D62", "b": "#EB6E1F"},
    "Kansas City Royals": {"a": "#004687", "b": "#BD9B60"},
    "Los Angeles Angels": {"a": "#BA0021", "b": "#003263"},
    "Los Angeles Dodgers": {"a": "#005A9C", "b": "#FFFFFF"},
    "Miami Marlins": {"a": "#00A3E0", "b": "#EF3340"},
    "Milwaukee Brewers": {"a": "#12284B", "b": "#FFC52F"},
    "Minnesota Twins": {"a": "#002B5C", "b": "#D31145"},
    "New York Mets": {"a": "#002D72", "b": "#FF5910"},
    "New York Yankees": {"a": "#0C2340", "b": "#C4CED4"},
    "Oakland Athletics": {"a": "#003831", "b": "#EFB21E"},
    "Philadelphia Phillies": {"a": "#E81828", "b": "#002D72"},
    "Pittsburgh Pirates": {"a": "#FDB827", "b": "#27251F"},
    "San Diego Padres": {"a": "#2F241D", "b": "#FFC425"},
    "San Francisco Giants": {"a": "#FD5A1E", "b": "#27251F"},
    "Seattle Mariners": {"a": "#0C2C56", "b": "#005C5C"},
    "St. Louis Cardinals": {"a": "#C41E3A", "b": "#FDB827"},
    "Tampa Bay Rays": {"a": "#092C5C", "b": "#8FBCE6"},
    "Texas Rangers": {"a": "#003278", "b": "#C0111F"},
    "Toronto Blue Jays": {"a": "#134A8E", "b": "#E8291C"},
    "Washington Nationals": {"a": "#AB0003", "b": "#14225A"},
}

def hex_to_rgb(hex_color):
    hex_color = hex_color.replace("#", "")
    return [
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16)
    ]


def send_wled(payload):
    try:
        r = requests.post(f"{WLED_IP}/json/state", json=payload, timeout=1)
        return r.ok
    except Exception as e:
        print("WLED error:", e)
        return False
    
    

app = Flask(__name__)



@app.get("/")
def home():
    return render_template("index.html")


@app.get("/game")
def game():
    league = request.args.get("league", "")
    team = request.args.get("team", "")
    return render_template("game.html", league=league, team=team)


@app.get("/api/game")
def api_game():
    league = (request.args.get("league") or "").upper().strip()
    team = (request.args.get("team") or "").strip()
    date = (request.args.get("date") or datetime.now().strftime("%Y-%m-%d")).strip()

    if not league or not team:
        return jsonify({"ok": False, "error": "Missing league or team"}), 400

    try:
        if league == "NHL":
            game_data = get_nhl_game(team, date)
        elif league == "MLB":
            game_data = get_mlb_game(team, date)
        elif league == "NFL":
            game_data = get_nfl_game(team, date)
        else:
            return jsonify({"ok": False, "error": "Unsupported league"}), 400

        return jsonify({"ok": True, "league": league, "team": team, "date": date, "game": game_data})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500



@app.get("/api/next")
def api_next():
    league = (request.args.get("league") or "").upper().strip()
    team = (request.args.get("team") or "").strip()

    if not league or not team:
        return jsonify({"ok": False, "error": "Missing league or team"}), 400

    try:
        if league == "MLB":
            game_data = get_mlb_next_game(team, days_ahead=60)
        else:
            return jsonify({"ok": False, "error": "Next-game endpoint only wired for MLB right now"}), 400

        return jsonify({"ok": True, "league": league, "team": team, "game": game_data})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500



@app.get("/api/mlb/game")
def api_mlb_game_by_pk():
    game_pk = request.args.get("gamePk")
    if not game_pk:
        return jsonify({"ok": False, "error": "Missing gamePk"}), 400

    try:
        game_data = get_mlb_game_by_pk(int(game_pk))
        return jsonify({"ok": True, "game": game_data})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500



def get_nhl_game(team_name: str, date_yyyy_mm_dd: str):
    url = "https://api-web.nhle.com/v1/schedule/now"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    sched = r.json()

    days = sched.get("gameWeek", []) or []

    games_found = []
    for day in days:
        if not isinstance(day, dict):
            continue
        if day.get("date") == date_yyyy_mm_dd:
            games_found.extend(day.get("games", []) or [])

    if not games_found:
        for day in days:
            if not isinstance(day, dict):
                continue
            for g in (day.get("games", []) or []):
                start_utc = g.get("startTimeUTC", "") or ""
                if start_utc.startswith(date_yyyy_mm_dd):
                    games_found.append(g)

    team_lower = team_name.lower().strip()
    for g in games_found:
        home = (g.get("homeTeam", {}) or {}).get("name", "")
        away = (g.get("awayTeam", {}) or {}).get("name", "")
        if team_lower in home.lower() or team_lower in away.lower():
            state = g.get("gameState", "")
            return {
                "found": True,
                "status": state or "UNKNOWN",
                "startTimeUTC": g.get("startTimeUTC"),
                "home": {"name": home, "score": (g.get("homeTeam", {}) or {}).get("score")},
                "away": {"name": away, "score": (g.get("awayTeam", {}) or {}).get("score")},
            }

    return {"found": False, "status": "NO_GAME_TODAY"}



def get_mlb_game(team_name: str, date_yyyy_mm_dd: str):
    """Find a game on a specific date (tries Spring Training then Regular Season)."""
    url = "https://statsapi.mlb.com/api/v1/schedule"
    team_lower = team_name.lower().strip()

    for game_type in ["S", "R"]:  # Spring, Regular
        params = {"sportId": 1, "date": date_yyyy_mm_dd, "gameType": game_type}
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        sched = r.json()

        dates = sched.get("dates", [])
        if not dates:
            continue

        games = dates[0].get("games", []) or []
        for g in games:
            teams_obj = g.get("teams") or {}

            home_side = teams_obj.get("home") or {}
            away_side = teams_obj.get("away") or {}

            home_team = home_side.get("team") or {}
            away_team = away_side.get("team") or {}

            home_id = home_team.get("id")
            away_id = away_team.get("id")

            home_name = home_team.get("name", "")
            away_name = away_team.get("name", "")

            if team_lower in home_name.lower() or team_lower in away_name.lower():
                status = (((g.get("status") or {}).get("detailedState")) or "").upper()
                return {
                    "found": True,
                    "status": status or "UNKNOWN",
                    "startTimeUTC": g.get("gameDate"),
                    "home": {"id": home_id, "name": home_name, "score": home_side.get("score")},
                    "away": {"id": away_id, "name": away_name, "score": away_side.get("score")},
                    "gameType": game_type,
                    "gamePk": g.get("gamePk"),
                }

    return {"found": False, "status": "NO_GAME_TODAY"}


def get_mlb_game_by_pk(game_pk: int):
    """Get the latest status/scores for a specific MLB gamePk (for polling)."""
    url = "https://statsapi.mlb.com/api/v1/schedule"
    params = {"gamePk": game_pk}

    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    sched = r.json()

    dates = sched.get("dates", []) or []
    if not dates:
        return {"found": False, "status": "NOT_FOUND", "gamePk": game_pk}

    g = (dates[0].get("games", []) or [None])[0]
    if not g:
        return {"found": False, "status": "NOT_FOUND", "gamePk": game_pk}

    teams_obj = g.get("teams") or {}

    home_side = teams_obj.get("home") or {}
    away_side = teams_obj.get("away") or {}

    home_team = home_side.get("team") or {}
    away_team = away_side.get("team") or {}

    home_id = home_team.get("id")
    away_id = away_team.get("id")

    home_name = home_team.get("name", "")
    away_name = away_team.get("name", "")

    status = (((g.get("status") or {}).get("detailedState")) or "").upper()

    return {
        "found": True,
        "status": status or "UNKNOWN",
        "startTimeUTC": g.get("gameDate"),
        "home": {"id": home_id, "name": home_name, "score": home_side.get("score")},
        "away": {"id": away_id, "name": away_name, "score": away_side.get("score")},
        "gameType": (g.get("gameType") or "").upper(),
        "gamePk": g.get("gamePk"),
    }


def mlb_team_id_from_name(team_name: str) -> int | None:
    """Map a team name like 'Chicago Cubs' -> teamId."""
    url = "https://statsapi.mlb.com/api/v1/teams"
    r = requests.get(url, params={"sportId": 1}, timeout=10)
    r.raise_for_status()
    teams = r.json().get("teams", []) or []

    name_lower = team_name.lower().strip()

    
    for t in teams:
        if (t.get("name", "").lower() == name_lower) or (t.get("teamName", "").lower() == name_lower):
            return t.get("id")

    
    for t in teams:
        if name_lower in t.get("name", "").lower():
            return t.get("id")

    return None


def get_mlb_next_game(team_name: str, days_ahead: int = 60):
    """Find the next upcoming game (Spring + Regular) for a team."""
    team_id = mlb_team_id_from_name(team_name)
    if not team_id:
        return {"found": False, "status": "TEAM_NOT_FOUND"}

    today = datetime.now().date()
    end = today + timedelta(days=days_ahead)

    url = "https://statsapi.mlb.com/api/v1/schedule"
    params = {
        "sportId": 1,
        "teamId": team_id,
        "startDate": today.strftime("%Y-%m-%d"),
        "endDate": end.strftime("%Y-%m-%d"),
        "gameType": "S,R",
    }

    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    sched = r.json()

    for d in sched.get("dates", []) or []:
        for g in d.get("games", []) or []:
            game_date = g.get("gameDate")
            if not game_date:
                continue

            teams_obj = g.get("teams") or {}

            home_side = teams_obj.get("home") or {}
            away_side = teams_obj.get("away") or {}

            home_team = home_side.get("team") or {}
            away_team = away_side.get("team") or {}

            home_id = home_team.get("id")
            away_id = away_team.get("id")

            home_name = home_team.get("name", "")
            away_name = away_team.get("name", "")

            status = (((g.get("status") or {}).get("detailedState")) or "").upper()

            return {
                "found": True,
                "status": status or "UNKNOWN",
                "startTimeUTC": game_date,
                "home": {"id": home_id, "name": home_name, "score": home_side.get("score")},
                "away": {"id": away_id, "name": away_name, "score": away_side.get("score")},
                "gameType": (g.get("gameType") or "").upper(),
                "gamePk": g.get("gamePk"),
            }

    return {"found": False, "status": "NO_UPCOMING_GAMES_IN_WINDOW"}



def get_nfl_game(team_name: str, date_yyyy_mm_dd: str):
    url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
    params = {"dates": date_yyyy_mm_dd.replace("-", "")} 
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()

    events = data.get("events", []) or []
    team_lower = team_name.lower().strip()

    for ev in events:
        comps = ev.get("competitions", []) or []
        if not comps:
            continue
        comp = comps[0]
        competitors = comp.get("competitors", []) or []

        home = away = None
        for c in competitors:
            if c.get("homeAway") == "home":
                home = c
            elif c.get("homeAway") == "away":
                away = c

        home_name = (((home or {}).get("team") or {}).get("displayName")) or ""
        away_name = (((away or {}).get("team") or {}).get("displayName")) or ""

        if team_lower in home_name.lower() or team_lower in away_name.lower():
            state = ((ev.get("status") or {}).get("type") or {}).get("state", "")
            detail = ((ev.get("status") or {}).get("type") or {}).get("detail", "")
            return {
                "found": True,
                "status": (state or detail or "UNKNOWN").upper(),
                "startTimeUTC": (comp.get("date") or ev.get("date")),
                "home": {"name": home_name, "score": (home or {}).get("score")},
                "away": {"name": away_name, "score": (away or {}).get("score")},
            }

    return {"found": False, "status": "NO_GAME_TODAY"}


@app.get("/api/mlb/live")
def api_mlb_live():
    game_pk = request.args.get("gamePk")
    if not game_pk:
        return jsonify({"ok": False, "error": "Missing gamePk"}), 400

    try:
        url = f"https://statsapi.mlb.com/api/v1.1/game/{int(game_pk)}/feed/live"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        j = r.json()

        liveData = (j.get("liveData") or {})
        linescore = (liveData.get("linescore") or {})

        inning = linescore.get("currentInning")
        half = linescore.get("inningHalf")          
        outs = linescore.get("outs")
        balls = linescore.get("balls")
        strikes = linescore.get("strikes")

        offense = linescore.get("offense") or {}
        on_first = bool(offense.get("first"))
        on_second = bool(offense.get("second"))
        on_third = bool(offense.get("third"))

        plays = (liveData.get("plays") or {})
        all_plays = plays.get("allPlays") or []
        last_play = all_plays[-1] if all_plays else {}

        play_id = last_play.get("atBatIndex")
        result = (last_play.get("result") or {})
        event = result.get("event")
        event_type = result.get("eventType")
        description = result.get("description")

        about = last_play.get("about") or {}
        batting_team_id = (about.get("battingTeam") or {}).get("id")

        batter = (last_play.get("matchup") or {}).get("batter") or {}
        pitcher = (last_play.get("matchup") or {}).get("pitcher") or {}
        batter_name = batter.get("fullName")
        pitcher_name = pitcher.get("fullName")

        if not batter_name:
            batter_name = (offense.get("batter") or {}).get("fullName")
        if not pitcher_name:
            batter_side = (linescore.get("defense") or {}).get("pitcher") or {}
            pitcher_name = batter_side.get("fullName")

        return jsonify({
            "ok": True,
            "live": {
                "inning": inning,
                "half": half,
                "outs": outs,
                "balls": balls,
                "strikes": strikes,
                "onFirst": on_first,
                "onSecond": on_second,
                "onThird": on_third,
                "playId": play_id,
                "eventType": event_type,
                "event": event,
                "description": description,
                "battingTeamId": batting_team_id,
                "batter": batter_name,
                "pitcher": pitcher_name,
            }
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
    
@app.post("/api/wled/test")
def api_wled_test():
    ok = send_wled({
        "on": True,
        "bri": 200,
        "seg": [{
            "id": 0,
            "start": 0,
            "stop": LED_COUNT,
            "col": [[14, 51, 134], [204, 52, 51]],
            "fx": 0
        }]
    })

    return jsonify({"ok": ok})

@app.post("/api/wled/static")
def api_wled_static():
    data = request.json or {}

    home_theme = TEAM_THEMES.get(data.get("home"))
    away_theme = TEAM_THEMES.get(data.get("away"))

    if not home_theme or not away_theme:
        print("Missing theme:", data)
        return jsonify({"ok": False, "error": "Missing team theme", "data": data}), 400

    ok = send_wled({
        "on": True,
        "bri": 160,
        "seg": [
            {"id": 0, "start": 0, "stop": quarter, "col": [hex_to_rgb(home_theme["a"]), [0,0,0], [0,0,0]], "fx": 0, "pal": 0},
            {"id": 1, "start": quarter, "stop": half, "col": [hex_to_rgb(home_theme["b"]), [0,0,0], [0,0,0]], "fx": 0, "pal": 0},
            {"id": 2, "start": half, "stop": half + quarter, "col": [hex_to_rgb(away_theme["a"]), [0,0,0], [0,0,0]], "fx": 0, "pal": 0},
            {"id": 3, "start": half + quarter, "stop": LED_COUNT, "col": [hex_to_rgb(away_theme["b"]), [0,0,0], [0,0,0]], "fx": 0, "pal": 0}
        ]
    })

    return jsonify({"ok": ok})

@app.post("/api/wled/score")
def api_wled_score():
    data = request.json or {}

    team_name = data.get("team")
    effect = data.get("effect", "score")
    duration = int(data.get("duration", 15))

    theme = TEAM_THEMES.get(team_name)

    if not theme:
        return jsonify({"ok": False, "error": "Missing team theme"}), 400

    color_a = hex_to_rgb(theme["a"])
    color_b = hex_to_rgb(theme["b"])

    # Score/home run = full strip team pulse
    fx = 28
    sx = 180
    ix = 180

    # Win = actual strobe style
    if effect == "win-strobe":
        fx = 1
        sx = 180
        ix = 180

    ok = send_wled({
        "on": True,
        "bri": 150,
        "seg": [
            {
                "id": 0,
                "start": 0,
                "stop": quarter,
                "col": [color_a, color_b, [0, 0, 0]],
                "fx": fx,
                "sx": sx,
                "ix": ix,
                "pal": 0
            },
            {
                "id": 1,
                "start": quarter,
                "stop": half,
                "col": [color_b, color_a, [0, 0, 0]],
                "fx": fx,
                "sx": sx,
                "ix": ix,
                "pal": 0
            },
            {
                "id": 2,
                "start": half,
                "stop": half + quarter,
                "col": [color_a, color_b, [0, 0, 0]],
                "fx": fx,
                "sx": sx,
                "ix": ix,
                "pal": 0
            },
            {
                "id": 3,
                "start": half + quarter,
                "stop": LED_COUNT,
                "col": [color_b, color_a, [0, 0, 0]],
                "fx": fx,
                "sx": sx,
                "ix": ix,
                "pal": 0
            }
        ]
    })

    
    def reset_to_team_colors():
        home = TEAM_THEMES.get(data.get("home"))
        away = TEAM_THEMES.get(data.get("away"))

        if not home or not away:
            return

        home_a = hex_to_rgb(home["a"])
        home_b = hex_to_rgb(home["b"])
        away_a = hex_to_rgb(away["a"])
        away_b = hex_to_rgb(away["b"])

        send_wled({
            "on": True,
            "bri": 160,
            "seg": [
                {"id": 0, "start": 0, "stop": quarter, "col": [home_a, [0,0,0], [0,0,0]], "fx": 0},
                {"id": 1, "start": quarter, "stop": half, "col": [home_b, [0,0,0], [0,0,0]], "fx": 0},
                {"id": 2, "start": half, "stop": half + quarter, "col": [away_a, [0,0,0], [0,0,0]], "fx": 0},
                {"id": 3, "start": half + quarter, "stop": LED_COUNT, "col": [away_b, [0,0,0], [0,0,0]], "fx": 0}
            ]
        })

    Timer(duration, reset_to_team_colors).start()

    return jsonify({"ok": ok})

if __name__ == "__main__":
    app.run(debug=True)