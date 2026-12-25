from chrome import write
import sys

CSS = r"""
.lay{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,380px);grid-template-areas:'in st' 'len st' 'vd st' 'set st' 'ck st' 'sc st';grid-template-rows:auto auto auto auto auto 1fr;gap:24px;align-items:start}
.lay>.a-in{grid-area:in}.lay>.a-len{grid-area:len}
.a-len .label{color:#676D66}.lay>.a-vd{grid-area:vd}.lay>.a-set{grid-area:set}.lay>.a-ck{grid-area:ck}.lay>.a-sc{grid-area:sc}.lay>.stage{grid-area:st;align-self:stretch}
.stage-in{position:sticky;top:16px;display:flex;flex-direction:column;gap:12px;align-items:center}
@media (max-width:860px){.lay{grid-template-columns:minmax(0,1fr);grid-template-areas:'in' 'st' 'len' 'vd' 'set' 'ck' 'sc';grid-template-rows:none}.stage-in{position:static}}
.verdict{display:flex;gap:12px;align-items:flex-start;margin:0;font-size:19px;font-weight:700;line-height:1.4}
.verdict .dot{width:14px;height:14px;margin-top:6px}
.phone{width:min(340px,100%);aspect-ratio:9/16;border:10px solid #16201C;border-radius:34px;overflow:hidden;background:#3B4540;position:relative}
.phone canvas{width:100%;height:100%;display:block}
.row{display:flex;flex-wrap:wrap;gap:22px 32px}
.row>div{min-width:min(240px,100%)}
.verdicts{display:flex;flex-direction:column;gap:8px;margin:0;padding:0;list-style:none}
.verdicts li{display:flex;gap:10px;align-items:flex-start;font-size:16px}
.dot{flex:none;width:12px;height:12px;border-radius:50%;margin-top:7px}
.ok{background:#2E7D4F}.warn{background:#D9A520}.bad{background:#C2461B}
.cards{display:flex;flex-direction:column;gap:10px}
.cardline{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;padding:12px 14px;background:#fff;border:1.5px solid #CFC6B2;border-radius:2px;cursor:pointer;text-align:left;font:inherit;color:#16201C;width:100%}
.cardline[aria-pressed="true"]{border-color:#16201C;box-shadow:inset 4px 0 0 #E8592B}
.cardline .n{font-family:'JetBrains Mono',monospace;font-size:13px;color:#6B716A}
/* T-25 F3: each part is drawn the way the reel draws it: the fitter's own lines, never
   reflowed to the page's width. The text box is the reel's caption width (--k = text size
   over that width, set by render()), scaled down to fit the card, never above 15px. */
.cardline .t{container-type:inline-size;min-width:0}
.cardline .t>span{display:block;white-space:pre;font-size:min(15px,calc(100cqi * var(--k,0.066)));line-height:1.35}
/* On a small phone the seconds sit under the words, so the drawing gets the card's width. */
@media (max-width:420px){.cardline{grid-template-columns:auto minmax(0,1fr);row-gap:4px}.cardline .s{grid-column:2}}
.cardline .s{font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:700}
.legend{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px;color:#5A635D}
.legend i{display:inline-block;width:12px;height:12px;background:rgba(232,89,43,.45);border:1px dashed #E8592B;margin-right:6px;vertical-align:-1px}
input[type=file]{padding:8px;min-height:auto;background:transparent;border-style:dashed}
"""

