# TEAM (Lens, per match, then season totals/averages)
import soccerdata as sd
import io
import os
import pandas as pd

LEAGUE = 'FRA-Ligue 1'
SEASON = '2526'
TEAM = 'Lens'

fbref = sd.FBref(leagues=LEAGUE, seasons=SEASON)
sched = fbref.read_schedule().reset_index()



# --- performance ---
# match context for league: matchday', 'date', 'opponent', 'result', 'GF', 'GA', 'points', 'cum_points', 'wins', 'draws', 'losses', 'cum_gd'
len_league = fbref.read_team_match_stats(stat_type="schedule", team=TEAM).reset_index()
len_league = len_league.sort_values('date').reset_index(drop=True)

len_league['matchday'] = len_league.index + 1
len_league['points'] = len_league['result'].map({'W': 3, 'D': 1, 'L': 0})
len_league['GF'] = pd.to_numeric(len_league['GF'], errors='coerce')
len_league['GA'] = pd.to_numeric(len_league['GA'], errors='coerce')
len_league['gd'] = len_league['GF'] - len_league['GA']

len_league['cum_points'] = len_league['points'].cumsum()
len_league['cum_gd'] = len_league['gd'].cumsum()
len_league['wins'] = (len_league['result'] == 'W').cumsum()
len_league['draws'] = (len_league['result'] == 'D').cumsum()
len_league['losses'] = (len_league['result'] == 'L').cumsum()

#print(len_league[['matchday', 'date', 'opponent', 'result', 'GF', 'GA' 'points', 'cum_points', 'wins', 'draws', 'losses', 'cum_gd']])

#len_league.to_csv('lens_standing_league_2526.csv')

# match context for cup: date, home/away,opponent,result, 'GF' , 'GA'

raw = """Date,Time,Round,Day,Venue,Result,GF,GA,Opponent,Poss,Attendance,Captain,Formation,Opp Formation,Referee,Match Report,Notes
2025-12-19,21:00 (15:00),Round of 64,Fri,Home,W,3,1,SC Feignies,77,37217,Florian Sotoca,3-4-3,5-4-1,Guillaume Paradis,Match Report,
,,,,,,,,,,,,,,,,
2026-01-11,14:00 (08:00),Round of 32,Sun,Away,W,3,0,Sochaux,64,19210,Robin Risser,3-4-3,4-2-3-1,Romain Lissorgue,Match Report,
,,,,,,,,,,,,,,,,
2026-02-04,21:00 (15:00),Round of 16,Wed,Away,W,4,2,Troyes,59,15362,Florian Sotoca,3-4-3,4-3-3,Gaël Angoula,Match Report,
,,,,,,,,,,,,,,,,
2026-03-05,21:10 (15:10),Quarter-finals,Thu,Away,D,2 (5),2 (4),Lyon,41,47879,Adrien Thomasson,3-4-3,4-3-1-2,Benoît Bastien,Match Report,Lens won a penalty shoot-out following normal time
,,,,,,,,,,,,,,,,
2026-04-21,21:10 (15:10),Semi-finals,Tue,Home,W,4,1,Toulouse,62,38223,Adrien Thomasson,3-4-3,3-4-3,Willy Delajod,Match Report,
,,,,,,,,,,,,,,,,
2026-05-22,21:00 (15:00),Final,Fri,Neutral,W,3,1,Nice,42,24672,Adrien Thomasson,3-4-3,3-4-3,Jérôme Brisard,Match Report,
"""

# 1. text -> DataFrame
lens_cup = pd.read_csv(io.StringIO(raw))

# 2. drop the empty ",,,," separator rows
lens_cup = lens_cup.dropna(how='all').reset_index(drop=True)

# 3. split penalty shootout scores like "2 (5)" into goals + shootout goals
lens_cup['GF_pens'] = lens_cup['GF'].astype(str).str.extract(r'\((\d+)\)')[0]
lens_cup['GA_pens'] = lens_cup['GA'].astype(str).str.extract(r'\((\d+)\)')[0]
lens_cup['GF'] = lens_cup['GF'].astype(str).str.extract(r'^(\d+)')[0].astype(int)
lens_cup['GA'] = lens_cup['GA'].astype(str).str.extract(r'^(\d+)')[0].astype(int)

