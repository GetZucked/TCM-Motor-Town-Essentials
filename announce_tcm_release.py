"""Dispatch once after approved release and live website verification. Never print credentials."""
import base64, json, os, re, time
from urllib.request import Request,urlopen
from urllib.error import HTTPError, URLError

REPO='GetZucked/TCM-Motor-Town-Essentials'; SITE='https://getzucked.github.io/TCM-Motor-Town-Essentials/'
API='https://api.github.com/repos/'+REPO
STATE='tcm-release-notices'

def request(url,method='GET',payload=None,token=None):
    headers={'User-Agent':'TCM-release-announcement/1','Accept':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    if payload is not None: headers['Content-Type']='application/json'
    with urlopen(Request(url,headers=headers,method=method,data=json.dumps(payload,ensure_ascii=False).encode() if payload is not None else None),timeout=20) as r:
        return json.load(r)

def main():
    token=os.environ['GH_TOKEN']; tag=os.environ['RELEASE_TAG']; webhook=os.getenv('DISCORD_RELEASE_WEBHOOK_URL','').strip().rstrip('/')
    if os.environ.get('GITHUB_REPOSITORY')!=REPO or not re.fullmatch(r'v\d+\.\d+\.\d+',tag): raise ValueError('Invalid repo or tag')
    if not re.fullmatch(r'https://discord\.com/api/(?:v10/)?webhooks/[0-9]+/[A-Za-z0-9_.-]+',webhook): raise ValueError('Release webhook missing or invalid; use manual notes')
    release=request(API+'/releases/latest',token=token)
    if release['tag_name']!=tag or release.get('draft') or release.get('prerelease'): raise ValueError('Tag is not the latest stable release')
    # Wait for Pages to show the release manifest and live HTML after source commit.
    for i in range(24):
        try:
            m=request(SITE+'release.json?t='+str(time.time_ns()))
            with urlopen(Request(SITE+'?t='+str(time.time_ns()),headers={'User-Agent':'TCM-release-announcement/1','Cache-Control':'no-cache'}),timeout=15) as r: page=r.read(2_000_000).decode('utf-8')
            if m.get('tag')==tag and m.get('sha256') and m['sha256'] in page and m['download_url'] in page: break
        except (HTTPError,URLError,TimeoutError,ValueError,KeyError): pass
        if i==23: raise ValueError('Website has not deployed the requested release; no Discord post attempted')
        time.sleep(15)
    expected=m['sha256']; assets=[a for a in release['assets'] if a.get('name')==m['installer'] and a.get('state')=='uploaded']
    if len(assets)!=1: raise ValueError('Installer missing from GitHub release')
    if assets[0].get('digest') and assets[0]['digest']!='sha256:'+expected: raise ValueError('Remote asset digest differs')
    content=f'**TCM {tag} — {m["title"]}**\n\n'+'\n'.join('- '+x for x in m['changes'])+f'\n\n**Download:** {SITE}\n**Release notes:** {m["release_url"]}\n\n100% free.'
    if len(content)>1900: content=f'**TCM {tag} — {m["title"]}**\n\nRead the full changes and download: {SITE}\n{m["release_url"]}\n\n100% free.'
    try: request(API+'/git/ref/heads/'+STATE,token=token)
    except HTTPError as e:
        if e.code!=404: raise
        sha=request(API+'/git/ref/heads/main',token=token)['object']['sha']
        request(API+'/git/refs','POST',{'ref':'refs/heads/'+STATE,'sha':sha},token)
    marker='notices/'+tag+'.json'; endpoint=API+'/contents/'+marker
    try:
        request(endpoint+'?ref='+STATE,token=token)
        print('An announcement was already attempted for this tag. No duplicate sent.');return
    except HTTPError as e:
        if e.code!=404: raise
    # Durable reservation BEFORE posting. An uncertain failure must be manually reviewed,
    # never blindly retried. This ref is separate from Pages and download statistics.
    prior={'status':'attempted','tag':tag}
    marker_result=request(endpoint,'PUT',{'branch':STATE,'message':'Reserve announcement '+tag,'content':base64.b64encode(json.dumps(prior).encode()).decode()},token)
    response=request(webhook+'?wait=true','POST',{'content':content,'allowed_mentions':{'parse':[]}})
    if not isinstance(response,dict) or not response.get('id'): raise ValueError('Discord response uncertain; review manually, do not retry')
    final={'status':'sent','tag':tag,'message_id':response['id']}
    request(endpoint,'PUT',{'branch':STATE,'message':'Record announcement '+tag,'sha':marker_result['content']['sha'],'content':base64.b64encode(json.dumps(final).encode()).decode()},token)
    print('Release announcement sent once.')

if __name__=='__main__':
    try: main()
    except (HTTPError,URLError,TimeoutError,ValueError,KeyError) as exc:
        print('Announcement stopped; check website, release, and workflow status manually. No automatic retry.'); raise SystemExit(1) from None
