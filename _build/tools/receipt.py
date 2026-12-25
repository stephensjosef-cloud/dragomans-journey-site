from chrome import write
import sys

CSS = r"""
.lay{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);grid-template-areas:'pick paper' 'acts paper';grid-template-rows:auto 1fr;gap:28px;align-items:start}
.lay>.a-pick{grid-area:pick}.lay>.a-paper{grid-area:paper}.lay>.a-acts{grid-area:acts}
@media (max-width:900px){.lay{grid-template-columns:minmax(0,1fr);grid-template-areas:'pick' 'paper' 'acts';grid-template-rows:none}.lay>.a-acts{margin-top:-12px}.lay>.a-paper{position:static!important}}
.row2{padding:2px 0 6px}
.row2 .fold{min-height:48px;font-size:14px}
.ed{display:grid;grid-template-columns:72px minmax(0,1fr) 48px;gap:8px;align-items:center;padding:2px 0 14px;font-family:'Instrument Sans','Helvetica Neue',system-ui,sans-serif}
.ed>.private{grid-column:1/-1;grid-row:1}.ed>[data-f=name]{grid-column:1/3;grid-row:2}.ed>.x{grid-column:3;grid-row:2}
.ed>[data-f=min]{grid-column:1;grid-row:3}.ed>.per{grid-column:2/4;grid-row:3}.ed>.v{grid-column:1/-1;grid-row:4}
@media (max-width:400px){.paper{padding-left:18px;padding-right:18px}}
.ed input,.ed select{min-height:48px;padding:8px 10px;font-size:16px}
.ed .v{font-size:14px;color:#5A635D}
.ed .v label{display:flex;flex-direction:column;gap:6px}
.ed .x{font:inherit;cursor:pointer;min-height:48px;border:1.5px solid #CFC6B2;background:transparent;border-radius:2px;font-size:20px;line-height:1;color:#5A635D}
.ed .x:hover{border-color:#16201C;color:#16201C}
.chip.add::before{content:'+ ';font-weight:700}
#presets{display:contents}
.chip.used{background:#16201C;border-color:#16201C;color:#F2EDE1;cursor:default}
.chip.used::before{content:'';display:inline-block;width:5px;height:10px;margin:0 9px 3px 1px;border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg);vertical-align:middle}
.paper{background:#FFFDF7;color:#16201C;font-family:'JetBrains Mono',ui-monospace,monospace;font-size:14px;line-height:1.55;padding:28px 26px 34px;box-shadow:0 24px 48px rgba(22,32,28,.18),0 2px 0 rgba(22,32,28,.08);position:relative;
  -webkit-mask:linear-gradient(#000 0 0) top/100% calc(100% - 12px) no-repeat,conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/16px 12px repeat-x;
  mask:linear-gradient(#000 0 0) top/100% calc(100% - 12px) no-repeat,conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/16px 12px repeat-x}
.paper h2{font-family:'JetBrains Mono',monospace;font-size:16px;letter-spacing:.14em;text-align:center;margin:0}
.paper .c{text-align:center;color:#5A635D;margin:2px 0 0}
.paper hr{border:0;border-top:1.5px dashed #9AA097;margin:14px 0}
.rl{display:flex;justify-content:space-between;gap:12px}
.rl span:first-child{min-width:0;overflow-wrap:anywhere}
.rl span:last-child{white-space:nowrap;text-align:right}
.rs{color:#5A635D;font-size:12.5px;margin:0 0 8px}
.tot{font-weight:700;font-size:17px}
.big2{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;font-size:44px;line-height:1;color:#C2461B;text-align:center;margin:6px 0 2px}
.t-draft{color:#16201C}.t-form{color:#2E7D4F}.t-connect{color:#3B4540}.t-tool{color:#A93F17}.t-human{color:#5A635D}.t-look{color:#8A6A12}
@media print{.noprint{display:none!important}body{background:#fff}.lay{display:block}.paper{box-shadow:none;-webkit-mask:none;mask:none;border:1px dashed #999;max-width:440px;margin:0 auto}}
"""