# 4. fix types and add a competition label
lens_cup['Date'] = pd.to_datetime(lens_cup['Date'])
lens_cup['Competition'] = 'Coupe de France'

#print(lens_cup[['Date', 'Round', 'Venue', 'Opponent', 'Result', 'GF', 'GA', 'GF_pens', 'GA_pens']])

# 5. save to a CSV in data/ next to your code/ folder
#lens_cup.to_csv('lens_cup_matches_2526.csv')


# xG for, xG against [NEW: against]
# goals scored, goals conceded
# opponent strength (Elo)
understat = sd.Understat(
    leagues=LEAGUE,
    seasons=SEASON
)

matches = understat.read_team_match_stats().reset_index()

#matches at home
home = matches[matches["home_team"] == TEAM].copy()
home["xg_for"] = home["home_xg"]
home["xg_against"] = home["away_xg"]
home["goals_for"] = home["home_goals"]
home["goals_against"] = home["away_goals"]


#matches away
away = matches[matches["away_team"] == TEAM].copy()

away["xg_for"] = away["away_xg"]
away["xg_against"] = away["home_xg"]
away["goals_for"] = away["away_goals"]
away["goals_against"] = away["home_goals"]

len_GX = pd.concat([home, away], ignore_index=True)
len_GX = len_GX.sort_values("date")

# Calculate xG difference for each match
len_GX["xg_difference"] = (
    len_GX["xg_for"] - len_GX["xg_against"]
)
#print(len_GX)
#len_GX.to_csv('len_GX_2526.csv')

#
# --- attack ---
# shots, shots on target [NEW]
shooting = fbref.read_team_season_stats(stat_type="shooting")
# Inspect the DataFrame structure
#print("Columns in shooting DataFrame:", shooting.columns.tolist())
#print("First few rows of shooting DataFrame:")
#print(shooting.head())

# Reset the index to make 'team' a column
shooting = shooting.reset_index()

# Inspect the updated DataFrame structure
#print("Columns after resetting index:", shooting.columns.tolist())
#print("First few rows after resetting index:")
#print(shooting.head())

# Filter for the specific team
lens_shooting = shooting[shooting["team"] == TEAM]

# Inspect the filtered DataFrame
#print("Filtered shooting stats for team:", TEAM)
#print(lens_shooting)
#lens_shooting.to_csv('lens_shooting_2526.csv')

# shot location (x/y), shot outcomes, xG per shot
# Get individual shot events
shot_data = understat.read_shot_events()

# Move index levels (league, season, game, team, player) into columns
shot_data = shot_data.reset_index()

# Inspect the available columns
print(shot_data.columns.tolist())

# Filter for your chosen team
len_shot_data = shot_data[
    shot_data["team"] == TEAM
].copy()

print(len_shot_data.head())
len_shot_data.to_csv("len_shot_data_2526.csv")

# passes in attacking third
# avg pass length

#
# --- defense [NEW] ---
# shots allowed, shots on target allowed
# opponent shot locations (where Lens lets shots happen)
# tackles + interceptions (by pitch zone)
# PPDA (pressing intensity)
# opponent passes in each third
# clearances, aerial duels won
#
# --- style of play [NEW] ---
# possession %
# avg team position (x/y) / defensive line height
# directness (share of passes going forward / long balls %)
# total passes, pass accuracy
# passes in defensive third, passes in attacking third
# pass network data: passer, receiver, start x/y, end x/y
#pressing style

# PLAYER (per match, then season)
# starts, avg minutes
# goals, assists, xG, xA [NEW: xG, xA]
# avg position (x/y)
# attacking stats: shots, key passes, dribbles, crosses
# defensive stats: tackles, interceptions, clearances, duels won
# passing stats [NEW]: passes, pass accuracy, progressive passes
# player specific stats [NEW: by position]
#   GK: saves, goals prevented, long-ball distribution
#   DEF: clearances, aerial duels, blocks
#   MID: key passes, progressive passes, tackles
#   FWD: shots, xG, touches in the boxwalk 