BODY = r"""
  <noscript><p style="margin:0;font-size:17px;color:#3B4540">This tool needs JavaScript to run.</p></noscript>
  <div class="lay">
      <section class="panel a-in" aria-labelledby="w-h">
        <h2 id="w-h" class="label">Your caption</h2>
        <label for="cap" class="label" style="position:absolute;left:-9999px">Caption text</label>
        <textarea id="cap" spellcheck="true">Fresh sourdough comes out of the oven at 7 every morning. Come early, because the first batch is always gone by 9.</textarea>
      </section>

      <div class="a-len"><label class="label" for="secs" style="display:block">How long is your clip? (1 to 60 seconds)</label>
        <div style="display:flex;gap:8px;align-items:center"><input id="secs" type="number" min="1" max="60" step="0.5" value="7.5" style="width:96px"><span>seconds</span></div></div>

      <p class="verdict a-vd" id="verdict" role="status"><span class="dot" id="v-dot" aria-hidden="true"></span><span id="v-text"></span></p>

      <div class="a-set">
        <button type="button" class="fold" id="f-look" aria-expanded="false" aria-controls="look">Change how it looks</button>
        <section class="panel" id="look" aria-labelledby="f-look" hidden style="margin-top:8px">
          <div class="row">
            <div><p class="label" id="l-size">Text size</p><div class="chips" role="group" aria-labelledby="l-size" id="c-size"></div></div>
            <div><p class="label" id="l-pos">Where on screen</p><div class="chips" role="group" aria-labelledby="l-pos" id="c-pos"></div></div>
            <div><p class="label" id="l-box">Box behind the words</p><div class="chips" role="group" aria-labelledby="l-box" id="c-box"></div></div>
            <div><p class="label" id="l-app">Which app?</p><div class="chips" role="group" aria-labelledby="l-app" id="c-app"></div></div>
            <div style="max-width:300px"><label class="label" for="bg" style="display:block">Try it on your own video</label>
              <input id="bg" type="file" accept="image/*"><p class="private" style="margin-top:6px">Add a screenshot from your video.</p></div>
          </div>
        </section>
      </div>

      <section class="panel a-ck" aria-labelledby="v-h" aria-live="polite">
        <h2 id="v-h" style="margin:0 0 12px;font-size:22px">Why</h2>
        <ul class="verdicts" id="verdicts"></ul>
      </section>

      <section class="panel a-sc" aria-labelledby="k-h">
        <h2 id="k-h" style="margin:0 0 4px;font-size:22px">Your caption, split up</h2>
        <p class="private" id="k-sub" style="margin-bottom:12px"></p>
        <div class="cards" id="cards"></div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:16px">
          <button type="button" class="btn" id="png">Save this caption as an image</button>
          <button type="button" class="btn ghost" id="pngall">Save all of them</button>
          <button type="button" class="btn ghost" id="copy">Copy the text</button>
        </div>
        <p class="private" style="margin-top:10px">This picture is see-through except for your words. Lay it over your video in CapCut or the Instagram editor and the words land right where you see them here.</p>
      </section>

    <div class="stage"><div class="stage-in">
      <div class="phone"><canvas id="cv" width="1080" height="1920" role="img" aria-label="Preview of the caption on a phone screen"></canvas></div>
      <div class="legend"><span><i></i>Covered by the app's buttons and text (approximate)</span></div>    </div></div>
  </div>
"""

