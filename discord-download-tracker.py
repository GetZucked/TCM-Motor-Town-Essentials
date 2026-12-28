"""Mirror published TCM statistics to one Discord message. Standard library only."""
import base64
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

KEYS = ('github', 'moddb', 'nexus')
LABELS = ('GitHub', 'ModDB', 'Nexus Mods')
GOALS = (25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000)
SITE = 'https://getzucked.github.io/TCM-Motor-Town-Essentials/'
STATUS = {'automatic': 'Automatic', 'manual': 'Manual', 'pending': 'Pending approval',
          'reported': 'Last reported', 'stale': 'Last known / stale', 'unavailable': 'Not connected'}


def request(url, method='GET', payload=None, headers=None, service='API'):
    h = {'User-Agent': 'TCM-download-tracker/1.0', **(headers or {})}
    body = None
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        h['Content-Type'] = 'application/json'
    try:
        with urlopen(Request(url, data=body, headers=h, method=method), timeout=25) as r:
            data = r.read()
            return json.loads(data) if data else None
    except HTTPError as e:
        # Do not print request URLs, response bodies or credentials.
        raise RuntimeError(f'{service} returned HTTP {e.code}') from None
    except (URLError, TimeoutError):
        raise RuntimeError(f'{service} network request failed') from None


def valid(n):
    return type(n) is int and 0 <= n <= 9007199254740991


