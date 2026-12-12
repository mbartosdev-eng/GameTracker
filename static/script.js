const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ST={want:'Chci hrát',playing:'Rozehráno',done:'Dohráno',hold:'Odloženo'};
const THEMES=[['svetly','Světlý','#f1f3fa'],['tmavy','Tmavý','#1f2130'],['noc','Noc','#2a2f7a'],['les','Les','#2d6a4f'],['zapad','Západ','#d9577d'],['neon','Neon','#7209b7']];
const load=(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}};
const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const BASE=[["Elden Ring","Action RPG"],["Ghost of Tsushima","Akční adventura"],["Grand Theft Auto V","Akční adventura"],["Grand Theft Auto: San Andreas","Akční adventura"],["Red Dead Redemption 2","Akční adventura"],["The Witcher 3: Wild Hunt","RPG"],["Cyberpunk 2077","RPG"],["God of War","Akční adventura"],["God of War Ragnarök","Akční adventura"],["Horizon Zero Dawn","Akční RPG"],["Marvel's Spider-Man","Akční adventura"],["The Last of Us Part I","Akční adventura"],["Assassin's Creed Valhalla","Akční RPG"],["Assassin's Creed Odyssey","Akční RPG"],["Batman: Arkham City","Akční adventura"],["Hogwarts Legacy","Akční RPG"],["Dark Souls III","Action RPG"],["Bloodborne","Action RPG"],["Sekiro: Shadows Die Twice","Action"],["Hollow Knight","Metroidvania"],["Hades","Roguelike"],["Dead Cells","Roguelike"],["Baldur's Gate 3","RPG"],["The Elder Scrolls V: Skyrim","RPG"],["Fallout 4","RPG"],["Fallout: New Vegas","RPG"],["Mass Effect Legendary Edition","RPG"],["Dragon Age: Inquisition","RPG"],["Monster Hunter: World","Action RPG"],["Resident Evil 4","Horor"],["Resident Evil Village","Horor"],["Death Stranding","Akční adventura"],["Control","Akční adventura"],["Alan Wake 2","Horor"],["Starfield","RPG"],["Diablo IV","Action RPG"],["Path of Exile","Action RPG"],["Stardew Valley","Simulace"],["Terraria","Sandbox"],["Minecraft","Sandbox"],["Celeste","Platformer"],["Cuphead","Platformer"],["Undertale","RPG"],["Portal 2","Puzzle"],["Half-Life 2","Střílečka"],["Half-Life: Alyx","Střílečka"],["Counter-Strike 2","Střílečka"],["Valorant","Střílečka"],["Overwatch 2","Střílečka"],["Apex Legends","Battle royale"],["Fortnite","Battle royale"],["Call of Duty: Modern Warfare","Střílečka"],["Battlefield 4","Střílečka"],["Doom Eternal","Střílečka"],["Halo Infinite","Střílečka"],["Dota 2","MOBA"],["League of Legends","MOBA"],["Rocket League","Sport"],["EA Sports FC 24","Sport"],["Forza Horizon 5","Závodní"],["Gran Turismo 7","Závodní"],["Need for Speed: Most Wanted","Závodní"],["The Sims 4","Simulace"],["Civilization VI","Strategie"],["Factorio","Strategie"],["Slay the Spire","Karetní roguelike"],["Disco Elysium","RPG"],["Outer Wilds","Adventura"],["The Legend of Zelda: Breath of the Wild","Adventura"],["The Legend of Zelda: Tears of the Kingdom","Adventura"],["Super Mario Odyssey","Platformer"],["Animal Crossing: New Horizons","Simulace"],["Persona 5 Royal","JRPG"],["Final Fantasy VII Remake","JRPG"],["Genshin Impact","Action RPG"],["World of Warcraft","MMORPG"]];
let offline=false;
/* Režim bez serveru: katalog a hodnocení se ukládají jen v tomto prohlížeči */
function offlineApi(u,m,b){
 const cat=load('gt-cat',null)||BASE.map((x,i)=>({id:i+1,title:x[0],genre:x[1]}));
 const rat=load('gt-rat',{});
 const rows=l=>l.map(g=>({...g,avg:null,cnt:0,mine:rat[g.id]||null}));
 const url=new URL(u,'http://x'),p=url.pathname;
 if(p==='/api/config')return {clientId:null};
 if(p==='/api/catalog'&&m==='GET'){
  const ids=url.searchParams.get('ids');
  if(ids){const s=ids.split(',').map(Number);return rows(cat.filter(g=>s.includes(g.id)))}
  const q=(url.searchParams.get('q')||'').toLowerCase();
  return rows(cat.filter(g=>g.title.toLowerCase().includes(q)).slice(0,50))}
 if(p==='/api/catalog'&&m==='POST'){
  const t=String(b.title||'').trim();let g=cat.find(x=>x.title.toLowerCase()===t.toLowerCase());
  if(!g){g={id:Math.max(0,...cat.map(x=>x.id))+1,title:t,genre:''};cat.push(g);save('gt-cat',cat)}
  return rows([g])[0]}
 if(p==='/api/rate'){if(b.rating)rat[b.game_id]=b.rating;else delete rat[b.game_id];save('gt-rat',rat);return {ok:true}}
 if(p==='/api/library'||p==='/api/logout')return {ok:true};
 throw new Error('Nepřihlášen')}
