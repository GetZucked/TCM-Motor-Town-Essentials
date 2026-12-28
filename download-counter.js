(()=>{
'use strict';
const $=id=>document.getElementById(id), keys=['github','moddb','nexus'];
const url='https://raw.githubusercontent.com/GetZucked/TCM-Motor-Town-Essentials/tcm-download-stats/downloads.json';
const migration={"timestamp":"2026-12-28T08:34:20Z","day":"2026-12-28","first":{"total":151,"included":["github","itch","moddb"],"counts":{"github":110,"itch":0,"moddb":41,"nexus":null},"complete":true,"moddb_scope":"project_total"},"legacy_github":{"2026-12-15":17,"2026-12-16":21,"2026-12-17":30,"2026-12-18":33,"2026-12-19":44,"2026-12-20":45,"2026-12-21":59,"2026-12-22":73,"2026-12-23":82,"2026-12-24":87,"2026-12-25":98,"2026-12-26":103,"2026-12-27":110},"commit":"d07c1042f4978d6cba0d78962b3abbeeb6d84a82"};
const fmt=n=>Number(n).toLocaleString('en-US');
const valid=n=>Number.isSafeInteger(n)&&n>=0;
const dateKey=d=>{const parts=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'America/Chicago',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(d).map(x=>[x.type,x.value]));return `${parts.year}-${parts.month}-${parts.day}`;};
let last=null, busy=false, frame=0;
function animate(n){cancelAnimationFrame(frame);const el=$('downloads');let start=Number(el.textContent.replace(/,/g,''));if(!valid(start))start=0;const format=x=>String(x).padStart(6,'0').replace(/\B(?=(\d{3})+(?!\d))/g,',');if(matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=format(n);return;}const t=performance.now();function draw(now){const p=Math.min(1,(now-t)/850);el.textContent=format(Math.round(start+(n-start)*(1-Math.pow(1-p,3))));if(p<1)frame=requestAnimationFrame(draw);}frame=requestAnimationFrame(draw);}
function checked(d){if(!d||!d.platforms||!keys.every(k=>d.platforms[k]&&(d.platforms[k].count===null||valid(d.platforms[k].count))))throw Error('Invalid data');return d;}
function render(d,offline=false){
 const included=keys.filter(k=>valid(d.platforms[k].count));const total=included.reduce((s,k)=>s+d.platforms[k].count,0);animate(total); // The homepage release label belongs to its download link and checksum, not the statistics snapshot.
 for(const k of keys){const s=d.platforms[k];$('tcm-'+k).textContent=valid(s.count)?fmt(s.count):'—';const age=s.updated_at?new Date(s.updated_at):null;let status=({automatic:'Automatic',manual:'Manual',pending:'Pending approval',reported:'Last reported',stale:'Last known · stale',unavailable:'Not connected'})[s.status]||'Unknown';if(s.status==='automatic'&&age&&Date.now()-age.getTime()>90*60000)status='Last known · delayed';if(s.status==='manual'&&age)status+=' · '+age.toLocaleDateString('en-US',{timeZone:'America/Chicago',month:'short',day:'numeric'});$('tcm-'+k+'-status').textContent=status;}
 const goals=[25,50,100,250,500,1000,2500,5000,10000,25000,50000,100000];const goal=goals.find(g=>g>total)||Math.ceil((total+1)/100000)*100000;$('tcm-goal').textContent=fmt(goal)+' downloads';$('tcm-bar').style.width=Math.min(100,total/goal*100)+'%';$('tcm-remaining').textContent=fmt(goal-total)+' until next milestone';
 // Retired itch.io at zero; accept its zero-valued historical rows without changing stored totals.
 const samePlatforms=r=>r&&Array.isArray(r.included)&&(!r.included.includes('itch')||r.counts?.itch===0)&&r.included.filter(k=>k!=='itch').join(',')===included.join(',');
 const same=r=>samePlatforms(r)&&r.complete;
 // ModDB's December 28 migration retained the older observed totals but marked
 // their coverage incomplete. Display them in the historical graph, while
 // continuing to exclude them from daily/weekly growth comparisons.
 const legacy=r=>r?.moddb_scope==='legacy_installer_subset';
 const chartable=r=>samePlatforms(r)&&valid(r.total)&&(r.complete||legacy(r));
 const history=Object.entries(d.history||{}).sort((a,b)=>a[0].localeCompare(b[0]));const current=d.collected_at?new Date(d.collected_at):null;const today=current?dateKey(current):null;const before=days=>{if(!today)return null;const date=new Date(today+'T12:00:00Z');date.setUTCDate(date.getUTCDate()-days);const target=date.toISOString().slice(0,10);return d.history?.[target];};
 // Preserve the last measured changes even during GitHub Actions delays. A stale
 // snapshot is labelled as such rather than silently losing all growth figures.
 const fresh=!offline&&included.every(k=>d.platforms[k].status!=='stale')&&current&&Date.now()-current.getTime()<90*60000&&Date.now()-current.getTime()>=-5*60000;
 const matchingMigration=d.moddb_collection?.scope==='project_total'&&d.moddb_collection?.migrated_at===migration.timestamp;
 const currentDate=dateKey(new Date());
 function change(id,days){
  const b=before(days), target=(()=>{if(!today)return null;const date=new Date(today+'T12:00:00Z');date.setUTCDate(date.getUTCDate()-days);return date.toISOString().slice(0,10);})();
  let n=null,label=days===1?'Today (since previous daily reading)':'7-day change';
  if(included.length>0&&same(b)&&!legacy(b)&&valid(b.total)){n=total-b.total;}
  else if(matchingMigration&&days===1&&today===migration.day&&migration.first&&samePlatforms(migration.first)&&valid(migration.first.total)){
    n=total-migration.first.total;label='Today (since ModDB correction)';
  }else if(matchingMigration&&target&&valid(migration.legacy_github?.[target])&&included.includes('github')){
    n=d.platforms.github.count-migration.legacy_github[target];
    label=days===1?'Today (GitHub only)':'7-day change (GitHub only)';
  }
  if(today&&today!==currentDate){label=label.replace('Today','Daily change')+' · '+today;}
  else if(!fresh&&n!==null)label+=' · last reading';
  if(n===null)label+=' · awaiting comparable readings';
  $(id).textContent=n===null?'—':(n>=0?'+':'')+fmt(n);
  $(id+'-label').textContent=label;
 }
 change('tcm-today',1);change('tcm-week',7);
 const points=history.filter(([,r])=>chartable(r)).slice(-30);const svg=$('tcm-chart');svg.replaceChildren();if(points.length>=2){const vals=points.map(([,r])=>r.total), min=Math.min(...vals),max=Math.max(...vals),range=Math.max(1,max-min);const coords=vals.map((v,i)=>[10+i*580/(vals.length-1),85-(v-min)*70/range]);const line=document.createElementNS('http://www.w3.org/2000/svg','polyline');line.setAttribute('points',coords.map(p=>p.join(',')).join(' '));line.setAttribute('fill','none');line.setAttribute('stroke','#b98bff');line.setAttribute('stroke-width','3');line.setAttribute('vector-effect','non-scaling-stroke');svg.append(line);svg.hidden=false;$('tcm-history-note').textContent=points[0][0]+' → '+points.at(-1)[0]+' · '+fmt(vals[0])+' → '+fmt(vals.at(-1))+' downloads'+(points.some(([,r])=>legacy(r))?' · Earlier ModDB readings were partial; project-wide coverage corrected December 28.':'');}else{svg.hidden=true;$('tcm-history-note').textContent='History begins with the first successful collection. Daily and 7-day changes appear when comparable baselines exist.';}
 $('tcm-updated').textContent=current?'Last collection: '+current.toLocaleString('en-US',{timeZone:'America/Chicago',timeZoneName:'short'})+(offline?' · cached':!fresh?' · delayed':''):'Initial reported count · automatic collection not yet available';
 $('stats-note').textContent=(included.length<keys.length?'Partial total · unconnected or pending sources excluded. ':'')+'Platform-reported downloads, not unique players or verified installations. Manual counts may lag; corrections can lower totals.';
 last=d;try{localStorage.setItem('tcm-download-counter-v1',JSON.stringify(d));}catch{}
}
// Compare publication timestamps, not download counts: legitimate corrections may reduce totals.
const api='https://api.github.com/repos/GetZucked/TCM-Motor-Town-Essentials/contents/downloads.json?ref=tcm-download-stats';
const stamp=d=>{const t=Date.parse(d?.collected_at);return Number.isFinite(t)?t:0;};
async function fetchStats(endpoint,fromApi=false){
 const r=await fetch(endpoint,{cache:'no-store',signal:AbortSignal.timeout(12000)});
 if(!r.ok)throw Error('Statistics request failed');
 let d=await r.json();
 if(fromApi){if(d.encoding!=='base64'||typeof d.content!=='string')throw Error('Invalid contents response');d=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(d.content.replace(/\s/g,'')),c=>c.charCodeAt(0))));}
 return checked(d);
}
async function load(){
 if(busy)return;busy=true;
 try{
  let cached=last;
  try{const c=checked(JSON.parse(localStorage.getItem('tcm-download-counter-v1')));if(!cached||stamp(c)>stamp(cached))cached=c;}catch{}
  const results=await Promise.allSettled([fetchStats(url+'?t='+Date.now()),fetchStats(api+'&t='+Date.now(),true)]);
  const live=results.filter(r=>r.status==='fulfilled').map(r=>r.value).sort((a,b)=>stamp(b)-stamp(a))[0];
  if(live&&(!cached||stamp(live)>=stamp(cached))){render(live);return;}
  if(cached){render(cached,true);return;}
  render(await fetchStats('downloads.json?t='+Date.now()),true);
 }catch{$('stats-note').textContent='Download statistics temporarily unavailable.';}finally{busy=false;}
}
$('tcm-refresh').addEventListener('click',load);load();setInterval(load,5*60*1000);
})();
