/* Dragoman's Journey visits (T-73, Dec 12, 2026): what visitors do here, first-party, never what they type.
Source _build/visits.src.js; the Terms page's Privacy section says what it records. */
(function(){
var W=window,D=document,N=navigator,L=location,ls=null,ss=null;
function g(f){return function(a,b,c){try{return f(a,b,c)}catch(e){}}}
g(function(){
var S=D.currentScript||D.querySelector('script[data-u]'),U=S&&S.getAttribute('data-u');
try{ls=W.localStorage;ls.getItem('dj-skip')}catch(e){ls=null}
// Josef's switches: #dj-skip-me stops counting this browser, #dj-count-me restarts it.
var h=L.hash==='#dj-skip-me'?1:L.hash==='#dj-count-me'?2:0;
if(h){
 try{if(h===1)ls.setItem('dj-skip','1');else ls.removeItem('dj-skip')}catch(e){}
 try{history.replaceState(history.state,'',L.pathname+L.search)}catch(e){}
}
if(!U||N.globalPrivacyControl===true||N.doNotTrack==='1'||W.doNotTrack==='1'||N.webdriver===true)return;
if(ls&&ls.getItem('dj-skip')==='1')return;
var p=(L.pathname.split('/').pop()||'index').toLowerCase();
if(!/\.html$/.test(p))p+='.html';
if(!/^[a-z0-9-]+\.html$/.test(p))return;
var tz='';
try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
// In Europe, or with no storage: one id for this tab only, nothing kept.
var tab=!ls||/^(Europe\/|Atlantic\/(Canary|Madeira|Azores|Reykjavik)|Asia\/(Nicosia|Famagusta)|Arctic\/)/.test(tz),Q=[],seq=0,sent={},res={},count=0,rec,tabId;
function now(){return Date.now()}
function rid(){
 var a=new Uint8Array(8),s='';crypto.getRandomValues(a);
 for(var i=0;i<8;i++)s+=(a[i]+256).toString(16).slice(1);
 return s;
}
function clean(v){
 return typeof v==='number'&&isFinite(v)?String(Math.round(v)):String(v==null?'':v).toLowerCase().replace(/[^a-z0-9:._-]/g,'').slice(0,64);
}
function host(u){var m=/^https?:\/\/([^\/?#:]+)/i.exec(u||'');return m?m[1].toLowerCase():''}
function ours(x){return x===L.hostname||/^(www\.)?dragomansjourney\.com$/.test(x)}
function touch(){
 var r=host(D.referrer),q=new URLSearchParams(L.search),u=[];
 ['source','medium','campaign','term','content'].forEach(function(k){
  u.push(String(q.get('utm_'+k)||'').toLowerCase().replace(/[^a-z0-9_-]/g,'').slice(0,40));
 });
 return {r:ours(r)?'':r,u:u,l:p};
}
function load(){
 var x=null;
 try{x=JSON.parse(ls.getItem('dj-id'))}catch(e){}
 if(!x||!/^[0-9a-f]{16}$/.test(x.id)||typeof x.m!=='number')return null;
 var end=new Date(x.m);end.setUTCMonth(end.getUTCMonth()+13);
 return now()<end.getTime()?x:null;
}
// A new visit after 30 minutes with no event; a new visitor id 13 months after it was made.
function visit(){
 if(tab){
  if(!tabId){
   try{ss=W.sessionStorage;tabId=ss.getItem('dj-v')}catch(e){ss=null}
   if(!/^[0-9a-f]{16}$/.test(tabId||'')){tabId=rid();try{ss.setItem('dj-v',tabId)}catch(e){}}
   rec={id:tabId,n:1,s:tabId,vt:touch(),f:null};
  }
  return;
 }
 var x=load(),t=now();
 if(!x)x={id:rid(),m:t,n:0,a:0};
 if(!x.s||t-x.a>18e5){
  x.n=(x.n|0)+1;x.s=rid();x.vt=touch();
  if(!x.f)x.f={r:x.vt.r,u:x.vt.u,l:p,d:new Date(t).toISOString().slice(0,10)};
 }
 x.a=t;
 if(rec&&Q.length&&(rec.s!==x.s||rec.id!==x.id))flush();
 rec=x;
 try{ls.setItem('dj-id',JSON.stringify(rec))}catch(e){}
}
function add(e,keep){
 if(++count>300)return;
 if(!keep||!rec)visit();
 e.p=p;e.q=++seq;Q.push(e);
}
function flush(){
 if(!Q.length||!rec)return;
 var head={v:rec.id,s:rec.s,n:rec.n},all=Q.splice(0,Q.length);
 function body(x){return JSON.stringify({v:head.v,s:head.s,n:head.n,e:x})}
 while(all.length){
  var part=all.splice(0,50),b=body(part),ok=false;
  while(b.length>7900&&part.length>1){all.unshift(part.pop());b=body(part)}
  try{ok=N.sendBeacon(U,new Blob([b],{type:'text/plain'}))}catch(e){}
  if(!ok)try{fetch(U,{method:'POST',keepalive:true,body:b,credentials:'omit'}).catch(function(){})}catch(e){}
 }
}
function goal(k){
 var f=rec.f,t=rec.vt,e={t:'goal',k:k,r:t.r,u:t.u,l:t.l};
 if(f){e.f={r:f.r,u:f.u,l:f.l,d:f.d};e.x=String(Math.floor((now()-Date.parse(f.d))/864e5))}
 add(e);
}
function once(k){if(sent[k])return false;return sent[k]=1}
// Page hooks: djv(type, tool, a fixed word or a count); anything else is dropped.
var DW=/^(ok|empty|failed|damaged|too-long|not-english|png|pngall|copy|print|refused|email|not-a-url|scheme|port|credentials|ip|private-name|no-host|private-ip|no-such-host|dns-failed|timeout|unreachable|too-many-redirects|pdf|not-html|budget|wait)$/;
W.djv=g(function(type,name,value){
 if(!/^(tool_(start|result|action|error)|form_send)$/.test(type)||!/^(checkup|voicecheck|receipt|captions|scaler|shotlist|comp3|call|blueprint|briefing|join-birdleague|join-deepcuts)$/.test(name))return;
 var k=name,x=typeof value==='number'&&value>=0&&value<1e5?String(value|0):DW.test(value)?value:'';
 if(type==='tool_start'&&!once('ts'+k))return;
 if(type==='tool_result'){if(res[k]===x)return;res[k]=x}
 add({t:type,k:k,x:x});
 if(type==='form_send'&&x==='ok'&&/^(call|blueprint|briefing|join-birdleague|join-deepcuts)$/.test(k))goal(k);
 if(type==='form_send'||type==='tool_result')flush();
});
function form(f){
 if(!f)return '';
 if(f.id==='cl')return 'call';
 if(f.id==='bp')return 'blueprint';
 if(f.id==='br')return 'briefing';
 return /(^|\s)jf(\s|$)/.test(f.className||'')?'join-'+clean(f.getAttribute('data-list')):'';
}
// Forms: which one started and which fields were filled, by name, never what is in them.
D.addEventListener('focusin',g(function(e){
 var k=form(e.target&&e.target.form);
 if(k&&once('fs'+k))add({t:'form_start',k:k});
}),true);
D.addEventListener('change',g(function(e){
 var el=e.target,k=form(el.form),f=clean(el.getAttribute('name')||el.id);
 if(!k||!f||f==='website')return;
 if(once('fs'+k))add({t:'form_start',k:k});
 if(once('ff'+k+f))add({t:'form_field',k:k,x:f});
}),true);
D.addEventListener('click',g(function(e){
 var el=e.target.closest('[data-t]');
 if(!el)return;
 var x='button',href=el.tagName==='A'?el.getAttribute('href')||'':'';
 if(/^tel:/i.test(href))x='tel';
 else if(/^mailto:/i.test(href))x='mail';
 else if(href){
  var u=new URL(href,L.href),q=u.pathname.split('/').pop()||'index';
  x=ours(u.hostname)?'page:'+clean(/\.html$/.test(q)?q:q+'.html'):'out:'+clean(u.hostname);
 }
 add({t:'click',k:clean(el.getAttribute('data-t')),x:x});
 if(x==='tel'||x==='mail'){goal(x);flush()}
}),true);
// How far down: 25, 50, 75 and 100 percent, each once.
var deep=0;
function depth(){
 var hgt=Math.max(D.documentElement.scrollHeight,D.body?D.body.scrollHeight:0);
 return hgt?Math.min(100,Math.round((W.scrollY+W.innerHeight)/hgt*100)):0;
}
W.addEventListener('scroll',g(function(){
 var d=depth();
 if(d>deep)deep=d;
 [25,50,75,100].forEach(function(m){if(d>=(m===100?99:m)&&once('sc'+m))add({t:'scroll',k:String(m)})});
}),{passive:true});
// Sections: an h2 with an id on screen for a second, once each.
if(W.IntersectionObserver){
 var tm={},io=new IntersectionObserver(g(function(list){
  list.forEach(function(en){
   var id=clean(en.target.id);
   if(en.isIntersecting)tm[id]=tm[id]||setTimeout(g(function(){if(once('se'+id))add({t:'section',k:id})}),1000);
   else{clearTimeout(tm[id]);tm[id]=0}
  });
 }));
 D.querySelectorAll('h2[id]').forEach(function(h2){io.observe(h2)});
}
W.addEventListener('error',g(function(e){
 if(once('er'+e.lineno+':'+e.colno))add({t:'js_error',k:clean(e.error&&e.error.name||'error'),x:clean(e.lineno+':'+e.colno)},1);
}));
// Active seconds in view since the last leave, and the deepest scroll.
var shown=D.visibilityState==='hidden'?0:now(),secs=0;
function leave(){
 if(shown){secs+=now()-shown;shown=0}
 add({t:'leave',k:String(Math.max(deep,depth())),x:String(Math.round(secs/1000))},1);
 secs=0;flush();
}
D.addEventListener('visibilitychange',g(function(){if(D.visibilityState==='hidden')leave();else shown=now()}));
W.addEventListener('pagehide',g(function(){if(shown)leave()}));
setInterval(g(function(){if(Q.length)flush()}),15000);
visit();
var v=touch(),w=W.innerWidth;
deep=depth();
add({t:'view',r:v.r,u:v.u,l:rec.vt.l,w:rec.n>1?1:0,b:w<600?'phone':w<1024?'tablet':'desktop'});
})();
})();