SCRIPT = r"""
(function(){
var W=1080,H=1920,MARGIN=96,PADX=34,PADY=22,LH=1.2;
var SIZES={s:['Small',46],m:['Medium',54],l:['Large',64]};
var POS={top:['Top',0.30],mid:['Middle',0.50],low:['Bottom',0.66]};
var BOX={dark:['Dark box'],light:['Light box'],none:['No box']};
/* Approximate covered areas at 1080 x 1920. Apps move these now and then. */
var APPS={
 reels:{label:'Instagram Reels',z:[[0,0,1080,210],[0,1500,1080,420],[930,860,150,640]]},
 tiktok:{label:'TikTok',z:[[0,0,1080,190],[0,1460,1080,460],[920,780,160,720]]},
 shorts:{label:'YouTube Shorts',z:[[0,0,1080,180],[0,1540,1080,380],[930,900,150,620]]},
 none:{label:'No app',z:[]}
};
var st={size:'m',pos:'low',box:'dark',app:'reels',card:0};
var cv=document.getElementById('cv'),ctx=cv.getContext('2d'),bgImg=null,cards=[];

function font(){return '700 '+SIZES[st.size][1]+"px 'Instrument Sans', 'Helvetica Neue', Arial, sans-serif"}
/* T-50 H-35: every width is measured once per font and kept, and a line is first sized from its words'
   widths, so a long caption redraws quickly. A line is measured whole only when it sits near the limit.
   The kept widths are dropped when the web font finishes loading. */
var MEMO={};
function measure(t){var f=font(),k=f+'|'+t;if(!(k in MEMO)){if(MEMO.n>20000)MEMO={};MEMO.n=(MEMO.n||0)+1;ctx.font=f;MEMO[k]=ctx.measureText(t).width}return MEMO[k]}
function maxW(){var m=W-2*MARGIN-2*PADX;APPS[st.app].z.forEach(function(z){if(z[0]>W/2&&z[1]>200&&z[1]+z[3]<H-200)m=Math.min(m,2*(z[0]-W/2)-2*PADX-20)});return m}
var MAXW=0;
function wrap(words,width){
  var lines=[],cur=[],cw=0,sp=measure(' ');
  for(var i=0;i<words.length;i++){
    var ww=measure(words[i]),est=cur.length?cw+sp+ww:ww,fit;
    if(!cur.length)fit=true;
    else if(est<width-6)fit=true;
    else if(est>width+6)fit=false;
    else fit=measure(cur.join(' ')+' '+words[i])<=width;
    if(fit){cur.push(words[i]);cw=est}else{lines.push(cur.join(' '));cur=[words[i]];cw=ww}
  }
  if(cur.length)lines.push(cur.join(' '));return lines;
}
/* Same number of lines as a plain wrap, but every line as even as it can be. */
var BAL={};
function balanced(text){
  var key=st.size+'|'+st.app+'|'+text;if(BAL[key])return BAL[key];
  return (BAL[key]=balanced0(text));
}
function balanced0(text){
  var words=text.trim().split(/\s+/).filter(Boolean);if(!words.length)return [];MAXW=maxW();
  var base=wrap(words,MAXW),n=base.length,lo=0,hi=MAXW;
  if(n===1)return base;
  for(var k=0;k<24;k++){var mid=(lo+hi)/2;if(wrap(words,mid).length<=n)hi=mid;else lo=mid}
  var out=wrap(words,hi);
  return out.length<=n?out:base;
}
var FN=/^(and|but|so|or|because|when|while|then|at|in|on|with|for|to|from|until|before|after|if|which|who|where)$/i;
var GLUE=/^(of|the|a|an|to|my|your|our|their|this|that|at|in|on|for|and|with)$/i;
function breakCost(words,j){
  var prev=words[j-1]||'';
  if(/[.!?]["')]*$/.test(prev))return 0;
  if(/[,;:]["')]*$/.test(prev))return 2;
  if(GLUE.test(prev.replace(/[^A-Za-z]/g,'')))return 30;
  if(FN.test(words[j].replace(/[^A-Za-z]/g,'')))return 5;
  return 12;
}
/* Few screens, natural breaks: sentence ends, then commas, then before joining words. Never after "of" or "the". */
function splitCards(text,maxLines){
  var words=text.replace(/\s+/g,' ').trim().split(' ').filter(Boolean),n=words.length,memo={};
  function fits(i,j){var k=i+':'+j;if(!(k in memo))memo[k]=balanced(words.slice(i,j).join(' ')).length<=maxLines;return memo[k]}
  var best=[{cards:0,cost:0,prev:-1}];
  for(var j=1;j<=n;j++){
    best[j]=null;
    for(var i=Math.max(0,j-40);i<j;i++){
      if(!best[i]||!fits(i,j))continue;
      var len=j-i,bl=balanced(words.slice(i,j).join(' ')),lone=bl.length>1&&bl[bl.length-1].split(' ').length===1;
      var inner=0;for(var q=i;q<j-1;q++)if(/[.!?]["')]*$/.test(words[q]))inner+=10;
      var c=best[i].cost+18+(i>0?breakCost(words,i):0)+(len<3?6:0)+(lone?20:0)+inner;
      var cand={cards:best[i].cards+1,cost:c,prev:i};
      if(!best[j]||cand.cost<best[j].cost)best[j]=cand;
    }
    if(!best[j])best[j]={cards:best[j-1].cards+1,cost:best[j-1].cost+50,prev:j-1};
  }
  var out=[],j2=n;while(j2>0){var i2=best[j2].prev;out.unshift(words.slice(i2,j2).join(' '));j2=i2}
  return out.map(function(t){return {text:t,lines:balanced(t)}});
}
function readSecs(t){var w=t.split(/\s+/).filter(Boolean).length;return Math.max(1.5,Math.round(w/2.8*2)/2)}

function layout(lines){
  var fs=SIZES[st.size][1],lh=fs*LH,wmax=0;
  lines.forEach(function(l){wmax=Math.max(wmax,measure(l))});
  var bw=wmax+2*PADX,bh=lines.length*lh+2*PADY,cx=W/2,cy=H*POS[st.pos][1];
  return {x:cx-bw/2,y:cy-bh/2,w:bw,h:bh,lh:lh,fs:fs};
}
function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
function drawCaption(c,lines,L){
  if(st.box!=='none'){rr(L.x,L.y,L.w,L.h,30);c.fillStyle=st.box==='dark'?'rgba(14,27,23,0.86)':'rgba(251,248,241,0.94)';c.fill()}
  c.font=font();c.textAlign='center';c.textBaseline='middle';
  lines.forEach(function(l,i){
    var y=L.y+PADY+L.lh*(i+.5);
    if(st.box==='none'){c.lineWidth=10;c.strokeStyle='rgba(14,27,23,0.9)';c.lineJoin='round';c.strokeText(l,W/2,y)}
    c.fillStyle=st.box==='light'?'#16201C':'#FBF8F1';c.fillText(l,W/2,y);
  });
}
function hit(L,z){return !(L.x+L.w<=z[0]||L.x>=z[0]+z[2]||L.y+L.h<=z[1]||L.y>=z[1]+z[3])}
/* FIX-H1b: the covered parts named in words: "your caption" when it is one part, else "the first part of your
   caption" or "the first and third parts of your caption". */
var ORD=['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','thirteenth','fourteenth','fifteenth','sixteenth','seventeenth','eighteenth','nineteenth','twentieth'];
function ordinal(n){if(ORD[n-1])return ORD[n-1];var t=n%100,u=n%10;return n+(t>10&&t<14?'th':u===1?'st':u===2?'nd':u===3?'rd':'th')}
function coverName(hits,total){if(total<2)return 'your caption';
  var w=hits.slice().sort(function(a,b){return a-b}).map(ordinal);
  return 'the '+(w.length===1?w[0]+' part':w.slice(0,-1).join(', ')+' and '+w[w.length-1]+' parts')+' of your caption'}
var NOAPP='No app picked. Pick the one you post to and this checks whether its buttons cover your words.';   // T-98: said under the phone too, never "good to go"
/* The screens the app's buttons would cover with the caption at position p. */
function hitsAt(p){var save=st.pos,out=[];st.pos=p;
  cards.forEach(function(c,i){var Lc=layout(c.lines);APPS[st.app].z.forEach(function(z){if(hit(Lc,z)&&out.indexOf(i+1)<0)out.push(i+1)})});
  st.pos=save;return out}
function draw(){
  ctx.clearRect(0,0,W,H);
  if(bgImg){var s=Math.max(W/bgImg.width,H/bgImg.height),iw=bgImg.width*s,ih=bgImg.height*s;ctx.drawImage(bgImg,(W-iw)/2,(H-ih)/2,iw,ih)}
  else{var g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#7C8B7A');g.addColorStop(.55,'#4B5A50');g.addColorStop(1,'#2A332E');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    ctx.fillStyle='rgba(255,255,255,.08)';for(var i=0;i<6;i++){ctx.beginPath();ctx.arc(200+i*150,700+(i%2)*260,120,0,7);ctx.fill()}}
  APPS[st.app].z.forEach(function(z){ctx.fillStyle='rgba(232,89,43,0.30)';ctx.fillRect(z[0],z[1],z[2],z[3]);ctx.setLineDash([16,12]);ctx.strokeStyle='#E8592B';ctx.lineWidth=4;ctx.strokeRect(z[0]+2,z[1]+2,z[2]-4,z[3]-4);ctx.setLineDash([])});
  var c=cards[st.card];if(!c)return null;
  var L=layout(c.lines);drawCaption(ctx,c.lines,L);return L;
}
function chips(id,map,key){document.getElementById(id).innerHTML=Object.keys(map).map(function(k){return '<button type="button" class="chip" data-k="'+key+'" data-v="'+k+'" aria-pressed="'+(st[key]===k)+'">'+(map[k].label||map[k][0])+'</button>'}).join('')}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function render(){
  chips('c-size',SIZES,'size');chips('c-pos',POS,'pos');chips('c-box',BOX,'box');chips('c-app',APPS,'app');
  var text=document.getElementById('cap').value.trim();
  MAXW=maxW();BAL={};
  /* T-84 FIX-SITE-1 F10: a line break the visitor typed is kept: each typed line starts a new part. */
  cards=text?[].concat.apply([],text.split(/\s*\n\s*/).filter(Boolean).map(function(t){return splitCards(t,2)})):[];
  if(st.card>=cards.length)st.card=0;
  var rawS=document.getElementById('secs').value.trim(),secs=parseFloat(rawS)||0,badLen=rawS!==''&&!(secs>=1&&secs<=60);   /* T-48 E5 */
  if(badLen)secs=0;
  var noLen=!badLen&&!secs;   /* T-50 H-40: no clip length, so the timing can't be checked */
  var need=cards.reduce(function(a,c){return a+readSecs(c.text)},0);
  var sub=document.getElementById('k-sub');sub.hidden=cards.length<2;sub.textContent=cards.length>1?('Two lines fit on a phone, so this caption shows in '+cards.length+' parts. Tap one to see it.'):'';
  document.getElementById('cards').style.setProperty('--k',String(SIZES[st.size][1]/MAXW));
  document.getElementById('cards').innerHTML=cards.map(function(c,i){return '<button type="button" class="cardline" data-card="'+i+'" aria-pressed="'+(i===st.card)+'"><span class="n">'+(i+1)+'</span><span class="t"><span>'+esc(c.lines.join('\n'))+'</span></span><span class="s">'+readSecs(c.text)+' s</span></button>'}).join('');
  var L=draw(),v=[],hits=[],fix='',big=false;
  if(!cards.length){v.push(['warn','Type a caption to check it.'])}
  else{
    var orphan=cards.some(function(c){var l=c.lines;return l.length>1&&l[l.length-1].split(' ').length===1});
    v.push(orphan?['warn','One screen ends on a single word. Add or trim a word in that sentence.']:['ok','No line is stranded on its own. Lines are balanced to even widths'+(st.app==='none'||hitsAt(st.pos).length?'':' and kept clear of the app\'s side buttons')+'.']);
    hits=hitsAt(st.pos);
    /* T-50 H-45: the advice names a place that clears the buttons, checked with these same lines. */
    var big=cards.some(function(c){return c.lines.some(function(l){return measure(l)>MAXW+1})});
    if(hits.length){var to=['mid','top','low'].filter(function(p){return p!==st.pos&&!hitsAt(p).length})[0];
      fix=to?'Move it to the '+{mid:'middle',top:'top',low:'bottom'}[to]+'.':big?'Shorten the long word.':'Use a smaller size.'}
    if(st.app==='none')v.push(['warn',NOAPP]);
    else v.push(hits.length?['bad','On '+APPS[st.app].label+', the app\'s own text or buttons cover '+coverName(hits,cards.length)+'. '+fix]:['ok','Clear of the buttons and caption area on '+APPS[st.app].label+'.']);
    if(badLen)v.push(['warn','A clip here runs 1 to 60 seconds. Type a length in that range to check the timing.']);
    if(noLen)v.push(['warn','Type how long your clip runs to check the timing.']);
    /* T-50 H-43: "time to spare" only when there is some */
    if(secs){v.push(need>secs?['bad','Reading all of it takes about '+need+' seconds and the clip is '+secs+'. Cut words or hold the clip longer, or people scroll before they finish.']:need===secs?['ok','About '+need+' seconds to read, and the clip runs '+secs+'. That just fits.']:['ok','About '+need+' seconds to read, and the clip runs '+secs+'. Time to spare.'])}
    /* T-50 H-44: "pick a smaller size" only when a smaller size would fit the word */
    if(big){var wide=Math.max.apply(null,cards.map(function(c){return Math.max.apply(null,c.text.split(' ').map(measure))})),k=SIZES.s[1]/SIZES[st.size][1];
      v.push(['bad',st.size!=='s'&&wide*k<=MAXW+1?'One word is too wide for the screen at this size. Pick a smaller size.':'One word is too wide for the screen, even at Small. Shorten it.'])}
    if(st.size==='s')v.push(['warn','Small text reads fine on a big phone and poorly on a small one. Medium is the safer bet.']);
  }
  document.getElementById('verdicts').innerHTML=v.map(function(x){return '<li><span class="dot '+x[0]+'" aria-hidden="true"></span><span>'+x[1]+'</span></li>'}).join('');
  /* The one line under the phone (T-18): covered first, then too long, then good to go. */
  /* T-50 H-40, H-41: "good to go" only when every check above passed */
  var one=!cards.length?['warn','Type a caption to check it.']:(st.app!=='none'&&hits.length)?['bad','The app\'s buttons cover part of it. '+fix]:big?['bad','One word is too wide for the screen.']:(badLen||noLen)?['warn','Type a clip length from 1 to 60 seconds.']:(secs&&need>secs)?['bad','Too long for this clip. People need about '+need+' seconds and your clip is '+secs+'.']:st.app==='none'?['warn',NOAPP]:['ok','Good to go. It fits, and people can read it in time.'];
  document.getElementById('v-dot').className='dot '+one[0];
  var vt=document.getElementById('v-text');if(vt.textContent!==one[1])vt.textContent=one[1];
}
function pngFor(i,cb){
  var c=document.createElement('canvas');c.width=W;c.height=H;var x=c.getContext('2d');
  var save=ctx;ctx=x;var L=layout(cards[i].lines);drawCaption(x,cards[i].lines,L);ctx=save;
  c.toBlob(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='caption-'+(i+1)+'.png';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);cb&&cb()},'image/png');
}
/* T-84 FIX-SITE-1 F10: render() draws the chips and parts again, so keyboard focus goes back to the one just pressed. */
function refocus(sel){var el=document.querySelector(sel);if(el)el.focus()}
document.addEventListener('click',function(e){
  var b=e.target.closest('.chip[data-k]');if(b){var bk=b.dataset.k,bv=b.dataset.v;st[bk]=bv;render();refocus('.chip[data-k="'+bk+'"][data-v="'+bv+'"]');return}
  var k=e.target.closest('[data-card]');if(k){var kc=k.dataset.card;st.card=+kc;render();refocus('[data-card="'+kc+'"]');return}
});
document.getElementById('cap').addEventListener('input',function(){clearTimeout(render.t);render.t=setTimeout(render,120)});
document.getElementById('secs').addEventListener('input',render);
document.getElementById('secs').addEventListener('change',function(e){var x=parseFloat(e.target.value);if(!isNaN(x)){var c=Math.min(60,Math.max(1,x));if(c!==x)e.target.value=c}render()});
document.getElementById('bg').addEventListener('change',function(e){var f=e.target.files[0];if(!f)return;var img=new Image();img.onload=function(){bgImg=img;render()};img.src=URL.createObjectURL(f)});
document.getElementById('png').addEventListener('click',function(){if(cards.length)pngFor(st.card)});
document.getElementById('pngall').addEventListener('click',function(){var i=0;(function next(){if(i<cards.length)pngFor(i++,function(){setTimeout(next,350)})})()});
document.getElementById('copy').addEventListener('click',function(){if(!cards.length){djToast('Type a caption first.');return}djCopy(cards.map(function(c){return c.lines.join('\n')}).join('\n\n'),'Captions')});   /* T-50 H-42 */
render();
/* T-84 FIX-SITE-1 F3: Back and Forward put the fields back after the first render, so draw again from them. */
window.addEventListener('pageshow',render);
window.addEventListener('load',function(){setTimeout(render,0)});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){MEMO={};render()});
})();
"""

write(sys.argv[1], "captions.html",
      title="Caption Fitter",
      description="A free check for reel captions: balanced line breaks, no stranded words, clear of each app's buttons, and a see-through PNG to drop on your video.",   # T-51 (Nov 29, 2026, Josef's pick): 160 characters or fewer
      kicker="Free tool",
      h1="Can people read the words on your video?",
      lede="Type the words that go on your video. See them on a phone, and find out if people can read them before they're gone.",
      css=CSS, body=BODY, script=SCRIPT, folds=True,
      cta_h="Rather hand it off?", cta_p="Captions are one step of the reels I make for local businesses. Start with a free 15-minute call.",
      cta_href="call.html", cta_btn="Free 15-minute call")
