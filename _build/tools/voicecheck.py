"""Voice checker (T-35, Nov 21, 2026): a visitor pastes words written with AI; the page marks the
sentences that read as machine-made, says why in plain words, and says what to put there instead.
The checks come from Josef's voice harness (tells.py's rules, the read-back runs, version 2's swap
test), ported to JavaScript. Everything runs in the browser: no fetch, no Worker, no storage, and the
text never goes into the address. No AI call.
Not voice.py: _build/voice.py is a different thing (a build pass)."""
from chrome import write
import sys

CSS = r"""
.vbox textarea{min-height:220px;font-size:17px}
.vacts{display:flex;flex-wrap:wrap;gap:12px;margin-top:14px}
.vmsg{margin:12px 0 0;font-weight:600}
.vmsg:empty{display:none}
.vns{margin:0;font-weight:600}
#res{display:flex;flex-direction:column;gap:16px}
#res-h{margin:0;font-size:24px;line-height:1.3;outline:none}
.vnote{margin:0;border-left:4px solid #D9A520;background:#F9EEDA;padding:12px 14px;font-size:16px}
.vcards{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:14px}
.vcard{background:#FBF8F1;border:1.5px solid #CFC6B2;border-left:4px solid #C2461B;border-radius:2px;padding:14px 16px}
.vcard .s{margin:0;font-size:18px;line-height:1.55;overflow-wrap:anywhere}
.vcard mark{background:#F8E3DA;color:#16201C;font-weight:700;padding:0 2px;border-radius:2px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.vmarks{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-direction:column;gap:10px}
.vmarks li{border-top:1px solid #CFC6B2;padding-top:10px}
.vmarks p{margin:0;font-size:16px;line-height:1.5}
.vmarks .try{margin-top:2px;color:#3B4540;font-weight:600}
.vend{margin:8px 0 0;font-size:17px}
/* T-81 VOICE-BENCH-1: clarity marks, the quieter second kind */
.vclar{display:flex;flex-direction:column;gap:12px;margin-top:4px}
.vclar h3{margin:0;font-size:19px;line-height:1.3;color:#3B4540}
.vcard.clar{background:transparent;border-left:4px solid #9AA097}
.vcard.clar .s{font-size:17px}
.vcard.clar mark{background:#EAE3D3}
.fixit{display:inline-flex;align-items:center;min-height:48px;font-weight:700;color:#16201C;font-size:18px}
"""

BODY = r"""
  <div class="panel vbox">
    <label for="words" class="label">Your words</label>
    <textarea id="words" autocomplete="off"></textarea>
    <div class="vacts">
      <button type="button" class="btn hot" id="check">Check it</button>
      <button type="button" class="btn ghost" id="sample">Try a sample</button>
    </div>
    <p class="vmsg" id="msg" role="status" aria-live="polite"></p>
  </div>
  <noscript><p class="vns">The checker runs in your browser, so it needs JavaScript turned on.</p></noscript>

  <section id="res" aria-labelledby="res-h" hidden>
    <h2 id="res-h" tabindex="-1"></h2>
    <p class="vnote" id="note" hidden>Most of your sentences are about the same length, which reads flat. Mix in a short one.</p>
    <ol class="vcards" id="cards"></ol>
    <section class="vclar" id="clar" aria-labelledby="clar-h" hidden>
      <h3 id="clar-h"></h3>
      <ol class="vcards" id="clar-cards"></ol>
    </section>
    <p class="vend" id="vend">This finds the marks. It can't make it sound like you. That takes your own words, and getting them out of you is the part I do.</p>
    <a class="fixit" id="fixit" href="call.html">Want me to fix it?</a>
  </section>
"""