def next_goal(total):
    return next((n for n in GOALS if n > total), (total // 100000 + 1) * 100000)


def reached(total):
    if total >= 100000:
        return total // 100000 * 100000
    return max((n for n in GOALS if n <= total), default=0)


def parse_time(s):
    d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    if d.tzinfo is None:
        raise ValueError('Statistics timestamp must include a timezone')
    return d


def snapshot(d):
    platforms = d['platforms']
    if any(platforms[k]['count'] is not None and not valid(platforms[k]['count']) for k in KEYS):
        raise ValueError('Invalid platform count')
    included = [k for k in KEYS if valid(platforms[k]['count'])]
    if not included:
        raise ValueError('No reporting platform')
    total = sum(platforms[k]['count'] for k in included)
    stamp = parse_time(d['collected_at'])
    age = datetime.now(timezone.utc) - stamp
    fresh = timedelta(minutes=-5) <= age < timedelta(minutes=90)
    usable = fresh and all(platforms[k].get('status') != 'stale' for k in included)
    day = stamp.astimezone(ZoneInfo('America/Chicago')).date()
    def growth(days):
        baseline = d.get('history', {}).get(str(day - timedelta(days=days)), {})
        if usable and baseline.get('complete') and isinstance(baseline.get('included'), list) and ('itch' not in baseline['included'] or baseline.get('counts', {}).get('itch') == 0) and [k for k in baseline['included'] if k != 'itch'] == included and valid(baseline.get('total')):
            return f"{total - baseline['total']:+,}"
        return '—'
    return platforms, included, total, stamp, usable, growth(1), growth(7)


def dashboard(snap, highwater):
    platforms, included, total, stamp, usable, daily, weekly = snap
    goal = next_goal(total)
    pct = 100 * total / goal
    filled = min(10, int(total * 10 / goal))
    fields = []
    for k, label in zip(KEYS, LABELS):
        p = platforms[k]
        n = p['count']
        status = STATUS.get(p.get('status'), 'Unknown')
        if p.get('status') == 'automatic' and p.get('updated_at'):
            if datetime.now(timezone.utc) - parse_time(p['updated_at']) > timedelta(minutes=90):
                status = 'Last known / delayed'
        fields.append({'name': label, 'value': f"{n:,} · {status}" if valid(n) else status, 'inline': True})
    fields.extend([
        {'name': 'Today', 'value': daily, 'inline': True},
        {'name': '7-day change', 'value': weekly, 'inline': True},
        {'name': f'Next milestone: {goal:,}', 'value': f"{'█' * filled}{'░' * (10-filled)}  {pct:.0f}%\n**{goal-total:,}** downloads remaining", 'inline': False},
    ])
    note = ('Partial total: non-reporting sources excluded. ' if len(included) < len(KEYS) else '')
    if not usable:
        note += 'Some statistics may be delayed or stale. '
    note += 'Platform-reported downloads, not unique players or verified installations.'
    digits = str(total).zfill(6)
    counter = re.sub(r'(?<=\d)(?=(?:\d{3})+$)', ',', digits)
    return {'allowed_mentions': {'parse': []}, 'embeds': [{
        'title': '🌐 TCM Worldwide Downloads', 'url': SITE, 'color': 0xA78BFA,
        'description': f'## {counter}\n{note}\n\n[Official website & downloads]({SITE})',
        'fields': fields, 'timestamp': stamp.isoformat(),
        'footer': {'text': f'Last collection • Milestones announced through: {highwater}'}
    }]}


def main():
    webhook = os.getenv('DISCORD_WEBHOOK_URL', '').strip().rstrip('/')
    mid = os.getenv('DISCORD_MESSAGE_ID', '').strip()
    initialize = os.getenv('INITIALIZE') == 'true'
    if not webhook or (not mid and not initialize):
        print('Setup required: configure webhook secret and initialize dashboard once. No message sent.')
        return
    if not re.fullmatch(r'https://discord\.com/api/(?:v10/)?webhooks/[0-9]+/[A-Za-z0-9_.-]+', webhook):
        raise ValueError('Use the Discord webhook URL copied from Integrations')
    if mid and not re.fullmatch(r'[0-9]{15,22}', mid):
        raise ValueError('Invalid dashboard message ID')
    if initialize and mid:
        print('Dashboard ID already configured; initialization skipped.')
        return
    repo = os.environ['GITHUB_REPOSITORY']
    response = request(f'https://api.github.com/repos/{repo}/contents/downloads.json?ref=tcm-download-stats',
                       headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json'}, service='GitHub')
    d = json.loads(base64.b64decode(response['content']))
    snap = snapshot(d)
    total, usable = snap[2], snap[4]
    if initialize:
        if not usable:
            raise ValueError('Initialize after a fresh successful statistics collection')
        msg = request(webhook + '?wait=true', 'POST', dashboard(snap, reached(total)), service='Discord')
        print('Set repository variable DISCORD_MESSAGE_ID to: ' + msg['id'])
        return
    endpoint = webhook + '/messages/' + mid
    prior = request(endpoint, service='Discord')
    footer = prior['embeds'][0]['footer']['text']
    match = re.fullmatch(r'Last collection • Milestones announced through: (\d+)', footer)
    if not match:
        raise ValueError('Configured message is not a TCM tracker dashboard')
    highwater = int(match[1])
    milestone = reached(total)
    if usable and milestone > highwater:
        request(webhook + '?wait=true', 'POST', {'allowed_mentions': {'parse': []}, 'embeds': [{
            'title': '🎉 Community milestone reached!', 'color': 0xA78BFA,
            'description': f'TCM has reached **{milestone:,} worldwide downloads!**\n\nCurrent reported total: **{total:,}**\nNext milestone: **{next_goal(total):,}**\n\nThank you for supporting independent development!', 'url': SITE
        }]}, service='Discord')
        highwater = milestone
    request(endpoint, 'PATCH', dashboard(snap, highwater), service='Discord')
    print(f'Discord dashboard updated: {total:,} reported downloads.')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError) as e:
        # Only known errors are intentionally raised with safe messages. Avoid leaking URL or payload on parsing errors.
        print('Tracker failed: ' + (str(e) if type(e) is RuntimeError else 'Invalid configuration or statistics data.'), file=sys.stderr)
        sys.exit(1)
    except Exception:
        print('Tracker failed: unexpected response or configuration error.', file=sys.stderr)
        sys.exit(1)
