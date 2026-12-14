"""Pull the 2026 season from ESPN and rebuild the league website."""
import collections, csv, datetime, html, io, json, os, sys, urllib.request

LEAGUE, YEAR = 928208939, 2026
URL = f'https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/{YEAR}/segments/0/leagues/{LEAGUE}'
SLOTS = {0: 'QB', 2: 'RB', 4: 'WR', 6: 'TE', 23: 'FLEX', 16: 'D/ST', 17: 'K', 20: 'Bench', 21: 'IR'}
POSITIONS = {1: 'QB', 2: 'RB', 3: 'WR', 4: 'TE', 5: 'K', 16: 'D/ST'}


def fetch(query):
    mock = os.environ.get('ESPN_MOCK')  # testing only
    if mock:
        return json.load(open(mock))[query]
    cookie = f"espn_s2={os.environ['ESPN_S2'].strip()}; SWID={os.environ['SWID'].strip()}"
    req = urllib.request.Request(f'{URL}?{query}', headers={'Cookie': cookie, 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


data = json.load(open('data.json'))
saved = {(w, a): float(s) for y, w, t, a, s, b, u in data['G'] if y == YEAR} | \
        {(w, b): float(u) for y, w, t, a, s, b, u in data['G'] if y == YEAR}

# Fetch every finished week
weeks = {}
for week in range(1, 18):
    j = fetch(f'view=mMatchup&view=mMatchupScore&scoringPeriodId={week}')
    games = [m for m in j.get('schedule', []) if m['matchupPeriodId'] == week and 'away' in m]
    if not games or any(m.get('winner', 'UNDECIDED') == 'UNDECIDED' for m in games):
        break
    weeks[week] = games
if not weeks:
    sys.exit('ESPN returned no finished weeks; keeping the old site.')

# Work out which ESPN team belongs to which manager by matching past scores
votes = collections.defaultdict(collections.Counter)
for week, games in weeks.items():
    for m in games:
        for side in (m['home'], m['away']):
            for (w, name), score in saved.items():
                if w == week and abs(score - side['totalPoints']) < 0.005:
                    votes[side['teamId']][name] += 1
names = {team: c.most_common(1)[0][0] for team, c in votes.items()}
if len(names) != 8 or len(set(names.values())) != 8:
    sys.exit(f'Could not match ESPN teams to managers: {names}')

games_out, players_out = [], []
semi_winners, semi_losers = set(), set()
for week, games in sorted(weeks.items()):
    for m in games:
        home, away = m['home'], m['away']
        a, b = names[home['teamId']], names[away['teamId']]
        won, lost = (a, b) if m['winner'] == 'HOME' else (b, a)
        tier = m.get('playoffTierType', 'NONE')
        kind = 'Regular Season'
        if week == 16:
            kind = 'Championship Semi' if tier == 'WINNERS_BRACKET' else 'Toiletbowl Semi'
            if tier == 'WINNERS_BRACKET':
                semi_winners.add(won); semi_losers.add(lost)
        elif week == 17:
            champs = {n for n in (a, b) if n in semi_winners}
            third = {n for n in (a, b) if n in semi_losers}
            toilet_winners = {x[3] if float(x[4]) > float(x[6]) else x[5]
                              for x in games_out if x[2] == 'Toiletbowl Semi'}
            if len(champs) == 2:
                kind = 'Championship'
            elif len(third) == 2:
                kind = '3rd Place Bowl'
            else:
                kind = 'Consolation Bowl' if {a, b} <= toilet_winners else 'Toilet Bowl'
        games_out.append([YEAR, week, kind, a, str(round(home['totalPoints'], 2)), b, str(round(away['totalPoints'], 2))])
        for side, manager in ((home, a), (away, b)):
            for e in side.get('rosterForCurrentScoringPeriod', {}).get('entries', []):
                entry = e['playerPoolEntry']
                player = entry['player']
                players_out.append(dict(
                    year=YEAR, week=week, manager=manager, player=player['fullName'],
                    position=POSITIONS.get(player['defaultPositionId'], '?'),
                    slot=SLOTS.get(e['lineupSlotId'], 'Bench'),
                    points=round(entry.get('appliedStatTotal', 0), 2)))

G = [g for g in data['G'] if g[0] != YEAR] + games_out
P = [p for p in data['P'] if p['year'] != YEAR] + players_out
ST, DR = data['ST'], data['DR']
LAST = max(weeks)
STAMP = datetime.date.today().strftime('%B %d, %Y')
os.makedirs('site', exist_ok=True)
OUT = 'site/index.html'
exec(open('page.py').read())
print('Built through week', LAST)