BODY = r"""
  <noscript><p style="margin:0;font-size:17px;color:#3B4540">This tool needs JavaScript to run.</p></noscript>
  <div class="lay">
    <div style="display:flex;flex-direction:column;gap:24px;min-width:0" class="noprint a-pick">
      <section class="panel" aria-labelledby="a-h">
        <h2 id="a-h" class="label">Tap the chores that eat your week</h2>
        <div class="chips"><div id="presets"></div><button type="button" class="chip" id="addown">+ Something else</button></div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin-top:16px">
          <label style="display:flex;flex-direction:column;gap:6px;max-width:260px"><span class="label" style="margin:0">What an hour of it is worth</span>
            <span style="display:flex;align-items:center;gap:8px"><span style="font-size:20px">$</span><input id="rate" type="number" min="0" step="1" value="30" style="width:110px"><span>an hour</span></span></label>
        </div>
        <p class="private" style="margin-top:8px">Their pay if staff do it. Yours if you do it, which is usually more than you think.</p>
      </section>
    </div>

    <div class="a-paper" style="display:flex;flex-direction:column;gap:16px;position:sticky;top:16px">
      <div class="paper" id="paper"><div id="p-head"></div><div id="rows"></div><div id="p-foot" aria-live="polite"></div></div>
    </div>

    <div class="a-acts" style="display:flex;flex-direction:column;gap:16px;min-width:0">
      <div class="noprint" style="display:flex;flex-wrap:wrap;gap:10px">
        <a class="btn hot" id="bring" href="start.html">Bring this receipt to a Blueprint</a>
        <button type="button" class="btn ghost" id="copy">Copy it</button>
        <button type="button" class="btn ghost" id="print">Print it</button>
      </div>
      <p class="private noprint">The hours you could get back are a rough rule of thumb for each kind of chore, not a promise. The real numbers come from me watching how the work actually gets done.</p>
    </div>
  </div>
"""