SCRIPT = r"""
(function () {
  // The rules, in the order they are checked. tells.py's regexes, ported (long dashes written as \u escapes); T-41's
  // play pass narrowed a and b and widened f's last item, each noted where it changed.
  var L1 = [
    // T-41 play pass: a typed " -- " is not marked (people type it; AI tools write the long dash), and "not X, but" is
    // marked only as "not just/only/about X, but", so a plain "I'm not a morning person, but ..." isn't.
    ['a', /\u2014|\u2013(?=\s)/g,
      'Long dashes are the mark people spot first now.', 'Use a period or a comma.'],
    ['b', /\b(?:isn't|is not|aren't|not) (?:(?:just |only |about )?[^.?!]{3,60}?(?:[,;.] ?(?:it's|it is|they're)\b|\u2014)|(?:just |only |about )[^.?!]{3,60}?[,;] ?but\b)/gi,
      '"It\'s not this, it\'s that" is the most copied shape in AI writing.', 'Say the second half on its own.'],
    // T-50 H-23, H-24: three words are marked only in the use AI reaches for. "Elevate" as a verb about something
    // ("elevate your brand"), not an elevator or an elevation; "unlock" as a promise ("unlock your potential"), not
    // unlocking a car or a door; "journey to" as a metaphor ("a journey to better health"), not a trip to a place.
    ['c', /\b(?:leverag\w*|seamless\w*|unlock(?:s|ed|ing)?(?= (?:(?:your|the|their|our|its|new|a|more) )?(?:(?:full|true|real|hidden|whole|next) )?(?:potential|power|growth|success|value|possibilit\w*|opportunit\w*|secrets?|magic|creativity|insights?|savings|freedom|benefits|level)\b)|elevat(?:e|es|ed|ing)(?= (?:your|our|the|their|every|any|its|my)\b)|robust|streamlin\w*|effortless\w*|game.chang\w*|delve\w*|tapestry|cutting.edge|empower\w*|harness the|supercharg\w*|revolutioni\w*|transformative|next.level|world.class|bespoke|curated|holistic|synerg\w*|journey to(?= )|in today's|landscape of|at the end of the day|when it comes to|it's worth noting|rest assured)\b/gi,
      '"{hit}" is one of the words AI reaches for.', 'Say what actually happens.'],
    ['d', /^(?:Whether you're|Whether you are|Imagine |Picture this|In a world|Let's face it|Here's the thing|The truth is|Simply put|Look,)/gi,
      '"{hit}" warms up instead of starting.', 'Start with the point.'],
    // T-81 VOICE-BENCH-1: e also reads "Here's what that (actually) means:" and the like (chatgpt-9 got through).
    ['e', /\b(?:The (?:result|answer|secret|catch|best part|bottom line)|Here's (?:why|how|what)(?: (?:that|this|it|we|you))?(?: (?:actually|really|just))?(?: (?:means|matters|happens|works|looks like|we do|you get|it means))?)\s*[:?]/gi,
      '"{hit}" sets up a reveal.', 'Just say it.']
  ];
  // T-81 VOICE-BENCH-1: new AI rules, letters i onward, in a list of their own so board_guard.py reads rules a to e as
  // before. A reader spots AI by shapes and stock phrases, so each one reads a phrase in the use AI reaches for.
  var L5 = [
    // T-81 VOICE-BENCH-1: stock brochure phrasing, each narrowed to the use AI reaches for ("committed to" plus what is
    // promised, "exceptional" before a noun, "approach" after a sales adjective). Fixes chatgpt-9's first sentence and
    // the ai_dev About, Services, Why Choose Us, email and LinkedIn passages that had no mark at all.
    ['i', /\b(?:(?:we're|we are|is|are|team|agency|company|always|truly|fully|deeply|remain|stay|been) (?:committed|dedicated|devoted) to(?= (?:\w+ing|excellence|quality|you|your|our|every|each|the highest|making|helping)\b)|our dedicated (?:team|staff|professionals|experts)|(?:our|a|the|their) (?:commitment|dedication) to|exceptional(?= (?:[\w-]+ )?(?:service|outcomes?|results?|quality|care|experiences?|wines?|winemaking|coffee|food|work|craftsmanship|value|products?|support|team|people|customer|client|hospitality|taste|flavou?rs?|dining|cuisine)\b)|(?:outstanding|remarkable|superior|first-rate|top-tier|stellar|superb|excellent|unbeatable) (?:results|outcomes|service|care|quality|experiences?|value)|(?:better|positive|meaningful|measurable|successful|optimal|great|real|lasting) outcomes|(?:client|customer|patient|guest|people|family)[ -](?:cent(?:er|re)d|centric|focused|first|oriented|driven|led)|results[ -]driven|(?:collaborative|cooperative|personali[sz]ed|proactive|tailored|holistic|hands-on|comprehensive|thoughtful)(?:(?:,| and) [\w-]+(?: (?:centered|centred|focused|oriented|driven|first))?)? (?:approach|process)|tailored to(?= (?:your|the|meet|fit|each|every|businesses|individual|you)\b)|(?:pride ourselves|take (?:great )?pride in|takes (?:great )?pride in)|peace of mind|trusted (?:partner|advisor|adviser|name|source|team)|(?:a )?partner you can trust|(?:you|clients|customers|families|guests) can (?:count on|rely on)|every step of the (?:way|process)|look no further|above and beyond|(?:we're|we are|team is|company is|staff is|everyone here is|truly|deeply) passionate about|passionate about(?= (?:\w+ing|quality|excellence|what we do|our|your|the art|every)\b)|(?:a|our|with) passion for|you can focus on|stands? the test of time|(?:create|creating|make|making) (?:lasting |unforgettable )?memories|memories that last|unforgettable|like never before|nestled|your gateway to|tells a story|second to none|one-stop|end-to-end|hassle-free|stress-free|worry-free|top-notch|state-of-the-art|unparalleled|unmatched|time-honou?red|breathtaking|stunning|delightful|in good hands|rest easy|sets? (?:us|you|them|it|a business|your business|our \w+) apart|what (?:truly )?sets|thrive|thrives|thriving|win-win|mak(?:e|es|ing) a (?:real )?difference|invested in your success|(?:support|drive|ensure|fuel) your success|(?:full|wide|comprehensive) (?:suite|range|selection|variety) of|a (?:wide )?variety of|(?:i|we)(?:'re| are| am) (?:so |truly )?(?:thrilled|excited|delighted|honou?red) to|(?:can't|cannot) wait to|hope this (?:message|email|note) finds you|wanted to reach out|(?:feel free|don't hesitate) to|exciting news|(?:i'm|we're) so grateful|here's to the next|(?:i'd|we'd) love to hear your|clarity and confidence|we strive to|your success is our success|hand in hand|true partners?|never an afterthought|(?:the )?(?:people|communities|clients|customers|families) we serve|lasting relationships|rooted in|navigat(?:e|es|ing)(?= (?:the|your|complex|every|any|through|this|our|five|multiple|different|today's)\b)|your (?:[\w-]+ )?journey|founded on (?:a|the) (?:\w+ )?(?:simple )?(?:idea|premise|belief|principle|mission)|we (?:truly )?believe(?= (?:every|that every|in|life|everyone|great|good)\b)|we understand(?= (?:that|how|the|your)\b)|(?:taste|see|feel) the (?:[\w-]+ )?difference|(?:the|a) perfect (?:place|spot|way|choice|fit|gift|blend|setting|backdrop|glass)|(?:a|the) (?:great|perfect|ideal) (?:opportunity|time) to|thank you (?:so much )?for choosing|(?:a|our) (?:wide|curated|carefully curated) (?:collection|selection)|curated|handpicked|crafted with|excellence|that's where (?:we|i) come in|(?:we've|we have|i've|i have) got you covered|is (?:our|my) (?:top |number one |first )?priority|(?:go|goes|going|went) the extra mile|hustle and bustle|a moment of pure bliss|taste buds will thank you)\b/gi,
      '"{hit}" is stock brochure wording AI reaches for.', 'Say what you actually do, the way you\'d say it to a customer.'],   // T-81 play pass: the card names AI, the page's question
    // T-81 VOICE-BENCH-1: warm-up openers d doesn't read (ai_dev-2's "No matter the size", -6's "Whatever stage",
    // -8's "Whatever the occasion", -12's "From ... to ...,", -19's "Welcome to ..., where", -20's "Discover").
    ['k', /^(?:Whatever (?:the|your|stage|you)\b|No matter (?:the|what|how|where|who|if)\b|From [^,.?!:]{3,60} to [^,.?!:]{3,60},|Welcome to [^,.?!]{2,60}, where\b|Discover (?:the|our|why|how|what)\b|Experience (?:the|our)\b|Say goodbye to\b|Introducing\b|Looking for (?:a|an|the)\b)/g,
      '"{hit}" warms up instead of starting.', 'Start with the point.'],
    // T-81 VOICE-BENCH-1: the frame "There's a difference between X and Y" (chatgpt-8).
    ['n', /\b(?:there's|there is) (?:a|an) (?:big |real |huge |important |key )?difference between\b|\bthe difference between [^.?!]{2,60} (?:is|comes down to)\b/gi,
      '"{hit}" frames a point instead of making it.', 'Say which side you stand on.']
  ];
  var L2 = ['guess', /\b(?:something|things|stuff|content|solutions|your needs|unique needs|everything you need|(?:what|the (?:\w+ )?(?:that|which))(?: (?:really|actually|truly))? matters?(?: most)?|quality|value)\b/gi,
    '"{hit}" makes the reader guess.', 'Name the real thing: which one, how many, or what it was last time.'];
  var L3 = ['swap', 'Any business could paste this on their own site without changing a word.', 'Add one thing only you have: a number, a name or a place.'];
  var L4 = {
    // T-42: three items with "and" or "or" before the last, or three with commas only. Each find is marked only when
    // it's a rhythm (triad() below): three clauses, or three adjectives. A plain list of things isn't.
    f: [/\b([\w'\u2019-]+(?: [\w'\u2019-]+){0,3}), ([\w'\u2019-]+(?: [\w'\u2019-]+){0,3})(?:,? (?:and|or) ([\w'\u2019-]+(?: [\w'\u2019-]+){0,2})|, ([\w'\u2019-]+(?: [\w'\u2019-]+){0,2}))/g,
      'Three in a row is a rhythm AI loves.', 'Keep the one you\'d miss.'],
    g: ['Asking a question and answering it yourself is a stage move.', 'On a page, just answer.'],
    j: ['"It\'s not this, it\'s that" is the most copied shape in AI writing, even split across two sentences.', 'Say the second half on its own.'],   // T-81 VOICE-BENCH-1
    m: ['Three sentences in a row that start the same way read like a speech.', 'Say it once, in one sentence.'],   // T-81 VOICE-BENCH-1
    h: ['Three short sentences in a row reads like a slogan.', 'Join two of them.']
  };
  // T-84 FIX-SITE-1 F1: the two ends of a range ("Monday \u2013 Friday", "7 \u2013 3", "9 a.m. \u2013 5 p.m.", "Mon\u2014Fri").
  var DAYS = '(?:mon|tues?|wed(?:nes)?|thu(?:rs?)?|fri|sat(?:ur)?|sun)(?:day)?s?';
  var RANGE_L = new RegExp('(?:(?:^|[^\\w.])\\$?\\d{1,4}(?:[:.]\\d{2})?(?:\\s?[ap]\\.?m\\.?)?|\\b' + DAYS + '\\.?|\\b(?:noon|midnight))\\s*$', 'i');
  var RANGE_R = new RegExp('^\\s*(?:\\$?\\d{1,4}(?:[:.]\\d{2})?(?:\\s?[ap]\\.?m\\.?)?(?!\\w)|' + DAYS + '\\b|noon\\b|midnight\\b)', 'i');
  var MAX_WORDS = 3000;
  var SAMPLE = "Whether you're a small business or a growing team, we deliver seamless solutions tailored to your unique needs. It's not just about marketing, it's about building real connections. Our team leverages cutting-edge tools to elevate your brand. Here's the secret: consistency. We handle everything so you can focus on what matters most. We bake 60 loaves before 6 every morning, and the rye sells out by noon. Ready to take your business to the next level?";

  function words(s) { var w = String(s).trim().split(/\s+/); return w[0] ? w : []; }

  // Sentences end at . ! ? followed by a space or the end (the punctuation stays), and at a line break.
  // T-50 H-20: a list line's own number ("1.") is not a sentence. H-21: a short form like "St." or "a.m." ends a
  // sentence only when a capital follows it ("Fourth St. Come by." is two sentences, "St. in Santa Rosa" one);
  // a title like "Mr." or "Dr." never does, and neither does "St." meaning Saint ("visit St. Helena").
  var TITLE = /(?:^|[\s(])(?:Mr|Mrs|Ms|Dr|Prof|Mt|Ft)$/;
  var SHORT = /(?:^|[\s(])(?:St|Ave|Blvd|Rd|Ste|Hwy|Ln|Ct|Pkwy|No|vs|etc|approx|Inc|Co|Corp|Ltd|a\.m|p\.m|e\.g|i\.e|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|hrs?|mins?|oz|lbs?|tbsp|tsp|qt|pt|sq|ft)$/i;
  function ends(line, i, start) {
    var before = line.slice(0, i), after = line.slice(i + 1).replace(/^\s+/, '');
    if (line[i] !== '.') return true;
    if (TITLE.test(before)) return false;
    if (!SHORT.test(before)) return true;
    if (!/^\p{Lu}/u.test(after)) return !after;
    // "St." before a capital: a street after a number or a name inside the sentence ("on Main St."), else Saint.
    var seg = line.slice(start, i).trim(), m = /(\S+)\s+St$/.exec(seg);
    if (/(?:^|[\s(])St$/.test(before)) return !!m && (/^\d/.test(m[1]) || (/^\p{Lu}/u.test(m[1]) && seg.length > m[0].length));
    return true;
  }
  function split(text) {
    var out = [];
    String(text).split(/\r\n|\r|\n/).forEach(function (line) {
      var start = 0, lm = /^\s*(?:[-*\u2022\u2023\u25E6\u2013\u2014]|\d{1,2}[.)])\s+/.exec(line);
      for (var i = lm ? lm[0].length : 0; i < line.length; i++) {
        if ('.!?'.indexOf(line[i]) > -1 && (i + 1 === line.length || /\s/.test(line[i + 1])) && ends(line, i, start)) {
          out.push(line.slice(start, i + 1)); start = i + 1;
        }
      }
      out.push(line.slice(start));
    });
    return out.map(function (s) { return s.trim(); }).filter(Boolean);
  }

  // T-42 (Nov 22, 2026), the list rule: "Bread, coffee and the odd pie." is a list of things and isn't marked;
  // "We listen, we build, we deliver." (three clauses) and "fast, friendly and reliable service" (three adjectives) are.
  // Clauses: the second and third items start with a person (we, you, I, they...) and the first holds one too, or all
  // three start with the same word. Adjectives: the second item is one word, and at least two of the first item's
  // last word, the second item and the third item's first word read as adjectives (ADJ, or an adjective's ending).
  var WHO = /^(?:we|you|i|they|he|she|it|we'll|we're|you'll|you're|i'll|i'm|they'll|they're)$/i;
  var ADJ = /^(?:fast|quick|friendly|reliable|simple|easy|affordable|modern|clean|smart|fresh|honest|warm|bold|safe|secure|professional|personal|creative|innovative|efficient|effective|flexible|trusted|proven|powerful|beautiful|stunning|unique|custom|premium|expert|dedicated|passionate|experienced|skilled|caring|welcoming|cozy|delicious|authentic|sustainable|transparent|responsive|scalable|intuitive|elegant|timeless|vibrant|dynamic|seamless|robust|smooth|clear|calm|kind|fun|bright|better|faster|smarter|stronger|cheaper|best|great|good|new|local|real|hassle-free|stress-free|on-time)$/i;
  var NOT_LY = /^(?:family|supply|assembly|jelly|belly|rally|ally|fly|july|reply|lily|holly|bully|italy|apply|comply|multiply|only)$/i;
  function adj(w) {
    w = String(w || '').toLowerCase();
    return ADJ.test(w) || /(?:ful|ous|ive|able|ible|less)$/.test(w) || (/ly$/.test(w) && w.length > 4 && !NOT_LY.test(w));
  }
  function triad(m) {
    var A = m[1].split(' '), B = m[2].split(' '), C = (m[3] || m[4]).split(' ');
    var lo = function (w) { return w.toLowerCase(); };
    if (WHO.test(B[0]) && WHO.test(C[0]) && A.some(function (w) { return WHO.test(w); })) return true;
    if (A.length > 1 && B.length > 1 && C.length > 1 && lo(A[0]) === lo(B[0]) && lo(B[0]) === lo(C[0])) return true;
    if (B.length === 1 && [A[A.length - 1], B[0], C[0]].filter(adj).length >= 2) return true;
    // T-81 VOICE-BENCH-1: nouns too, where they're a rhythm: three items straight after a colon that names a count or
    // a set ("three priorities: accessibility, accountability, and ...", chatgpt-7), or two of three items that are one
    // abstract noun each ("trust, transparency, and personalized service", ai_dev-3). "Bread, coffee and the odd pie."
    // stays a plain list.
    var before = m.input.slice(0, m.index);
    if (/:\s*$/.test(before) && COUNTED.test(before)) return true;
    return [A, B, C].filter(function (x) { return x.length === 1 && abstract(x[0]); }).length >= 2;
  }
  var COUNTED = /\b(?:two|three|four|five|3|4|5|priorities|values|pillars|principles|promises|goals|things|words|ingredients|focus areas|beliefs|commitments)\b[^:.?!]{0,30}:\s*$/i;
  var ABSTRACT = /^(?:trust|care|comfort|style|convenience|growth|learning|quality|integrity|passion|love|hospitality|clarity|confidence|peace|excellence|honesty|respect|innovation|creativity|community|connection|craftsmanship|expertise|reliability|value|warmth|joy|purpose|freedom|balance|simplicity|transparency|accountability|accessibility|collaboration|efficiency|sustainability|flexibility|consistency|precision|dedication|commitment)$/i;
  function abstract(w) {
    w = String(w || '').toLowerCase().replace(/[^a-z]/g, '');
    return ABSTRACT.test(w) || (w.length > 6 && /(?:tion|sion|ity|ness|ment|ance|ence|ship)$/.test(w));
  }

  function finds(re, s) {
    var hits = [], m;
    re.lastIndex = 0;
    while ((m = re.exec(s))) {
      hits.push({hit: m[0], at: m.index});
      if (!m[0]) re.lastIndex++;
      if (!re.global) break;
    }
    return hits;
  }

  // Level 3, the swap test: only a sentence that makes a claim about the business.
  var CLAIM = /\b(?:we|our|us|your business|your brand)\b/i;
  var OK_CAPS = ['I', "I'm", "I'll", "I've", "I'd", 'I\u2019m', 'I\u2019ll', 'I\u2019ve', 'I\u2019d'];
  // T-41 play pass: a sentence holding a web or email address is the business's own, so it never fails the swap test.
  var ADDR = /https?:\/\/|\bwww\.|\b[\w-]+\.(?:com|org|net|edu|gov|io|co|us|biz|info|shop|app|dev|studio)\b|[\w.+-]+@[\w-]+\./i;
  // T-81 VOICE-BENCH-1: a number in words ("three weeks", "eleven minutes") or a measure is as specific as a digit.
  var NUMW = /\b(?:twice|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen|half)\b|\b(?:one|a|an) (?:minute|hour|day|week|month|year|mile|block|dozen)\b|\b(?:minutes|hours|days|weeks|months|years|miles|feet|inches|pounds|ounces|gallons|acres|degrees|blocks|loaves)\b/i;
  // T-81 VOICE-BENCH-1: the guess rule skips a technical compound ("null value", "market value", "air quality",
  // "content type") and, after the first sentence, a word that points back at what came before ("That's the stuff",
  // "this thing", "those things").
  var TECH = /\b(?:null|default|market|face|book|resale|cash|fair|present|future|residual|return|boolean|numeric|string|key|initial|max|maximum|min|minimum|absolute|expected|nominal|property|stock|nutritional|air|water|sound|image|video|print|build|data|signal|audio|fat|sugar|alcohol|moisture|caffeine|protein)[\s-]$/i;
  var TECH_AFTER = /^[\s-](?:control|assurance|type|length|filter|policy|moderation)\b/i;
  var BACK = /(?:\b(?:this|that|these|those|such)(?: (?:kind of|sort of|little|same|whole))? |^(?:That|This|Those|These)(?:'s| is| are| was| were) (?:the|all the|exactly the|just the|what) (?:\w+ )?)$/i;
  function swap(s) {
    var w = words(s);
    if (w.length < 8 || !CLAIM.test(s) || /[0-9$%]/.test(s) || ADDR.test(s) || NUMW.test(s)) return false;   // T-81 VOICE-BENCH-1: NUMW (chatgpt-4)
    return !w.slice(1).some(function (x) {
      var core = x.replace(/^[^\p{L}\p{N}]+/u, '').replace(/[^\p{L}\p{N}'\u2019]+$/u, '');
      return /^\p{Lu}/u.test(core) && OK_CAPS.indexOf(core) < 0;
    });
  }

  // T-41 play pass: the rules read a copy with curly quotes made straight (phones and word processors type them) and a
  // list line's bullet or number blanked out; the copy keeps every position, so the marks land on the words as typed.
  var LIST = /^(?:[-*\u2022\u2023\u25E6\u2013\u2014]|\d{1,2}[.)])\s+/;
  function plainCopy(s) {
    var c = s.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"');
    var m = LIST.exec(c);
    return m ? new Array(m[0].length + 1).join(' ') + c.slice(m[0].length) : c;
  }

  // T-81 VOICE-BENCH-1: j, m and h each show the sentences after the marked one; a sentence is shown once.
  function addRun(S, more) { S.run = S.run || []; more.forEach(function (t) { if (S.run.indexOf(t) < 0) S.run.push(t); }); }

  // T-81 VOICE-BENCH-1: AI marks are every rule but guess and swap. Those two are clarity marks: real speech leans on
  // "something" and "this thing" too, so they're shown apart, as a quieter second kind, and never counted as AI.
  var CLARITY = {guess: 1, swap: 1};
  function isAI(m) { return !CLARITY[m.rule]; }
  window.voiceIsAI = isAI;

  function check(text) {
    var sents = split(text).map(function (s, i) {
      var list = LIST.test(s);
      return {text: s, words: words(list ? s.replace(LIST, '') : s).length, marks: [], list: list, i: i};
    });
    sents.forEach(function (S) {
      var s = plainCopy(S.text);
      var at = function (h) { return S.text.substr(h.at, h.hit.length); };
      // T-50 H-22: the rules read from the first word, so a blanked-out bullet doesn't hide a mark that starts the line.
      var lead = /^\s*/.exec(s)[0].length;
      L1.forEach(function (r) {
        finds(r[1], s.slice(lead)).forEach(function (h) {
          h.at += lead;
          // "journey to" a named place or a number ("to Tahoe", "to 5th Street") is a trip, not a metaphor.
          if (/^journey to$/i.test(h.hit) && /^ (?:(?:a|an|the|your|our) )?[\p{Lu}\d]/u.test(s.slice(h.at + h.hit.length))) return;
          // T-84 FIX-SITE-1 F1: a dash that joins a range (two numbers, two times or two days) is not a long dash in prose.
          if (r[0] === 'a' && RANGE_L.test(s.slice(0, h.at)) && RANGE_R.test(s.slice(h.at + h.hit.length))) return;
          S.marks.push({level: 1, rule: r[0], hit: at(h), at: h.at});
        });
      });
      finds(L2[1], s).forEach(function (h) {
        if (TECH.test(s.slice(0, h.at)) || TECH_AFTER.test(s.slice(h.at + h.hit.length))) return;   // T-81 VOICE-BENCH-1: chatgpt-5's "null value"
        if (S.i > 0 && BACK.test(s.slice(0, h.at))) return;   // T-81 VOICE-BENCH-1: chatgpt-6's "That's the stuff" points back
        S.marks.push({level: 2, rule: L2[0], hit: at(h), at: h.at});
      });
      L5.forEach(function (r) {   // T-81 VOICE-BENCH-1: the new AI rules, i onward
        finds(r[1], s.slice(lead)).forEach(function (h) { h.at += lead; S.marks.push({level: 1, rule: r[0], hit: at(h), at: h.at}); });
      });
      // T-41 play pass: the swap test speaks only where the sentence already reaches for generic words (a level 1 or 2
      // mark); on its own it marked plain, specific talk like "We do cakes but we need a week."
      if (S.marks.length && swap(s)) S.marks.push({level: 3, rule: L3[0], hit: null, at: null});
      var fm, fre = L4.f[0];
      fre.lastIndex = 0;
      while ((fm = fre.exec(s))) { if (triad(fm)) S.marks.push({level: 4, rule: 'f', hit: at({hit: fm[0], at: fm.index}), at: fm.index}); }
    });
    // g: a question answered by the very next sentence, short, starting with It, That, This, You, We, I or The.
    // T-48: a request ("Can you ask...?", "Could we...?", "Would you mind...?") asks someone to do something; it isn't a stage move.
    var ASK = /^(?:(?:can|could|would|will) (?:you|we|i|someone|somebody|anyone)|may i|would you mind|do you mind|mind if|please)\b/i;
    // T-50 H-23: a greeting in front ("Hey, can you...?") doesn't turn a request into a stage move.
    var HELLO = /^(?:(?:hey|hi|hello|ok|okay|oh|so|also|quick question)(?: there| all| team| guys| [A-Z][a-z]+)?[,!:]?\s+)+/i;
    // T-84 FIX-SITE-1 F2c: a yes/no question asked the way a customer asks it is an FAQ, not a stage move.
    var FAQ = /^(?:do you|does|can i|can you|is there|are you|will you)\b/i;
    sents.forEach(function (S, i) {
      var nx = sents[i + 1];
      if (/\?$/.test(S.text) && !ASK.test(plainCopy(S.text).trim().replace(HELLO, '')) && !FAQ.test(plainCopy(S.text).trim().replace(HELLO, '')) && nx && nx.text.length <= 80 && /^(?:It|That|This|You|We|I|The)\b/.test(nx.text))
        S.marks.push({level: 4, rule: 'g', hit: null, at: null});
    });
    // T-81 VOICE-BENCH-1, j: "It's not X, it's Y" across two sentences: a sentence that says what something isn't
    // ("the objective isn't to...", "the biggest problem wasn't...") and a next one that says what it is ("It's to...",
    // "It was that..."), or "We don't need X." then "We need Y." with the same person and verb (chatgpt-2, -4, -7).
    var NEG_BE = /\b(?:isn't|is not|wasn't|was not|aren't|are not|weren't|were not|it's not|that's not)\b/i;   // T-84 FIX-SITE-1 F2a: "It's not", "That's not"
    var IS_IT = /^(?:it's|it is|it was|it were|they're|they are|they were|that's|that is|this is|instead)\b/i;
    var NEG_DO = /^(?:(?:but|and|so) )?(we|i|you|they|people|customers|clients|our \w+|the \w+) (?:don't|do not|doesn't|does not|didn't|did not|won't|will not|can't|cannot|shouldn't|should not) (?:just |only |really )?(\w+)/i;
    sents.forEach(function (S, i) {
      var nx = sents[i + 1];
      if (!nx || S.list || nx.list || /\?$/.test(S.text)) return;
      var a = plainCopy(S.text).trim(), b = plainCopy(nx.text).trim(), d = NEG_DO.exec(a);
      var shape = (NEG_BE.test(a) && IS_IT.test(b)) ||
        (d && new RegExp('^(?:(?:but|and|so) )?' + d[1].replace(/\s+/g, ' ') + " (?:(?:just|only|really|actually) )?" + d[2] + '\\b', 'i').test(b));
      if (shape) { S.marks.push({level: 1, rule: 'j', hit: null, at: null}); addRun(S, [nx.text]); }
    });
    // T-81 VOICE-BENCH-1, m: three statements in a row that open with the same word ("If you call us... If we don't
    // know... If we make a mistake..."); the start after a colon counts as the start (chatgpt-9). Questions and the
    // plain openers (I, we, the...) don't count, so Josef's "What is mindless? What is repetitive?" isn't marked.
    var PLAIN_OPEN = /^(?:i|we|you|they|he|she|it|the|a|an|this|that|my|our|your|and|but|so)$/i;
    var opener = function (S) {
      if (!S || S.list || /\?$/.test(S.text)) return '';
      var t = plainCopy(S.text), c = t.lastIndexOf(': ');
      var w = (c > -1 ? t.slice(c + 2) : t).trim().split(/\s+/)[0] || '';
      w = w.replace(/[^\w']/g, '').toLowerCase();
      return PLAIN_OPEN.test(w) ? '' : w;
    };
    for (var q = 0; q + 2 < sents.length; q++) {
      var o = opener(sents[q]);
      if (o && o === opener(sents[q + 1]) && o === opener(sents[q + 2])) {
        sents[q].marks.push({level: 4, rule: 'm', hit: null, at: null});
        addRun(sents[q], [sents[q + 1].text, sents[q + 2].text]);
        q += 2;
      }
    }
    // h: three sentences in a row of 2 to 6 words each; the first of the three is marked, and the next run starts after them.
    // T-41 play pass: list lines are not sentences here, and the card shows all three sentences it means.
    var short = function (S) { return S && !S.list && S.words >= 2 && S.words <= 6; };
    // T-81 play pass: a run that holds a number, a day or a measure is plain information ("Closed Mondays. Open Tuesday
    // through Sunday. Cash or card."; "Most repairs take under an hour."), not a slogan.
    var FACT = /[0-9$%]|\b(?:mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|weekdays?|weekends?|noon|midnight|hour|an hour|a\.m|p\.m|parking|cash|credit cards?)\b/i;
    var info = function (S) { return FACT.test(S.text) || NUMW.test(S.text); };
    for (var i = 0; i + 2 < sents.length; i++) {
      if (short(sents[i]) && short(sents[i + 1]) && short(sents[i + 2]) && !(info(sents[i]) || info(sents[i + 1]) || info(sents[i + 2]))) {
        sents[i].marks.push({level: 4, rule: 'h', hit: null, at: null});
        addRun(sents[i], [sents[i + 1].text, sents[i + 2].text]);
        i += 2;
      }
    }
    sents.forEach(function (S) {   // worst first; the same level keeps the order the rules run in
      S.marks = S.marks.map(function (m, k) { m.k = k; return m; }).sort(function (a, b) { return a.level - b.level || a.k - b.k; });
      S.marks.forEach(function (m) { delete m.k; });
    });
    // The whole text: 8 or more sentences of 3 words or more, all about the same length (tells.py's rhythm rule).
    var n = sents.filter(function (S) { return S.words >= 3 && !S.list; }).map(function (S) { return S.words; }), flat = false;   // T-41: list lines don't count
    if (n.length >= 8) {
      var mean = n.reduce(function (a, b) { return a + b; }, 0) / n.length;
      var sd = Math.sqrt(n.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / n.length);
      // T-98: a page of plain facts (hours, prices, days) runs even on purpose, so it isn't called flat.
      var told = sents.filter(function (S) { return S.words >= 3 && !S.list && info(S); }).length;
      flat = sd / mean < 0.45 && told * 2 < n.length;
    }
    return {sentences: sents, rhythm: flat, words: words(text).length};
  }
  window.voiceCheck = check;

  // T-42 W2: the rules only know English. T-50 H-18, H-19: text written mostly outside the Latin alphabet is never
  // checked, however short (Chinese has no spaces, so it reads as one word). Latin-alphabet text of 12 words or more is
  // refused only when it shows another language: more of another language's common words than English ones (two at
  // least), or many accented letters and few English words. A plain English list of services passes.
  var EN = /^(?:the|and|to|of|in|is|you|we|it|for|on|with|our|your|that|this|are|be|my|at|as|can|will|have|from|or|by|an|not|but|all|so|if|they|was|what|when|who|how|do|get|just|more|about|us|me|their|there|here|one|out|up|any|every)$/;
  var OTHER = /^(?:de|la|que|el|los|las|del|por|una|para|es|su|se|lo|como|pero|sus|le|ya|este|esta|muy|sobre|y|al|nuestro|nuestra|nosotros|les|des|et|est|une|du|pour|dans|qui|ce|sur|au|avec|nous|vous|sont|mais|der|und|das|ist|nicht|ein|eine|zu|mit|sich|auf|für|im|dem|wir|ihr|auch|il|che|di|della|sono|gli|non|da|em|uma|não|é|het|een|en|voor|niet|zijn|ang|ng|mga|sa|ay|yang|di|ini|itu|dengan|untuk|tidak|và|của|là|không|có)$/;
  function english(text) {
    var w = words(text.toLowerCase().replace(/[\u2018\u2019]/g, "'")).map(function (x) { return x.replace(/^[^\p{L}]+|[^\p{L}']+$/gu, ''); }).filter(Boolean);
    var letters = (text.match(/\p{L}/gu) || []).length, latin = (text.match(/[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]/g) || []).length;
    if (letters && latin / letters < 0.5) return false;
    if (w.length < 12) return true;
    var en = w.filter(function (x) { return EN.test(x); }).length, other = w.filter(function (x) { return OTHER.test(x); }).length;
    var accents = (text.match(/[\u00C0-\u024F\u1E00-\u1EFF]/g) || []).length;
    if (other >= 2 && other > en) return false;
    if (latin && accents / latin > 0.05 && en / w.length < 1 / 12) return false;
    return true;
  }
  window.voiceEnglish = english;

  // ---- The page.
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  var txt = function (s) { return djNw(esc(s)); };
  function reason(m) {
    var own = L1.concat(L5).filter(function (x) { return x[0] === m.rule; })[0];   // T-81 VOICE-BENCH-1: L5 too
    var r = own ? own.slice(2) : m.rule === 'guess' ? L2.slice(2) : m.rule === 'swap' ? L3.slice(1) : (m.rule === 'f' ? L4.f.slice(1) : L4[m.rule]);
    return r.map(function (x) { return x.replace('{hit}', m.hit == null ? '' : m.hit); });
  }
  function marked(S, marks) {   // the sentence, every matched stretch in a <mark> (joined where they touch)
    var spans = marks.filter(function (m) { return m.hit; }).map(function (m) { return [m.at, m.at + m.hit.length]; })
      .sort(function (a, b) { return a[0] - b[0]; }), merged = [];
    spans.forEach(function (p) { var l = merged[merged.length - 1]; if (l && p[0] <= l[1]) l[1] = Math.max(l[1], p[1]); else merged.push(p.slice()); });
    var out = '', at = 0;
    merged.forEach(function (p) { out += txt(S.text.slice(at, p[0])) + '<mark>' + txt(S.text.slice(p[0], p[1])) + '</mark>'; at = p[1]; });
    return out + txt(S.text.slice(at));
  }
  function say(t) { $('msg').textContent = t; }
  function run() {
    var text = $('words').value;
    $('res').hidden = true;
    if (!text.trim()) { say('Paste some words first.'); $('words').focus(); return; }
    var R = check(text);
    if (R.words > MAX_WORDS) { say("That's a lot at once. Paste one page at a time, about 3,000 words."); return; }
    say('');
    var en = english(text);
    $('vend').hidden = $('fixit').hidden = !en;
    if (!en) {
      $('res-h').textContent = "This reads English only, so I can't check these words.";
      $('note').hidden = true;
      $('cards').innerHTML = '';
      $('clar').hidden = true;   // T-81 VOICE-BENCH-1
      $('res').hidden = false;
      $('res-h').focus({preventScroll: true});
      $('res').scrollIntoView({block: 'start'});
      return;
    }
    // T-81 VOICE-BENCH-1: AI marks and clarity marks apart. The heading counts sentences with an AI mark; the
    // clarity marks follow under their own, quieter heading.
    var kind = function (want) {
      return R.sentences.map(function (S) { return {S: S, marks: S.marks.filter(function (k) { return isAI(k) === want; })}; })
        .filter(function (x) { return x.marks.length; });
    };
    var hit = kind(true), clear = kind(false);
    // T-84 FIX-SITE-1 F2d: a sentence already shown as an AI card isn't shown again for the swap test alone.
    clear = clear.filter(function (x) {
      return !(x.marks.every(function (k) { return k.rule === 'swap'; }) && hit.some(function (h) { return h.S === x.S; }));
    });
    // T-48: in the order they appear in the text (each card still lists its own marks worst first).
    var m = R.sentences.length, n = hit.length;
    // T-42 W1: the noun agrees with the count; W3: no mark but a flat rhythm says so.
    $('res-h').textContent = !n ? (R.rhythm ? 'No sentence has a mark, but the rhythm reads flat.'
        : clear.length ? 'Nothing reads as AI.' : "Nothing jumped out. Read it out loud once anyway. If you wouldn't say it, cut it.")
      : n === 1 ? '1 of ' + m + (m === 1 ? ' sentence has a mark' : ' sentences has a mark') : n + ' of ' + m + ' sentences have marks';
    $('note').hidden = !R.rhythm;
    var cards = function (list, ai) {
      return list.map(function (x) {
        var S = x.S, said = {};   // T-41 play pass: the same advice once per sentence (two long dashes gave it twice)
        return '<li class="vcard' + (ai ? '' : ' clar') + '"><p class="s">' + marked(S, x.marks) + (ai && S.run ? ' ' + S.run.map(txt).join(' ') : '') + '</p><ul class="vmarks">' + x.marks.map(function (k) {
          var r = reason(k), key = r[0] + '\n' + r[1];
          if (said[key]) return '';
          said[key] = 1;
          return '<li><p>' + txt(r[0]) + '</p><p class="try">' + txt(r[1]) + '</p></li>';
        }).join('') + '</ul></li>';
      }).join('');
    };
    $('cards').innerHTML = cards(hit, true);
    $('clar').hidden = !clear.length;
    $('clar-h').textContent = clear.length === 1 ? '1 sentence makes the reader guess' : clear.length + ' sentences make the reader guess';
    $('clar-cards').innerHTML = cards(clear, false);
    $('res').hidden = false;
    $('res-h').focus({preventScroll: true});
    $('res').scrollIntoView({block: 'start'});
  }
  $('check').addEventListener('click', run);
  // T-98: the sample is typed over what's in the box, so undo (Ctrl+Z, or a shake on an iPhone) brings pasted words back.
  $('sample').addEventListener('click', function () {
    var box = $('words'), done = false;
    if (box.value && box.value !== SAMPLE) { box.focus({preventScroll: true}); box.select(); try { done = document.execCommand('insertText', false, SAMPLE); } catch (e) {} }
    if (!done || box.value !== SAMPLE) box.value = SAMPLE;
    run();
  });
})();
"""

write(sys.argv[1], "voicecheck.html",
      title="Voice Checker",
      description="Paste words written with AI and see which sentences give it away, and what to put there instead.",
      h1="Does it sound like AI?",
      lede="Paste words you wrote with AI. I'll mark the sentences that give it away and tell you what to put there instead.",
      css=CSS, body=BODY, script=SCRIPT, more_line=True)
