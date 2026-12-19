"""TCM public download statistics. Standard library only; never logs API payloads."""
import base64, copy, datetime as dt, json, os, re, time, urllib.request, urllib.error
from pathlib import Path
from html.parser import HTMLParser
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

REPO = 'GetZucked/TCM-Motor-Town-Essentials'
API = 'https://api.github.com/repos/' + REPO
BRANCH = 'tcm-download-stats'
DATA_PATH = 'downloads.json'
ITCH_URL = 'https://getzucked134.itch.io/tcm-motor-town-essentials'
MODDB_FILES = {
    'TCM_v2.0.0_Setup.exe': 'https://www.moddb.com/mods/tommys-custom-menu-motor-town-essentials/downloads/tcm-v200-official-public-release-installer',
    'TCM_v2.0.1_Setup.exe': 'https://www.moddb.com/mods/tommys-custom-menu-motor-town-essentials/downloads/tcm-v2-0-1-setup',
    'TCM_v2.0.2_Setup.exe': 'https://www.moddb.com/mods/tommys-custom-menu-motor-town-essentials/downloads/tcm-v2-0-2-setup',
}
MODDB_LEGACY_FILE = 'TCM_v2.0.0_Setup.exe'
MODDB_AGENT = 'TCM-download-stats/1.1'
TZ = ZoneInfo('America/Chicago')
KEYS = ('github', 'itch', 'moddb', 'nexus')
ASSET = re.compile(r'tcm.*(?:installer|setup).*\.(?:exe|zip|7z)$', re.I)

def stamp(now):
    return now.isoformat(timespec='seconds').replace('+00:00','Z')

def request(url, token, method='GET', data=None):
    headers = {'Accept':'application/json', 'User-Agent':'TCM-download-stats/1', 'Authorization':'Bearer '+token}
    if url.startswith('https://api.github.com/'):
        headers.update({'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
    if data is not None: headers['Content-Type']='application/json'
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.load(resp)

def count(value):
    if type(value) is not int or value < 0: raise ValueError('invalid count')
    return value

def github_counts(token, old_assets):
    assets = copy.deepcopy(old_assets)
    releases = []
    for page in range(1, 101):
        rows = request(f'{API}/releases?per_page=100&page={page}', token)
        if not isinstance(rows, list): raise ValueError('invalid release list')
        releases.extend(rows)
        if len(rows)<100: break
    else: raise ValueError('release page limit')
    # Retain counts for previously observed deleted assets, but accept corrections for present assets.
    for release in releases:
        if release.get('draft') or release.get('prerelease'): continue
        rid = release['id']
        for page in range(1, 101):
            rows = request(f'{API}/releases/{rid}/assets?per_page=100&page={page}', token)
            if not isinstance(rows, list): raise ValueError('invalid asset list')
            for a in rows:
                if ASSET.search(a['name']) and a.get('state','uploaded')=='uploaded':
                    assets[str(a['id'])] = {'name':a['name'], 'count':count(a['download_count'])}
            if len(rows)<100: break
        else: raise ValueError('asset page limit')
    if not assets: raise ValueError('no matching installer assets')
    stable = [r for r in releases if not r.get('draft') and not r.get('prerelease')]
    latest = max(stable,key=lambda r:r.get('published_at') or '')['tag_name'] if stable else None
    return sum(count(a['count']) for a in assets.values()), assets, latest

def itch_count(token):
    if not token: raise ValueError('missing itch.io key')
    response = request('https://api.itch.io/profile/games',token)
    if response.get('errors'): raise ValueError('itch.io API error')
    def identity(url):
        p=urlsplit(url); return (p.netloc.lower(),p.path.rstrip('/'))
    games=[g for g in response['games'] if identity(g.get('url','')) == identity(ITCH_URL)]
    if len(games)!=1 or not games[0].get('published'): raise ValueError('published TCM project not found')
    return count(games[0]['downloads_count'])

class PageText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','template'): self.hidden += 1
    def handle_endtag(self, tag):
        if tag in ('script','style','template') and self.hidden: self.hidden -= 1
    def handle_data(self, data):
        if not self.hidden: self.parts.append(data)

def parse_moddb_count(html, filename):
    parser = PageText(); parser.feed(html); parser.close()
    text = ' '.join(' '.join(parser.parts).split())
    # Require the named installer and the specific Downloads metadata field.
    # Do not mistake today's count, views, or the site-wide totals for lifetime downloads.
    field = re.search(r'\bFilename\s+' + re.escape(filename) + r'(?=\s|$)(.{0,1500}?)\bDownloads\s+([0-9][0-9,]*)(?:\s*\(\s*([0-9][0-9,]*)\s+today\s*\)|(?=\s+(?:MD5 Hash|Embed Button|Embed Widget|Description)\b))', text, re.I)
    if not field: raise ValueError('ModDB installer download metadata unavailable')
    def integer(s):
        if not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)', s): raise ValueError('invalid ModDB count')
        return count(int(s.replace(',', '')))
    total = integer(field.group(2))
    today = integer(field.group(3)) if field.group(3) is not None else 0
    if today > total: raise ValueError('inconsistent ModDB count')
    return total

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def moddb_read(url):
    # Read public metadata only. No login, credentials, mirror clicks or bypasses.
    if urlsplit(url).netloc != 'www.moddb.com' or urlsplit(url).scheme != 'https':
        raise ValueError('unexpected ModDB URL')
    req = urllib.request.Request(url, headers={'User-Agent':MODDB_AGENT, 'Accept':'text/html,text/plain'})
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=20) as resp:
        raw = resp.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError('ModDB response too large')
        return raw.decode(resp.headers.get_content_charset() or 'utf-8', errors='replace')

