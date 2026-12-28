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
MODDB_PROJECT_URL = 'https://www.moddb.com/mods/tommys-custom-menu-motor-town-essentials'
MODDB_DOWNLOAD_PATH = urlsplit(MODDB_PROJECT_URL).path + '/downloads'
MODDB_AGENT = 'TCM-download-stats/1.1'
MODDB_SCOPE = 'project_total'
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

class ModDBProjectCounter(HTMLParser):
    """Read only the official project's Download button, not visits or file counts."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.field = None
        self.span_depth = 0
        self.fields = {}
        self.counters = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'template'):
            self.hidden += 1
            return
        if self.hidden:
            return
        attrs = dict(attrs)
        classes = set((attrs.get('class') or '').split())
        if tag == 'a':
            # Relative or absolute canonical project-download URL; exclude individual file links.
            self.active = False
            self.field = None
            self.span_depth = 0
            href = urlsplit(attrs.get('href') or '')
            if ('downloadautotoggle' in classes
                    and href.scheme in ('', 'https')
                    and href.netloc in ('', 'www.moddb.com', 'moddb.com')
                    and href.path.rstrip('/') == MODDB_DOWNLOAD_PATH
                    and not href.query and not href.fragment):
                self.active = True
                self.fields = {'buttoncount': [], 'buttontext': []}
        elif self.active and tag == 'span':
            if self.field:
                self.span_depth += 1
            else:
                matched = classes & self.fields.keys()
                if len(matched) == 1:
                    self.field = matched.pop()
                    self.span_depth = 1

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'template'):
            if self.hidden: self.hidden -= 1
            return
        if self.hidden or not self.active:
            return
        if tag == 'span' and self.field:
            self.span_depth -= 1
            if not self.span_depth: self.field = None
        elif tag == 'a':
            label = ' '.join(''.join(self.fields['buttontext']).split())
            value = ''.join(self.fields['buttoncount']).strip()
            if label.casefold() == 'download':
                self.counters.append(value)
            self.active = False
            self.field = None
            self.span_depth = 0

    def handle_data(self, data):
        if self.active and self.field and not self.hidden:
            self.fields[self.field].append(data)

def parse_moddb_project_count(html):
    parser = ModDBProjectCounter()
    parser.feed(html)
    parser.close()
    # Never infer a count from a missing or ambiguous button or from abbreviated values.
    values = parser.counters
    if not values or any(not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)', x) for x in values):
        raise ValueError('ModDB project download metadata unavailable')
    totals = {count(int(x.replace(',', ''))) for x in values}
    if len(totals) != 1:
        raise ValueError('ambiguous ModDB project download count')
    total = totals.pop()
    if total > 9007199254740991:
        raise ValueError('invalid ModDB project count')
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

def moddb_project_count():
    # One project read per run, regardless of the number of releases.
    robots = RobotFileParser()
    try:
        robots.parse(moddb_read('https://www.moddb.com/robots.txt').splitlines())
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
        robots.parse([])
    if not robots.can_fetch(MODDB_AGENT, MODDB_PROJECT_URL):
        raise ValueError('ModDB robots.txt disallows project metadata collection')
    delay = float(robots.crawl_delay(MODDB_AGENT) or 0)
    rate = robots.request_rate(MODDB_AGENT)
    if rate and rate.requests > 0: delay = max(delay, rate.seconds / rate.requests)
    if delay > 60:
        raise ValueError('ModDB crawl delay exceeds safe workflow budget')
    if delay: time.sleep(delay)
    return parse_moddb_project_count(moddb_read(MODDB_PROJECT_URL))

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
        total = moddb_project_count()
        # Replace the old partial per-file total, never add the entire project count to it.
        # Keep the old moddb_files data and historical numbers for auditability.
        if data.get('moddb_collection', {}).get('scope') != MODDB_SCOPE:
            # The old coverage is not comparable to the newly complete ModDB project.
            # Preserve all old daily totals, but prevent the catch-up from being
            # reported as new daily/weekly growth by the existing website and Discord code.
            for row in data.get('history', {}).values():
                if 'moddb' in row.get('included', []):
                    row['complete'] = False
                    row.setdefault('moddb_scope', 'legacy_installer_subset')
            data['moddb_collection'] = {
                'scope': MODDB_SCOPE, 'source': MODDB_PROJECT_URL,
                'migrated_at': stamp(now),
                'previous_partial_count': data['platforms']['moddb'].get('count')
            }
            print('ModDB collection migrated from installer subset to project total.')
        mark(data,'moddb',total,now,'automatic')
        print('ModDB project total:', total)
    except Exception as e:
        print('ModDB project collection failed:',type(e).__name__); fail(data,'moddb')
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
    data.setdefault('history',{})[day]={'total':data['total'],'included':data['included'],'counts':{k:data['platforms'][k]['count'] for k in KEYS},'complete':all(data['platforms'][k]['status']!='stale' for k in data['included']),
                                       'moddb_scope':data.get('moddb_collection',{}).get('scope','legacy_installer_subset')}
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
