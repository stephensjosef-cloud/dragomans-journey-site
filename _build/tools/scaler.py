from chrome import write
import re, sys

# T-25 F2: an amount never splits from itself or from its unit. A whole number, a
# fraction ("1 1/2", "1½", "1/2", "2.5") and the word after it ("cups", "tbsp", "g",
# "large eggs") sit in one no-wrap span. One rule, written twice: keep_amounts() here for
# the words in the page, and amtNw() in the script for every line render() writes, so new
# results are covered too. Only escaped text, never markup; the words and the math are
# untouched (amtNw() runs after esc(), on the finished strings).
AMOUNT = re.compile(r"(^|[\s(])((?:\d+\s+\d+/\d+|\d+\s*[¼-¾⅐-⅞]|\d+/\d+|\d*\.?\d+|[¼-¾⅐-⅞])(?:\s+(?:(?:large|small|medium|ripe)\s+)?[A-Za-z][A-Za-z.]*)?)")


def keep_amounts(text):
    return AMOUNT.sub(lambda m: m.group(1) + ('<span style="white-space: nowrap">' + m.group(2) + '</span>' if re.search(r"\s", m.group(2)) else m.group(2)), text)

CSS = r"""
.lay{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:28px;align-items:start}
@media (max-width:900px){.lay{grid-template-columns:minmax(0,1fr)}}
.who{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:16px;align-items:end}
.who label{display:flex;flex-direction:column;gap:6px}
.who span{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#6B716A}
.factor{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 18px}
.factor .n{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;font-size:clamp(48px,6vw,72px);line-height:.9;color:#C2461B}
.warn{background:#F9EEDA;border-left:4px solid #D9A520;padding:12px 14px;font-size:16px;margin:14px 0 0}
table{width:100%;border-collapse:collapse;font-size:16px}
th{text-align:left;font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#6B716A;font-weight:500;padding:0 8px 8px 0;border-bottom:1.5px solid #16201C}
td{padding:10px 8px 10px 0;border-bottom:1px solid #DDD5C3;vertical-align:top}
td.amt{font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}
td.note{font-size:14px;color:#5A635D}
td.note b{color:#A93F17;font-weight:600}
.was{display:block;font-size:12.5px;color:#6F736D;font-weight:400}
@media (max-width:560px){td.note{display:block;padding-top:0;border-bottom:0}tr{display:block;border-bottom:1px solid #DDD5C3;padding:6px 0}td{display:inline-block;border:0;padding:4px 8px 4px 0}td.amt{min-width:7.5em}thead tr{position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}tbody tr{display:flex;flex-wrap:wrap;align-items:baseline}td.amt{flex:none}td.amt+td{flex:1 1 0;min-width:0}td.note{flex:1 0 100%}}
@media print{.noprint{display:none!important}body{background:#fff}.lay{display:block}.panel{border:0;padding:0}}
"""

BODY = r"""
  <noscript><p style="margin:0;font-size:17px;color:#3B4540">This tool needs JavaScript to run.</p></noscript>
  <div class="lay">
    <section class="panel noprint" aria-labelledby="r-h">
      <h2 id="r-h" class="label">Paste the ingredients</h2>
      <label for="rec" style="position:absolute;left:-9999px">Ingredients, one per line</label>
      <textarea id="rec" style="min-height:260px">2 cups flour
1/3 cup sugar
1 tbsp baking powder
1/2 tsp salt
1/2 cup cold butter
2/3 cup cream
1 large egg
1 cup blueberries</textarea>
      <p class="private" style="margin-top:8px">{HINT}</p>
      <div class="who">
        <label><span>Recipe serves</span><input id="serves" type="number" min="1" step="1" value="8"></label>
        <label><span>Full portions</span><input id="adults" type="number" min="0" step="1" value="16"></label>
        <label><span>Half portions</span><input id="kids" type="number" min="0" step="1" value="16"></label>
      </div>
      <p class="private" style="margin-top:8px">A half portion is a tasting plate or a side. Set full portions to the whole group if everyone gets a full plate.</p>
    </section>

    <section class="panel" aria-labelledby="o-h" aria-live="polite">
      <div class="factor"><span class="n" id="fac"></span><span id="facl" style="font-size:18px;font-weight:600"></span></div>
      <div id="warn"></div>
      <div class="noprint" id="batchrow" style="margin-top:14px" hidden><div class="chips" role="group" aria-label="Show amounts for"><button type="button" class="chip" data-b="all" aria-pressed="true">The whole amount</button><button type="button" class="chip" data-b="one" aria-pressed="false">One batch</button></div></div>
      <h2 id="o-h" style="margin:20px 0 10px;font-size:22px">What to measure</h2>
      <table><thead><tr><th scope="col">Amount</th><th scope="col">Ingredient</th><th scope="col">Good to know</th></tr></thead><tbody id="out"></tbody></table>
      <div class="noprint" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:18px">
        <button type="button" class="btn" id="copy">Copy the shopping list</button>
        <button type="button" class="btn ghost" id="print">Print it</button>
      </div>
      <p class="private" style="margin-top:10px">This scales amounts. It does not check allergens: the person who knows your guests does that.</p>
    </section>
  </div>
"""
BODY = BODY.replace("{HINT}", keep_amounts("One ingredient per line, any format: 1 1/2 cups, 1½ cups, 3 Tbsp, 200 g, 2 large eggs."))