def moddb_counts(previous, now):
    # The v2.0.0 collector stored only the platform total, and tracked one file.
    # Migrate that real last-known count once; never assume the new file has zero downloads.
    files = copy.deepcopy(previous.get('moddb_files') or {})
    legacy = previous['platforms']['moddb']
    if not files and legacy.get('count') is not None:
        files[MODDB_LEGACY_FILE] = {
            'count': count(legacy['count']), 'status': 'stale',
            'updated_at': legacy.get('updated_at'),
        }
    for filename in MODDB_FILES:
        files.setdefault(filename, {'count': None, 'status': 'unavailable', 'updated_at': None})
    def stale(filename):
        record = files[filename]
        record['status'] = 'stale' if record['count'] is not None else 'unavailable'
    robots = RobotFileParser()
    try:
        try: robots.parse(moddb_read('https://www.moddb.com/robots.txt').splitlines())
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            robots.parse([])
        delay = float(robots.crawl_delay(MODDB_AGENT) or 0)
        rate = robots.request_rate(MODDB_AGENT)
        if rate and rate.requests > 0: delay = max(delay, rate.seconds / rate.requests)
        if delay > 60:
            raise ValueError('ModDB crawl delay exceeds safe workflow budget')
    except Exception as e:
        print('ModDB access check failed:', type(e).__name__)
        for filename in MODDB_FILES: stale(filename)
        return files
    for i, (filename, url) in enumerate(MODDB_FILES.items()):
        try:
            if not robots.can_fetch(MODDB_AGENT,url):
                raise ValueError('ModDB robots.txt disallows metadata collection')
            if delay or i: time.sleep(max(delay, 1 if i else 0))
            files[filename] = {'count':parse_moddb_count(moddb_read(url),filename),
                               'status':'automatic','updated_at':stamp(now)}
        except Exception as e:
            print('ModDB collection failed for', filename, ':', type(e).__name__)
            stale(filename)
    # Retain any previously observed listings, even if later removed from the configured list.
    for filename in files.keys() - MODDB_FILES.keys(): stale(filename)
    return files


def mark(data,key,value,now,status):
    data['platforms'][key]={'count':count(value),'status':status,'updated_at':stamp(now)}

def fail(data,key):
    d=data['platforms'][key]
    d['status']='stale' if d['count'] is not None else 'unavailable'