async function detect(){try{const r=await fetch('/api/config');const d=await r.json();offline=!r.ok||!('clientId' in d)}catch(e){offline=true}}
async function jf(u,o){
 if(offline){const m=(o&&o.method)||'GET',b=o&&o.body?JSON.parse(o.body):null;return offlineApi(u,m,b)}
 const r=await fetch(u,o);let d={};try{d=await r.json()}catch(e){}if(!r.ok)throw new Error(d.error||'Chyba serveru');return d}
const send=(u,m,b)=>jf(u,{method:m,headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});

const saved=load('gt-settings',null);
let S=Object.assign({bg:(window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches)?'svetly':'noc',prog:true,rate:true,note:true},saved||{});
let lib=load('gt-lib',[]),stats={},user=null,filter='all',hits=[],cfgId=null,gInit=false,saveT=null,searchT=null;
const say=t=>{$('msg').textContent=t||''};
const avgText=g=>g&&g.cnt?`★ ${String(g.avg).replace('.',',')} (${g.cnt}×)`:'zatím bez hodnocení';

const VARS=['--bg','--bgc','--text','--muted','--card','--line','--acc','--onacc'];
function hexLum(h){const n=parseInt(h.slice(1),16),f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(n>>16&255)+.7152*f(n>>8&255)+.0722*f(n&255)}
function customVars(){
 const col=S.color||'#3a7bd5',img=S.img?load('gt-bgimg',null):null;
 if(img)return {'--bg':`linear-gradient(rgba(8,10,24,.55),rgba(8,10,24,.55)),url("${img}")`,'--bgc':'#10121f','--text':'#fff','--muted':'rgba(255,255,255,.78)','--card':'rgba(14,16,32,.62)','--line':'rgba(255,255,255,.22)','--acc':`color-mix(in srgb,${col},white 45%)`,'--onacc':'#111'};
 const light=hexLum(col)>.45;
 return light
  ?{'--bg':`linear-gradient(160deg,color-mix(in srgb,${col},white 35%),${col})`,'--bgc':col,'--text':'#1b1d2a','--muted':'#4a4f63','--card':'rgba(255,255,255,.72)','--line':'rgba(0,0,0,.14)','--acc':`color-mix(in srgb,${col},black 55%)`,'--onacc':'#fff'}
  :{'--bg':`linear-gradient(160deg,${col},color-mix(in srgb,${col},black 45%))`,'--bgc':col,'--text':'#f4f6ff','--muted':'rgba(255,255,255,.72)','--card':'rgba(255,255,255,.11)','--line':'rgba(255,255,255,.22)','--acc':`color-mix(in srgb,${col},white 55%)`,'--onacc':'#111'}}
function applySettings(){
 const r=document.documentElement;r.dataset.bg=S.bg;
 const cv=S.bg==='vlastni'?customVars():null;
 VARS.forEach(k=>cv?r.style.setProperty(k,cv[k]):r.style.removeProperty(k));
 if(S.color)$('cColor').value=S.color;
 $('cColor').parentElement.classList.toggle('on',S.bg==='vlastni'&&!S.img);
 $('cImg').parentElement.classList.toggle('on',S.bg==='vlastni'&&!!S.img);
 $('cImgDel').hidden=!S.img;
 document.querySelectorAll('.sw').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===S.bg));
 $('oProg').checked=S.prog;$('oRate').checked=S.rate;$('oNote').checked=S.note;
 save('gt-settings',S)}

function persist(){
 if(user){clearTimeout(saveT);saveT=setTimeout(()=>send('/api/library','PUT',lib).catch(()=>{}),500)}
 else save('gt-lib',lib)}

async function refreshStats(){
 const ids=[...new Set(lib.map(e=>e.gid))].filter(Boolean);
 stats={};
 if(ids.length){try{(await jf('/api/catalog?ids='+ids.join(','))).forEach(g=>stats[g.id]=g)}catch(e){}}
 render()}

async function search(){
 const q=$('q').value.trim();
 if(q.length<2){hits=[];return renderHits()}
 try{hits=await jf('/api/catalog?q='+encodeURIComponent(q))}catch(e){hits=[];say('Katalog není dostupný. Je spuštěný server?')}
 renderHits()}