SCRIPT = r"""
(function(){
function amtNw(h){return String(h).replace(/(^|[\s(])((?:[\d,]+\s+\d+\/\d+|\d+\s*[¼-¾⅐-⅞]|\d+\/\d+|[\d,]*\.?\d+|[¼-¾⅐-⅞])(?:\s+(?:(?:large|small|medium|ripe)\s+)?[A-Za-z][A-Za-z.]*)?)/g,function(m,a,b){return /\s/.test(b)?a+'<span style="white-space: nowrap">'+b+'</span>':m})}
var UF={'½':.5,'⅓':1/3,'⅔':2/3,'¼':.25,'¾':.75,'⅕':.2,'⅖':.4,'⅗':.6,'⅘':.8,'⅙':1/6,'⅚':5/6,'⅛':.125,'⅜':.375,'⅝':.625,'⅞':.875};
var UNITS=[
 [/^(cups?|c\.?)$/i,'vol',48],[/^(tablespoons?|tbsps?\.?|tbs\.?|T)$/,'vol',3],[/^(tablespoons?|tbsps?\.?|tbs\.?)$/i,'vol',3],
 [/^(teaspoons?|tsps?\.?|t)$/,'vol',1],[/^(teaspoons?|tsps?\.?)$/i,'vol',1],[/^(fl\.? ?oz\.?|fluid ounces?)$/i,'vol',6],
 [/^(ml|milliliters?|millilitres?)$/i,'ml',1],[/^(l|liters?|litres?)$/i,'ml',1000],
 [/^(oz\.?|ounces?)$/i,'wt',1],[/^(lbs?\.?|pounds?)$/i,'wt',16],[/^(g|grams?)$/i,'g',1],[/^(kg|kilograms?)$/i,'g',1000],
 [/^(pinch(es)?|dash(es)?)$/i,'pinch',1],
 [/^(cloves?|cans?|sticks?|slices?|bunch(es)?|heads?|packages?|pkgs?\.?|packets?|jars?|bags?|sprigs?|stalks?|pieces?|drops?)$/i,'count',1],
 // T-50 H-06: a unit it can't convert keeps its own name and scales as a number ("1 1/2 pints").
 [/^(pints?|pts?\.?|quarts?|qts?\.?|gallons?|gals?\.?|handfuls?|scoops?|splash(es)?|knobs?|drizzles?)$/i,'keep',1]
];
var GRAMS={'flour':120,'sugar':200,'brown sugar':213,'powdered sugar':120,'rice':185,'oats':90,'rolled oats':90,'cocoa':85,'butter':227};
// T-50 H-09, H-10: a weight or a stick count only for the thing itself, not for a word that contains it
// ("buttermilk", "peanut butter", "Rice Krispies", "cauliflower").
var NOT_AFTER='krispies|cereal|noodles?|paper|vinegar|wine|milk|cakes?|crackers?|beans?|snap|peas|cookies?|squash|lettuce|cream|scotch|nuts?|pudding|syrup|substitute';
function isButter(name){return /^\s*(?:(?:unsalted|salted|cold|chilled|softened|soft|melted|browned|vegan|sweet|cultured|european|plain|good|real|cubed|diced|room[- ]temperature)\s+)*butter\b(?![a-z])(?!\s+(?:krispies|cereal|beans?|lettuce|milk|nuts?|scotch|cream|squash|cups?|cookies?)\b)/i.test(name.replace(/\([^)]*\)/g,''))}
var st={batch:'all'};
function num(s){
  s=s.trim();var m;
  if(/^\d{1,3}(?:,\d{3})+(?:\.\d+)?$/.test(s))return +s.replace(/,/g,'');   // T-50 H-06: "1,000"
  if((m=s.match(/^(\d+)\s*([¼-¾⅐-⅞])/)))return +m[1]+UF[m[2]];
  if(UF[s[0]]!=null&&s.length===1)return UF[s[0]];
  if((m=s.match(/^(\d+)\s+(\d+)\/(\d+)$/)))return +m[1]+m[2]/m[3];
  if((m=s.match(/^(\d+)\/(\d+)$/)))return m[1]/m[2];
  if((m=s.match(/^\d*\.?\d+$/)))return +s;
  return null;
}
// T-50 H-06, H-07, H-08: a thousands comma ("1,000"), a range ending in a mixed number ("1-1½") and an
// "or" range ("1 or 2") all read as amounts.
var QTY=/^((?:\d{1,3}(?:,\d{3})+(?:\.\d+)?)|(?:\d+\s+\d+\/\d+)|(?:\d+\s*[¼-¾⅐-⅞])|(?:\d+\/\d+)|(?:\d*\.?\d+)|[¼-¾⅐-⅞])(?:\s*(?:-|to|–|or)\s*((?:\d{1,3}(?:,\d{3})+(?:\.\d+)?)|(?:\d+\s+\d+\/\d+)|(?:\d+\s*[¼-¾⅐-⅞])|(?:\d+\/\d+)|(?:\d*\.?\d+)|[¼-¾⅐-⅞]))?\s*/;
// T-50 H-48: an amount written as a word ("One onion", "an egg", "a dozen eggs", "half a cup"). "a little",
// "a few" and the like stay amounts it can't scale.
var WORDN={a:1,an:1,one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,eleven:11,twelve:12};
var WQTY=/^(half\s+a\s+dozen|half\s+an?|an?\s+dozen|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+(?=[A-Za-z])/i;
var VAGUE=/^(little|bit|few|touch|squeeze|sprinkle|dollop|smidge|smidgen|lot|lots|tad|hint|dusting|couple|good|generous|large\s+handful|big)\b/i;
var MODS=/^(heaping|heaped|level|scant|rounded|generous)\s+/i;
function wordQty(w){w=w.toLowerCase().replace(/\s+/g,' ');if(w==='half a dozen')return 6;if(/dozen$/.test(w))return 12;if(/^half/.test(w))return .5;return WORDN[w]}
function parse(line){
  var raw=line.trim();if(!raw)return null;
  var m=raw.match(QTY);
  // T-46 3k (Nov 23, 2026): a number after "of" scales too ("juice of 1 lemon").
  var om=m?null:raw.match(/^([A-Za-z][A-Za-z ]*?\bof\s+)((?:\d+\s+\d+\/\d+)|(?:\d+\/\d+)|(?:\d*\.?\d+)|[¼-¾⅐-⅞])\s+(\S.*)$/i);
  if(om&&num(om[2])!=null)return {raw:raw,q:num(om[2]),q2:null,kind:'of',mult:1,unit:'',lead:om[1],name:om[3]};
  if(!m){
    var pm=raw.match(/^(a\s+)?(pinch|dash)\b\s*(of\s+)?(.*)$/i);
    if(pm)return {raw:raw,q:1,kind:'pinch',mult:1,name:pm[4]||'',unit:pm[2].toLowerCase(),wasText:'a '+pm[2].toLowerCase()};
    var wq=raw.match(WQTY);
    if(wq&&!(/^an?$/i.test(wq[1])&&VAGUE.test(raw.slice(wq[0].length))))return unitPart(raw,wordQty(wq[1]),null,raw.slice(wq[0].length));
    return {raw:raw,q:null,name:raw};
  }
  return unitPart(raw,num(m[1]),m[2]?num(m[2]):null,raw.slice(m[0].length));
}
function unitPart(raw,q,q2,rest){
  var wm=rest.match(/^([A-Za-z.]+(?:\s?oz\.?)?)\s*(.*)$/),kind='each',mult=1,unit='',name=rest;
  // T-50 H-06: "2 heaping tbsp" keeps its spoon and its word, since a heaping spoon is its own measure.
  var mod=rest.match(MODS);
  if(mod){var mw=rest.slice(mod[0].length).match(/^([A-Za-z.]+)\s*(.*)$/);
    if(mw&&UNITS.some(function(u){return u[1]!=='each'&&u[0].test(mw[1])}))return {raw:raw,q:q,q2:q2,kind:'keep',mult:1,unit:mod[1]+' '+mw[1],name:mw[2].replace(/^of\s+/i,'')}}
  if(wm){
    var first=wm[1];
    for(var i=0;i<UNITS.length;i++){if(UNITS[i][0].test(first)){kind=UNITS[i][1];mult=UNITS[i][2];unit=first;name=wm[2];break}}
    if(kind==='each'&&/^fl$/i.test(first)){var w2=rest.match(/^fl\.?\s?oz\.?\s*(.*)$/i);if(w2){kind='vol';mult=6;unit='fl oz';name=w2[1]}}
  }
  name=name.replace(/^of\s+/i,'');
  return {raw:raw,q:q,q2:q2,kind:kind,mult:mult,unit:unit,name:name};
}
// T-98: a big number is printed with its commas.
function big(n){return n.toLocaleString('en-US')}
function frac(x,den){
  var w=Math.floor(x+1e-9),f=x-w,n=Math.round(f*den);
  if(n===den){w++;n=0}
  var g=function(a,b){return b?g(b,a%b):a},d=den;if(n){var k=g(n,d);n/=k;d/=k}
  return (w?big(w):'')+(w&&n?' ':'')+(n?n+'/'+d:'')||'0';
}
function volText(tsp){
  if(tsp<=0)return '0';
  if(tsp<3){var t=tsp<1?Math.max(.125,Math.round(tsp*8)/8):Math.round(tsp*4)/4;return frac(t,8)+' tsp'}
  if(tsp<12||(tsp<24&&Math.abs(tsp/12-Math.round(tsp/12))>.05&&Math.abs(tsp/16-Math.round(tsp/16))>.05)){var tb=Math.floor(tsp/3*2+1e-9)/2,r=Math.round((tsp-tb*3)*4)/4;if(r>=3){tb+=1;r=0}return frac(tb,2)+' tbsp'+(r>=.25?' + '+frac(r,4)+' tsp':'')}
  var thirds=tsp/16,quarters=tsp/12;
  if(Math.abs(thirds-Math.round(thirds))<.08&&Math.round(thirds)%3!==0)return frac(Math.round(thirds)/3,3)+' cup'+(thirds>3.01?'s':'');
  var qc=Math.floor(quarters+1e-9),rem=tsp-qc*12,rt=Math.round(rem/3*2)/2;
  if(rt>=4){qc++;rt=0}
  var cups=qc/4;
  return (cups?frac(cups,4)+' cup'+(cups>1?'s':''):'')+(rt?(cups?' + ':'')+frac(rt,2)+' tbsp':'');
}
// T-50 H-05: a small amount keeps a size you can measure: sixteenths of an ounce, one decimal for ml and g under 10.
function small(x){return Math.max(.1,Math.round(x*10)/10)}
// T-98: finer steps where a coarse one was up to a third off ("1 1/4 oz" read as "1.5 oz"): sixteenths of an ounce
// under a quarter, eighths under one, quarters under four, halves under a pound, then eighths of a pound up to four.
function wtText(oz){if(oz<=0)return '0 oz';var r=function(x,d){return frac(Math.round(x*d)/d,d)};
  return oz>=15.75?r(oz/16,oz<64?8:4)+' lb':(oz<.25?frac(Math.max(1,Math.round(oz*16))/16,16):r(oz,oz<1?8:oz<4?4:2))+' oz'}
function gText(g){if(g<=0)return '0 g';return g>=997.5?big(Math.round(g/100)/10)+' kg':(g<10?small(g):g<50?Math.round(g):Math.round(g/5)*5)+' g'}
function mlText(ml){if(ml<=0)return '0 ml';return ml>=997.5?big(Math.round(ml/100)/10)+' L':(ml<10?small(ml):ml<50?Math.round(ml):Math.round(ml/5)*5)+' ml'}
function gramsFor(name){var n=name.toLowerCase(),best=null;Object.keys(GRAMS).forEach(function(k){
  var ok=k==='butter'?isButter(n):new RegExp('(^|[^a-z])'+k+'(?![a-z])(?!\\s+(?:'+NOT_AFTER+')\\b)').test(n);
  if(ok&&(!best||k.length>best.length))best=k});return best?GRAMS[best]:null}
// T-50 H-50: a unit word agrees with its number ("6 pinches", "1 bunch"); an abbreviation stays as written.
var ABBR=/^(tbsps?|tsps?|tbs|T|t|c|oz|lbs?|ml|l|g|kg|qts?|pts?|gals?|pkgs?|fl)$/i;
function unitAgree(u,n){
  var m=String(u).match(/^(.*?)([A-Za-z]+)(\.?)$/);if(!m)return u;
  var w=m[2];
  if(m[3]||ABBR.test(w)){if(n<=1&&/^(tbsps|tsps|lbs|qts|pts|gals|pkgs)$/i.test(w))w=w.slice(0,-1);return m[1]+w+m[3]}
  return m[1]+(n>1?(isPlural(w)?w:toPlural(w)):(isPlural(w)?toSingle(w):w));
}
function qText(x){if(x<=0)return '0';return x<.25?frac(Math.max(1,Math.round(x*8))/8,8):frac(Math.round(x*4)/4,4)}
// T-46 3k: a count word agrees with its number ("2 large eggs", "1 ripe banana"). The word is the last one
// before a comma, a bracket or a joining word ("eggs, beaten", "eggs at room temperature").
var IRR={leaf:'leaves',loaf:'loaves',knife:'knives',half:'halves',potato:'potatoes',tomato:'tomatoes'};
function isPlural(w){var l=w.toLowerCase();return Object.keys(IRR).some(function(k){return IRR[k]===l})||/ies$|(ss|x|z|ch|sh)es$|[^s]s$/i.test(w)}
function toPlural(w){var l=w.toLowerCase();if(IRR[l])return IRR[l];if(/[^aeiou]y$/i.test(w))return w.slice(0,-1)+'ies';if(/(s|x|z|ch|sh)$/i.test(w))return w+'es';return w+'s'}
function toSingle(w){var l=w.toLowerCase();for(var k in IRR)if(IRR[k]===l)return k;if(/ies$/i.test(w))return w.slice(0,-3)+'y';if(/(ss|x|z|ch|sh)es$/i.test(w))return w.slice(0,-2);if(/[^s]s$/i.test(w))return w.slice(0,-1);return w}
// T-84 FIX-SITE-1 F5: the count word takes the number. A size in brackets in front is skipped ("1 (15 oz) can
// tomatoes"); a container word in front is the count word ("3 sheets puff pastry", "8 cans tomatoes"); a word that
// takes no s is left alone ("6 crostini", "3 zucchini").
var COUNTW=/^(?:sheets?|cans?|jars?|bags?|box(?:es)?|bottles?|packages?|packets?|pkgs?|loaf|loaves|slices?|pieces?|heads?|bunch(?:es)?|sticks?|cloves?|sprigs?|stalks?|rolls?|tubs?|cartons?|blocks?|bars?|fillets?|strips?|ears?|containers?|tins?|baskets?|wheels?|racks?)$/i;
var NOS=/(?:i|us|is)$|^(?:fish|sheep|deer|shrimp|squid|salmon|tuna|trout|cod|moose|bison|tofu)$/i;
var EGG1=/^(?:(?:extra[- ]large|large|medium|small|jumbo|whole|fresh|free[- ]range|organic|brown|white|cold|room[- ]temperature)\s+)*eggs?\b/i;
function form(w,n){if(NOS.test(w))return w;var pl=isPlural(w);return n===1?(pl?toSingle(w):w):(pl?w:toPlural(w))}
function agree(name,n){
  var lm=name.match(/^\s*\([^)]*\)\s*/),lead=lm?lm[0]:'',body=name.slice(lead.length);
  var cm=body.match(/^([A-Za-z]+)(\s+\S.*)$/);
  if(cm&&COUNTW.test(cm[1]))return lead+form(cm[1],n)+cm[2];
  var cut=body.search(/[,(]|\s(?:at|for|from|in|to|with|or|and|plus)\s/i),head=cut<0?body:body.slice(0,cut),tail=cut<0?'':body.slice(cut);
  var m=head.match(/^(.*?)([A-Za-z]+)(\s*)$/);if(!m)return name;
  return lead+m[1]+form(m[2],n)+m[3]+tail;
}
function scaleLine(p,f){
  if(!p)return null;
  if(p.kind==='of'){var oq=p.q*f,on=Math.ceil(oq-1e-9);return {amt:p.lead+big(on)+' '+agree(p.name,on),name:'',note:Math.abs(oq-on)>.01?'Rounded up from '+big(Math.round(oq*10)/10)+'.':'',was:p.raw}}
  // T-50 H-48: "Season to taste" only for a seasoning; any other line with no amount just says so.
  if(p.q==null)return {amt:'',name:p.name,note:'No amount to scale.'+(/\b(salt|pepper|spices?|seasoning|herbs?|to taste|garnish|paprika|cumin|chili|oregano|thyme|basil|parsley|cilantro|nutmeg|cinnamon|vanilla|zest)\b/i.test(p.name)?' Season to taste.':'')};
  var q=p.q*f,q2=p.q2!=null?p.q2*f:null,note='',was=p.raw.slice(0,p.raw.length-p.name.length).trim();
  if(p.kind==='vol'){
    var t=q*p.mult,a=volText(t);
    if(q2!=null)a=volText(t)+' to '+volText(q2*p.mult);
    var gpc=gramsFor(p.name);
    if(gpc&&t>=48)note='About '+gText(t/48*gpc)+' if you weigh it.';
    // T-84 FIX-SITE-1 F6: a range gets its weight for both ends ("About 0.2 to 0.4 kg if you weigh it.").
    if(gpc&&t>=48&&q2!=null){var w1=gText(t/48*gpc),w2=gText(q2*p.mult/48*gpc),u1=w1.replace(/^[\d.,]+ /,''),u2=w2.replace(/^[\d.,]+ /,'');
      note='About '+(u1===u2?w1.slice(0,-u1.length-1):w1)+' to '+w2+' if you weigh it.'}
    if(isButter(p.name)&&t>=24){var sk=Math.round(t/24*4)/4;note='About '+frac(sk,4)+' stick'+(sk>1?'s':'')+'.'}
    return {amt:a,name:p.name,note:note,was:was};
  }
  if(p.kind==='wt')return {amt:wtText(q*p.mult)+(q2!=null?' to '+wtText(q2*p.mult):''),name:p.name,note:'',was:was};
  if(p.kind==='g')return {amt:gText(q*p.mult)+(q2!=null?' to '+gText(q2*p.mult):''),name:p.name,note:'',was:was};
  if(p.kind==='ml')return {amt:mlText(q*p.mult)+(q2!=null?' to '+mlText(q2*p.mult):''),name:p.name,note:'',was:was};
  if(p.kind==='pinch'){was=p.wasText||was;var pn=Math.max(1,Math.round(q));return {amt:pn>=8?frac(Math.round(pn/8*8)/8,8)+' tsp':pn+' '+unitAgree(p.unit,pn),name:p.name,note:pn>=8?'That many pinches is about '+frac(pn/8,8)+' tsp.':'',was:was}}
  if(p.kind==='keep'){var kt=qText(q),kt2=q2!=null?qText(q2):null,kn=q2!=null?q2:q;
    return {amt:kt+(kt2?' to '+kt2:'')+' '+unitAgree(p.unit,kn>1?2:kn),name:p.name,note:'',was:was}}
  var whole=Math.ceil(q-1e-9),u=p.unit||'';
  if(Math.abs(q-whole)>.01)note='Rounded up from '+big(Math.round(q*10)/10)+'.';
  // T-84 FIX-SITE-1 F4: the dozen note only for eggs counted one by one, not "15 dozen eggs".
  if(!u&&EGG1.test(p.name)&&whole>=6){var dz=Math.ceil(whole/12);note=(note?note+' ':'')+'Buy '+big(dz)+' dozen.'}
  var hi=q2!=null?Math.ceil(q2-1e-9):null,top=hi||whole;
  var label=(hi&&hi!==whole?big(whole)+' to '+big(hi):big(whole))+(u?' '+unitAgree(u,top):'');
  if(hi)note='';
  return {amt:label,name:u?p.name:agree(p.name,top),note:note,was:was};
}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var lastRows=[];
function render(){
  var sv=parseFloat(document.getElementById('serves').value);
  var A=Math.max(0,parseFloat(document.getElementById('adults').value)||0),K=Math.max(0,parseFloat(document.getElementById('kids').value)||0);
  // T-84 FIX-SITE-1 F6: no recipe size or no portions: nothing to scale, so nothing shows (it used to read as 1).
  if(!(sv>0)||!(A+K>0)){['fac','facl','warn','out'].forEach(function(id){document.getElementById(id).innerHTML=''});document.getElementById('batchrow').hidden=true;lastRows=[];return}
  var serves=Math.max(1,sv);
  var portions=Math.max(1,A+K/2),f=portions/serves,batches=f>3?Math.ceil(f/2.5):1;   // T-46 3k: at least one serving
  var showF=st.batch==='one'&&batches>1?f/batches:f;
  document.getElementById('fac').textContent='×'+big(Math.round(f*100)/100);
  document.getElementById('facl').innerHTML=amtNw(esc(big(Math.round(portions*10)/10)+(portions===1?' portion':' portions')+' from a recipe that serves '+serves+'.'));
  document.getElementById('warn').innerHTML=batches>1?'<p class="warn"><b>'+amtNw('Make it in '+big(batches)+' batches.')+'</b> Most pots, pans and mixers top out at two or three times a recipe. Past that, things cook unevenly and pans crowd. Switch to "One batch" for the amounts per round.</p>':'';
  document.getElementById('batchrow').hidden=batches<2;
  if(batches<2)st.batch='all';
  document.querySelectorAll('[data-b]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.b===st.batch))});
  var parsed=document.getElementById('rec').value.split(/\n/).map(parse).filter(Boolean);
  var rows=parsed.map(function(p){return scaleLine(p,showF)});
  // T-50 H-04: the shopping list is always what to buy for the whole amount, even while "One batch" is showing.
  lastRows=showF===f?rows:parsed.map(function(p){return scaleLine(p,f)});
  document.getElementById('out').innerHTML=rows.map(function(r){return '<tr><td class="amt">'+amtNw(esc(r.amt))+(r.was?'<span class="was">was '+amtNw(esc(r.was))+'</span>':'')+'</td><td>'+amtNw(esc(r.name))+'</td><td class="note">'+amtNw(esc(r.note||''))+'</td></tr>'}).join('')||'<tr><td colspan="3" class="note">Paste some ingredients to start.</td></tr>';
}
document.addEventListener('click',function(e){var b=e.target.closest('[data-b]');if(b){st.batch=b.dataset.b;render()}});
// T-84 FIX-SITE-1 F8: the results update as you type, and are read out once, about a second after the typing stops.
var live=document.querySelector('[aria-labelledby="o-h"]'),hush;
function typed(){live.setAttribute('aria-live','off');live.setAttribute('aria-busy','true');render();clearTimeout(hush);
  hush=setTimeout(function(){live.setAttribute('aria-busy','false');live.setAttribute('aria-live','polite');render()},1000)}
['rec','serves','adults','kids'].forEach(function(id){document.getElementById(id).addEventListener('input',typed)});
document.getElementById('copy').addEventListener('click',function(){if(!lastRows.length)return;djCopy(lastRows.map(function(r){return '[ ] '+((r.amt?r.amt+' ':'')+r.name).trim()+(r.note&&/Buy|stick|weigh/.test(r.note)?' ('+r.note.replace(/\.$/,'')+')':'')}).join('\n'),'Shopping list')});
document.getElementById('print').addEventListener('click',function(){window.print()});
render();
// T-84 FIX-SITE-1 F3: Back and Forward put the fields back after the first render, so draw again from the fields.
window.addEventListener('pageshow',render);
window.addEventListener('load',function(){setTimeout(render,0)});
})();
"""

write(sys.argv[1], "scaler.html",
      title="Recipe Scaler",
      description="A free recipe scaler for bakeries, caterers and events: paste any ingredient list, set full and half portions, and get amounts you can actually measure.",   # T-51 (Nov 29, 2026, Josef's pick): 160 characters or fewer. T-83 (Dec 18, 2026): aimed at bakeries and caterers
      kicker="Free tool",
      h1="Any recipe.<br>Any crowd.",
      lede="Paste a recipe and say how many you're serving. You get amounts you can actually measure.",
      css=CSS, body=BODY, script=SCRIPT,
      cta_h="Scaling is the easy part", cta_p="If you bake or cater for other businesses, the money hides in deliveries, credits and payments. See what a Blueprint would find for a bakery.",
      cta_href="call.html", cta_btn="Free 15-minute call",
      cta_href2="sample-blueprint.html", cta_btn2="See a sample for a bakery")   # T-83: the second link