SCRIPT = r"""
(function(){
var V={
 draft:['AI drafts it, you approve',0.6],
 form:['A form or a setting fixes it. No AI needed.',0.75],
 connect:['Connect the apps you already have',0.7],
 tool:['A one-time build',0.7],
 human:['Keep this human. It is the job.',0],
 look:['Worth a look on Day 1',0.3]
};
var PRESETS=[
 ['Answering the same questions',30,'day','draft'],
 ['Booking and rescheduling',20,'day','form'],
 ['Copying info between apps',30,'day','connect'],
 ['Writing social posts',90,'week','draft'],
 ['Editing videos or photos',120,'week','tool'],
 ['Invoices and chasing payments',60,'week','form'],
 ['Matching invoices to payments',60,'week','connect'],
 ['Chasing permits and paperwork',45,'week','draft'],
 ['Chasing client documents',45,'week','draft'],
 ['Staff schedules',60,'week','form'],
 ['Inventory counts and reorders',60,'week','connect'],
 ['Meeting notes and follow-ups',45,'week','draft'],
 ['The newsletter',120,'month','draft'],
 ['Monthly numbers for an owner or partner',360,'month','draft'],
 ['Talking with customers',60,'day','human']
];
var PER={day:['a workday',250],week:['a week',50],month:['a month',12]};
var lines=[],uid=0;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function money(n){return '$'+Math.round(n).toLocaleString('en-US')}
function hrs(n){return (n<10?(Math.round(n*10)/10):Math.round(n)).toLocaleString('en-US')+' hr'}
function addPreset(i){var p=PRESETS[i];lines.push({name:p[0],min:p[1],per:p[2],v:p[3],pi:i,id:++uid});renderLines();renderReceipt();focusLine(lines.length-1)}
/* T-84 FIX-SITE-1 F8: after a chore is added or removed, keyboard focus goes to that line (or the next one, or the
   one before it), and to the chore chips when no line is left, never to the page itself. */
function focusLine(i){
  var rows=document.querySelectorAll('#rows .row2'),row=rows[i]||rows[i-1];
  var t=row?row.querySelector('.fold'):document.querySelector('#presets [data-p]:not([aria-disabled])')||document.getElementById('addown');
  if(t)t.focus();
}
function renderPresets(){
  document.getElementById('presets').innerHTML=PRESETS.map(function(p,i){var used=lines.some(function(l){return l.pi===i});
    return '<button type="button" class="chip add'+(used?' used':'')+'" data-p="'+i+'" '+'aria-pressed="'+used+'"'+(used?' aria-disabled="true"':'')+'>'+djNw(esc(p[0]))+'</button>'}).join('');
}
/* Each chore is a line on the receipt. "Change" opens its fields under it (T-18). */
function renderLines(){
  renderPresets();
  document.getElementById('rows').innerHTML=lines.map(function(l,i){
    return '<div class="row2" data-i="'+i+'"><div class="rl"><span data-o="name"></span><span data-o="money"></span></div><p class="rs"><span data-o="hrs"></span>&nbsp;·&nbsp;<span data-o="v"></span></p>'+
      '<button type="button" class="fold noprint" aria-expanded="'+(!!l.open)+'" aria-controls="ed-'+l.id+'" data-o="change">Change</button>'+
      '<div class="ed noprint" id="ed-'+l.id+'"'+(l.open?'':' hidden')+'><p class="private">Guess. Close is good enough.</p><input aria-label="Chore, '+esc(l.name)+'" data-f="name" value="'+esc(l.name)+'">'+
      '<input aria-label="Minutes, '+esc(l.name)+'" type="number" min="0" max="9999" step="5" data-f="min" value="'+l.min+'">'+
      '<select class="per" aria-label="How often, '+esc(l.name)+'" data-f="per">'+Object.keys(PER).map(function(k){return '<option value="'+k+'"'+(l.per===k?' selected':'')+'>min '+PER[k][0]+'</option>'}).join('')+'</select>'+
      '<button type="button" class="x" data-del="'+i+'" aria-label="Remove '+esc(l.name)+'">×</button>'+
      (l.pi==null?'<span class="v"><label>What fixes it? <select data-f="v" aria-label="What fixes it, '+esc(l.name)+'">'+Object.keys(V).map(function(k){return '<option value="'+k+'"'+(l.v===k?' selected':'')+'>'+V[k][0]+'</option>'}).join('')+'</select></label></span>':'')+'</div></div>';
  }).join('');
}
/* T-98: minutes stop at 9,999, and a chore with its name wiped out goes by what it was, never by nothing. */
function mins(l){return Math.min(9999,Math.max(0,parseFloat(l.min)||0))}
function called(l){return l.name.trim()||(l.pi==null?'Something else':PRESETS[l.pi][0])}
function calc(){
  var rate=Math.max(0,parseFloat(document.getElementById('rate').value)||0),tot=0,back=0;   /* T-48 E6: never below 0 */
  var rows=lines.map(function(l){var h=mins(l)/60*PER[l.per][1];var b=h*V[l.v][1];tot+=h;back+=b;return {l:l,h:h,b:b,m:Math.round(h*rate)}});
  /* T-50 H-01: TOTAL is the sum of the dollar amounts printed on the lines, so the receipt adds up */
  var totM=rows.reduce(function(a,r){return a+r.m},0);
  return {rows:rows,tot:tot,back:back,rate:rate,totM:totM};
}
/* The weekday, from New Year's Day on, when h hours of 8-hour workdays end. T-50 H-34: worked out in a few
   steps, never a day at a time, so a huge number answers at once; null when there is nothing to do or the
   date is past what a date can show. */
function finishDate(h){
  if(!(h>0)||!isFinite(h))return null;
  var n=Math.ceil(h/8),d=new Date(new Date().getFullYear()+1,0,1);
  while(d.getDay()===0||d.getDay()===6)d.setDate(d.getDate()+1);
  var weeks=Math.floor((n-1)/5),rem=(n-1)%5;
  if(weeks>5e6)return null;
  d.setDate(d.getDate()+weeks*7);
  while(rem>0){d.setDate(d.getDate()+1);if(d.getDay()>0&&d.getDay()<6)rem--}
  if(isNaN(d.getTime())||d.getFullYear()>9999)return null;
  return d;
}
function receiptText(c){
  var out=['BUSYWORK RECEIPT','dragomansjourney.com/receipt.html',''];
  c.rows.forEach(function(r){out.push(called(r.l)+': '+hrs(r.h)+' a year, '+money(r.m)+' ('+V[r.l.v][0]+')')});
  out.push('','Total: '+hrs(c.tot)+' a year, '+money(c.totM),'You could get back: about '+hrs(c.back)+' ('+money(c.back*c.rate)+')');
  return out.join('\n');
}
function renderReceipt(){
  var c=calc(),d=new Date();
  document.getElementById('p-head').innerHTML='<h2>BUSYWORK RECEIPT</h2><p class="c">'+d.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})+'&nbsp;·&nbsp;1 year of it</p><hr>';
  var rows=document.querySelectorAll('#rows .row2'),f=document.getElementById('p-foot');
  c.rows.forEach(function(r,i){var el=rows[i];if(!el)return;
    el.querySelector('[data-o=name]').innerHTML=djNw(esc(called(r.l)));
    el.querySelector('[data-o=money]').textContent=money(r.m);
    el.querySelector('[data-o=hrs]').textContent=hrs(r.h)+' a year';
    var v=el.querySelector('[data-o=v]');v.className='t-'+r.l.v;v.textContent=V[r.l.v][0];
    el.querySelector('[data-o=change]').setAttribute('aria-label','Change '+called(r.l));
    el.querySelector('[data-del]').setAttribute('aria-label','Remove '+called(r.l));
    /* T-66 H2-38: each edit field's name carries its chore, so a screen reader can tell the rows apart */
    el.querySelectorAll('[data-f]').forEach(function(x){var k={name:'Chore',min:'Minutes',per:'How often',v:'What fixes it'}[x.getAttribute('data-f')];if(k)x.setAttribute('aria-label',k+', '+called(r.l))});
  });
  if(!c.rows.length){f.innerHTML='<p class="c" style="padding:24px 0">Nothing rung up yet.</p>';updateBring(c);return}
  var weeks=c.tot/40, fin=finishDate(c.tot);
  var backWeek=c.back*c.rate/50, payback=backWeek>0?Math.ceil(3000/backWeek):0;
  f.innerHTML='<hr><div class="rl tot"><span>TOTAL</span><span>'+money(c.totM)+'</span></div><div class="rl"><span>Hours</span><span>'+hrs(c.tot)+'</span></div>'+
    '<div class="rl"><span>Full work weeks</span><span>'+(Math.round(weeks*10)/10).toLocaleString('en-US')+'</span></div><hr>'+
    /* T-50 H-02, H-03: the finish date carries its year, and shows only when there are hours to finish */
    (fin?'<p style="margin:0">Done all at once, starting New Year\'s Day, you\'d finish on</p><p class="big2">'+fin.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'})+'</p><hr>':'')+
    '<div class="rl tot"><span>You could get back</span><span>'+money(c.back*c.rate)+'</span></div><div class="rl"><span>Hours</span><span>'+hrs(c.back)+'</span></div>'+
    (payback>=1&&payback<=52?'<p style="margin:10px 0 0">At that pace, a Build from $3,000 would pay for itself in about <b>'+payback+' week'+(payback===1?'':'s')+'</b>.</p>':'')+
    '<hr><p class="c">KEEP THIS RECEIPT<br>THANK YOU FOR COUNTING</p>';
  updateBring(c);
}
function updateBring(c){
  var a=document.getElementById('bring');
  if(!c.rows.length){a.href='start.html';return}
  /* T-84 FIX-SITE-1 F7: only the chores not kept human go to the Blueprint form; all kept human, no never= part. */
  var send=c.rows.filter(function(r){return r.l.v!=='human'});
  if(!send.length){a.href='start.html#pile='+encodeURIComponent('A weekly task that eats hours');return}
  var sum=send.reduce(function(t,r){return t+r.h},0);
  var top=send.slice().sort(function(x,y){return y.h-x.h}).slice(0,4).map(function(r){return called(r.l).toLowerCase()+' ('+hrs(r.h)+' a year)'});
  var never='From my Busywork Receipt: '+top.join(', ')+'. About '+hrs(sum)+' a year in all.';
  a.href='start.html#pile='+encodeURIComponent('A weekly task that eats hours')+'&never='+encodeURIComponent(never);
}
document.addEventListener('click',function(e){
  var p=e.target.closest('[data-p]');if(p&&!p.hasAttribute('aria-disabled')){addPreset(+p.dataset.p);return}
  var x=e.target.closest('[data-del]');if(x){var di=+x.dataset.del;lines.splice(di,1);renderLines();renderReceipt();focusLine(di);return}
});
document.getElementById('rows').addEventListener('input',function(e){
  var row=e.target.closest('.row2');if(!row)return;var l=lines[+row.dataset.i],f=e.target.dataset.f;if(!f)return;
  l[f]=e.target.value;typed();
});
/* T-84 FIX-SITE-1 F8: the total is read out once, about a second after the typing stops, not on every key. */
var hush;
function typed(){var f=document.getElementById('p-foot');f.setAttribute('aria-live','off');renderReceipt();clearTimeout(hush);
  hush=setTimeout(function(){f.setAttribute('aria-live','polite');renderReceipt()},1000)}
document.getElementById('rows').addEventListener('change',function(e){var row=e.target.closest('.row2'),f=e.target.dataset.f;if(row&&(f==='per'||f==='v')){lines[+row.dataset.i][f]=e.target.value;renderReceipt()}
  if(row&&f==='min'&&parseFloat(e.target.value)>9999){lines[+row.dataset.i].min=e.target.value='9999';renderReceipt()}});
document.getElementById('rows').addEventListener('click',function(e){var b=e.target.closest('.fold');if(b){var row=b.closest('.row2');lines[+row.dataset.i].open=b.getAttribute('aria-expanded')!=='true'}});
document.getElementById('rate').addEventListener('input',typed);
document.getElementById('addown').addEventListener('click',function(){lines.push({name:'Something else',min:30,per:'week',v:'look',pi:null,id:++uid,open:true});renderLines();renderReceipt();var ins=document.querySelectorAll('#rows .ed input[data-f=name]');var last=ins[ins.length-1];if(last){last.focus();last.select()}});
document.getElementById('copy').addEventListener('click',function(){djCopy(receiptText(calc()),'Receipt')});
document.getElementById('print').addEventListener('click',function(){window.print()});
[0,2,3].forEach(function(i){var p=PRESETS[i];lines.push({name:p[0],min:p[1],per:p[2],v:p[3],pi:i,id:++uid})});
renderLines();renderReceipt();
/* T-84 FIX-SITE-1 F3: Back and Forward put the fields back after the first render, so read them and draw again. */
function fromFields(){
  document.querySelectorAll('#rows .row2').forEach(function(row){var l=lines[+row.dataset.i];if(!l)return;
    row.querySelectorAll('[data-f]').forEach(function(x){l[x.getAttribute('data-f')]=x.value})});
  renderReceipt();
}
window.addEventListener('pageshow',fromFields);
window.addEventListener('load',function(){setTimeout(fromFields,0)});
})();
"""

write(sys.argv[1], "receipt.html",
      title="Busywork Receipt",
      description="A free calculator for small businesses: ring up the chores that eat your week and see what they cost in a year, and which ones could honestly come back.",
      kicker="Free tool",
      h1="Ring up your<br>busywork",
      lede="Tap the chores that eat your week. See what a year of them costs you.",
      css=CSS, body=BODY, script=SCRIPT, folds=True,
      cta_h="Want the real numbers?", cta_p="The first step is me watching how the work actually gets done. Start with a free 15-minute call.",   # T-57 R1
      cta_href="call.html", cta_btn="Free 15-minute call")