function renderHits(){
 const q=$('q').value.trim();
 let h=hits.map(g=>{const inL=lib.some(e=>e.gid===g.id);
  return `<div class="hit"><div><b>${esc(g.title)}</b> <small>${esc(g.genre||'')}</small><div class="avg">${avgText(g)}</div></div><button class="btn" data-a="add" data-g="${g.id}" ${inL?'disabled':''}>${inL?'V knihovně':'Přidat'}</button></div>`}).join('');
 if(q.length>=2&&!hits.some(g=>g.title.toLowerCase()===q.toLowerCase()))
  h+=`<div class="hit"><span>Nenašel jsi „${esc(q)}“?</span><button class="btn" data-a="new">Přidat do katalogu</button></div>`;
 $('res').innerHTML=h}

function addToLib(g){
 if(lib.some(e=>e.gid===g.id))return;
 lib.unshift({id:Date.now(),gid:g.id,title:g.title,genre:g.genre||'',status:'want',progress:0,note:''});
 stats[g.id]=g;persist();renderHits();render()}

async function newGame(){
 if(!user&&!offline)return say('Do katalogu může přidávat jen přihlášený hráč.');
 try{const g=await send('/api/catalog','POST',{title:$('q').value.trim()});addToLib(g);$('q').value='';hits=[];renderHits();say('')}catch(e){say(e.message)}}

async function rate(gid,v){
 if(!user&&!offline)return say('Hodnotit můžeš po přihlášení přes Google.');
 const cur=stats[gid]&&stats[gid].mine;
 try{await send('/api/rate','PUT',{game_id:gid,rating:cur===v?0:v});say('');await refreshStats()}catch(e){say(e.message)}}

function render(){
 $('bar').innerHTML=[['all','Vše'],...Object.entries(ST)].map(([k,l])=>`<button class="chip" data-f="${k}" aria-pressed="${filter===k}">${l}</button>`).join('');
 const list=lib.filter(e=>filter==='all'||e.status===filter);
 $('stats').textContent=`${lib.length} her v knihovně, ${lib.filter(e=>e.status==='done').length} dohráno`;
 $('grid').innerHTML=list.map(e=>{
  const st=stats[e.gid]||{},mine=st.mine||0;
  const opts=Object.entries(ST).map(([k,l])=>`<option value="${k}"${e.status===k?' selected':''}>${l}</option>`).join('');
  const stars=[1,2,3,4,5].map(i=>`<button class="star${mine>=i?' on':''}" data-a="star" data-gid="${e.gid}" data-v="${i}" aria-label="Hodnocení ${i} z 5">★</button>`).join('');
  return `<article class="card"><div class="top"><h3>${esc(e.title)}</h3><button class="x" data-a="del" data-id="${e.id}" aria-label="Odebrat ${esc(e.title)}">✕</button></div>`
  +(e.genre?`<div class="pill">${esc(e.genre)}</div>`:'')
  +`<select data-a="status" data-id="${e.id}" aria-label="Stav hry">${opts}</select>`
  +(S.prog?`<div><div class="prow"><span>Progress</span><b id="p${e.id}">${e.progress} %</b></div><input type="range" min="0" max="100" value="${e.progress}" data-a="progress" data-id="${e.id}" aria-label="Progress"></div>`:'')
  +(S.rate?`<div><div class="stars">${stars}</div><div class="avg">${mine?`Tvoje: ${mine}/5 · `:''}Hráči: ${avgText(st)}</div></div>`:'')
  +(S.note?`<textarea data-a="note" data-id="${e.id}" placeholder="Poznámka" aria-label="Poznámka">${esc(e.note||'')}</textarea>`:'')
  +`</article>`}).join('')||`<div class="empty">${lib.length?'V tomhle stavu nemáš žádnou hru.':'Knihovna je prázdná. Najdi hru v katalogu nahoře a přidej ji.'}</div>`}

const find=id=>lib.find(e=>e.id==id);
document.addEventListener('click',e=>{
 const t=e.target.closest('button');if(!t)return;
 const d=t.dataset;
 if(t.id==='gear'){const o=$('panel').classList.toggle('open');t.setAttribute('aria-expanded',o);return}
 if(d.t){S.bg=d.t;return applySettings()}
 if(d.f){filter=d.f;return render()}
 if(d.a==='add'){const g=hits.find(x=>x.id==d.g);if(g)addToLib(g)}
 if(d.a==='new')newGame();
 if(d.a==='del'){lib=lib.filter(x=>x.id!=d.id);persist();render()}
 if(d.a==='star')rate(+d.gid,+d.v)});