def update(previous,now,gh_token,itch_token,manual):
    data=copy.deepcopy(previous)
    try:
        total, assets, version = github_counts(gh_token,data.get('github_assets',{}))
        data['github_assets']=assets
        if version: data['version']=version
        mark(data,'github',total,now,'automatic')
    except Exception as e:
        print('GitHub collection failed:', type(e).__name__); fail(data,'github')
    try: mark(data,'itch',itch_count(itch_token),now,'automatic')
    except Exception as e:
        print('itch.io collection failed:',type(e).__name__); fail(data,'itch')
    try:
        files = moddb_counts(data,now)
        data['moddb_files'] = files
        known = [count(record['count']) for record in files.values() if record['count'] is not None]
        if known and all(record['status']=='automatic' for record in files.values()):
            mark(data,'moddb',sum(known),now,'automatic')
        elif known:
            # Publish successful per-file increments while retaining any last-known counts.
            # Do not claim the aggregate is fresh or complete until all listings report.
            data['platforms']['moddb']['count'] = sum(known)
            data['platforms']['moddb']['status'] = 'stale'
        else:
            fail(data,'moddb')
    except Exception as e:
        print('ModDB collection failed:',type(e).__name__); fail(data,'moddb')
    for key in ('nexus',):
        value=manual.get(key,'').strip()
        if value:
            if not re.fullmatch(r'[0-9]{1,12}',value): raise ValueError('Manual count must be a nonnegative integer')
            mark(data,key,int(value),now,'manual')
    data['collected_at']=stamp(now)
    data['total']=sum(x['count'] for x in data['platforms'].values() if x['count'] is not None)
    data['included']=[key for key in KEYS if data['platforms'][key]['count'] is not None]
    day=now.astimezone(TZ).date().isoformat()
    # Store closing observed daily counts. Comparisons only when source coverage matches;
    # activating a new source must not masquerade as today's new downloads.
    data.setdefault('history',{})[day]={'total':data['total'],'included':data['included'],'counts':{k:data['platforms'][k]['count'] for k in KEYS},'complete':all(data['platforms'][k]['status']!='stale' for k in data['included'])}
    return data

def main():
    token=os.environ['GH_TOKEN']
    if os.environ.get('GITHUB_REPOSITORY','').lower()!=REPO.lower(): raise SystemExit('Wrong repository')
    try: request(f'{API}/git/ref/heads/{BRANCH}',token)
    except urllib.error.HTTPError as e:
        if e.code!=404: raise
        request(f'{API}/git/refs',token,'POST',{'ref':'refs/heads/'+BRANCH,'sha':os.environ['GITHUB_SHA']})
    sha=None
    try:
        result=request(f'{API}/contents/{DATA_PATH}?ref={BRANCH}',token)
        previous=json.loads(base64.b64decode(result['content'])); sha=result['sha']
    except urllib.error.HTTPError as e:
        if e.code!=404: raise
        previous=json.loads(Path('downloads.json').read_text(encoding='utf-8'))
    data=update(previous,dt.datetime.now(dt.timezone.utc),token,os.environ.get('ITCH_API_KEY',''),{'nexus':os.environ.get('NEXUS_TOTAL','')})
    payload={'message':'Update TCM download statistics','branch':BRANCH,'content':base64.b64encode((json.dumps(data,indent=2)+'\n').encode()).decode()}
    if sha: payload['sha']=sha
    request(f'{API}/contents/{DATA_PATH}',token,'PUT',payload)
    print('Platform counts:', ', '.join(f"{k}={data['platforms'][k]['count']} ({data['platforms'][k]['status']})" for k in KEYS))
    print('Published aggregate:',data['total'], '| sources:', ', '.join(data['included']))
    if any(data['platforms'][k]['status'] in ('stale','unavailable') for k in ('github','itch','moddb')):
        print('::warning::One or more automatic sources failed. Last known counts retained; check source access and project URL.')

if __name__=='__main__': main()
