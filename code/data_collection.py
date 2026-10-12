# TEAM (Lens, per match, then season totals/averages)
import soccerdata as sd

LEAGUE = 'FRA-Ligue 1'
SEASON = '2526'
TEAM = 'Lens'

fbref = sd.FBref(leagues=LEAGUE, seasons=SEASON)
sched = fbref.read_schedule().reset_index()

# --- performance ---
# match context: date, home/away,opponent,result, 'GF' , 'GA'
lens_matches = fbref.read_team_match_stats(stat_type="schedule", team=TEAM).reset_index()
print(lens_matches.columns.tolist())      # check the real column names first
print(lens_matches[['date', 'venue', 'opponent', 'result', 'GF', 'GA', 'points']])
lens_matches.to_csv("lens_matches_2526.csv")
# standing: points, W/D/L, goal difference, league position over time

# xG for, xG against [NEW: against]
# goals scored, goals conceded
# opponent strength (Elo)

#
# --- attack ---
# shots, shots on target [NEW]
# shot location (x/y), shot outcomes, xG per shot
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