$('cColor').addEventListener('input',e=>{S.color=e.target.value;S.bg='vlastni';S.img=false;applySettings()});
$('cImg').addEventListener('change',e=>{
 const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;
 if(!f.type.startsWith('image/'))return say('Tohle není obrázek.');
 const im=new Image(),u=URL.createObjectURL(f);
 im.onload=()=>{const k=Math.min(1,1920/Math.max(im.width,im.height)),cv=document.createElement('canvas');
  cv.width=Math.round(im.width*k);cv.height=Math.round(im.height*k);cv.getContext('2d').drawImage(im,0,0,cv.width,cv.height);URL.revokeObjectURL(u);
  let d=cv.toDataURL('image/jpeg',.82);if(d.length>3e6)d=cv.toDataURL('image/jpeg',.6);
  try{localStorage.setItem('gt-bgimg',JSON.stringify(d))}catch(err){return say('Obrázek je moc velký, zkus menší.')}
  S.img=true;S.bg='vlastni';applySettings();say('Pozadí nastaveno.')};
 im.onerror=()=>{URL.revokeObjectURL(u);say('Obrázek se nepodařilo načíst.')};im.src=u});
$('cImgDel').addEventListener('click',()=>{try{localStorage.removeItem('gt-bgimg')}catch(e){}S.img=false;applySettings()});
$('q').addEventListener('input',()=>{clearTimeout(searchT);searchT=setTimeout(search,300)});
['oProg','oRate','oNote'].forEach(id=>$(id).addEventListener('change',()=>{S.prog=$('oProg').checked;S.rate=$('oRate').checked;S.note=$('oNote').checked;applySettings();render()}));
document.addEventListener('input',e=>{const t=e.target,x=t.dataset.a&&find(t.dataset.id);
 if(t.dataset.a==='progress'&&x){x.progress=+t.value;$('p'+x.id).textContent=x.progress+' %';persist()}
 if(t.dataset.a==='note'&&x){x.note=t.value;persist()}});
document.addEventListener('change',e=>{const t=e.target,x=t.dataset.a&&find(t.dataset.id);
 if(t.dataset.a==='status'&&x){x.status=t.value;if(x.status==='done')x.progress=100;persist();render()}
 if(t.dataset.a==='progress'&&x){if(x.progress===100)x.status='done';else if(x.progress>0&&x.status==='want')x.status='playing';persist();render()}});

function loadGsi(){return new Promise((ok,fail)=>{if(window.google&&google.accounts)return ok();const s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=true;s.onload=ok;s.onerror=fail;document.head.appendChild(s)})}
async function showAuth(){
 const a=$('auth');
 if(user){a.innerHTML=(user.picture?`<img src="${esc(user.picture)}" alt="" referrerpolicy="no-referrer">`:'')+`<span>${esc(user.name||user.email)}</span><button class="chip" id="outBtn">Odhlásit se</button>`;
  $('outBtn').onclick=async()=>{try{await send('/api/logout','POST',{})}catch(e){}user=null;lib=load('gt-lib',[]);showAuth();refreshStats()};return}
 if(offline){a.textContent=location.hostname.endsWith('github.io')?'Ukázka na GitHub Pages: katalog, knihovna i hodnocení se ukládají jen v tomto prohlížeči. Přihlášení přes Google a sdílený katalog fungují se spuštěným serverem (viz README).':'Režim bez serveru: katalog, knihovna i hodnocení se ukládají jen v tomto prohlížeči.';return}
 if(!cfgId){a.textContent='Přihlášení přes Google není nastavené (chybí GOOGLE_CLIENT_ID).';return}
 a.textContent='Načítám přihlášení…';
 try{await loadGsi();if(!gInit){google.accounts.id.initialize({client_id:cfgId,callback:onCred});gInit=true}
  a.innerHTML='<div id="gbtn"></div>';google.accounts.id.renderButton($('gbtn'),{theme:'outline',size:'large',locale:'cs'})}
 catch(e){a.textContent='Přihlášení Google se nepodařilo načíst.'}}
async function onCred(r){
 try{const d=await send('/api/login','POST',{credential:r.credential});const local=lib;user=d;lib=d.library.length?d.library:local;persist();await showAuth();refreshStats()}
 catch(e){$('auth').textContent='Přihlášení se nepovedlo: '+e.message}}
async function initAuth(){
 await detect();
 try{cfgId=(await jf('/api/config')).clientId}catch(e){$('auth').textContent='';return}
 if(cfgId){try{const me=await jf('/api/me');user=me;lib=me.library}catch(e){}}
 await showAuth();refreshStats()}

$('themes').innerHTML=THEMES.map(([k,n,c])=>`<button class="sw" data-t="${k}" title="${n}" aria-label="Pozadí ${n}" aria-pressed="false" style="background:${c}"></button>`).join('');
applySettings();render();initAuth();
