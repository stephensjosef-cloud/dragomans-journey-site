"""T-63 (Dec 6, 2026): checks Bird League's launch switch in tools/studio.py, with Python alone
(no build, no browser, no network). Run from anywhere: python3 _build/tools/test_launch.py

- the repo's studio.json has the switch (true or false) and the App Store address beside it;
- launched() stops on a missing or non-boolean flag, and on a launched app whose "app_store"
  isn't an https://apps.apple.com/ address, with the reason in the message;
- the card's status words and the join box follow the flag, and nothing else changes with it off.
T-64 (Dec 7, 2026, MERGE-1): Studio's Bird League card is now Bird League's card on work.html, written by
app_card() from work.json; its sentence's launch words (work.json's "launch" pair, voice2.py T63-2 before) follow
the same flag. The checks below read that card.
"""
import datetime
import copy
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ok = bad = 0


def check(name, cond):
    global ok, bad
    if cond:
        ok += 1
        print("ok  ", name)
    else:
        bad += 1
        print("FAIL", name)


def stops(p):
    try:
        studio.launched(p)
    except SystemExit as e:
        return str(e)
    return None


data, _ = studio.load()
bl = [p for p in data["products"] if p["id"] == studio.LAUNCH_ID]
check("one birdleague product", len(bl) == 1)
bl = bl[0]
check('studio.json: "launched" is true or false', isinstance(bl.get("launched"), bool))
check('studio.json: "app_store" is the App Store page', bl.get("app_store") == "https://apps.apple.com/app/id6778868680")
check("launch() reads the file's value", studio.launch(data) is bl["launched"])

on = dict(bl, launched=True)
bl = dict(bl, launched=False)
check("true with an App Store address: launched", studio.launched(on) is True)
m = stops(dict(bl, launched=True, app_store="https://example.com"))
check("true with another address: stops, naming app_store", m is not None and '"app_store"' in m and "App Store address" in m)
m = stops(dict(bl, launched=True, app_store=None))
check("true with no address: stops", m is not None and "App Store address" in m)
m = stops(dict(bl, launched="yes"))
check('"yes": stops, true or false', m is not None and "must be true or false" in m and '"yes"' in m)
m = stops(dict(bl, launched=1))
check("1: stops", m is not None and "must be true or false" in m)
m = stops({k: v for k, v in bl.items() if k != "launched"})
check("missing: stops", m is not None and "must be true or false" in m and "missing" in m)
check("another product is never launched", studio.launched(dict(bl, id="deepcuts", launched=True, app_store="x")) is False)

work = studio.load_work()
card = [c for c in work["cards"] if c.get("id") == studio.LAUNCH_ID]
check("one Bird League card in work.json", len(card) == 1)
card = card[0]
check("the card is the birdleague product's", card.get("product") == studio.LAUNCH_ID)
check('work.json: the "launch" pair is the testing words and the App Store words',
      card.get("launch") == ["has real players in testing", "is out on the App Store"])
today = datetime.date(2026, 12, 7)


def bl_card(p):
    """The Bird League card as work.html shows it, with the product p in studio.json's place."""
    d = copy.deepcopy(data)
    d["products"] = [p if x["id"] == studio.LAUNCH_ID else x for x in d["products"]]
    return studio.app_card(card, d, {}, work, today)


off_card = bl_card(bl)
on_card = bl_card(on)
off_top = off_card.split('<div class="cjoin">')[0]
on_top = on_card.split('<div class="cjoin">')[0]
check("off: the status and the join box as before", 'pill">In testing on iPhone and Android<' in off_card
      and "Get the launch email" in off_card and "apps.apple.com" not in off_card)
check("off: the sentence says testing", "has real players in testing" in off_card and "is out on the App Store" not in off_card)
check("on: the launch status", 'pill">On the App Store for iPhone<' in on_card and "In testing on iPhone and Android" not in on_card)
check("on: the sentence says it is out", "is out on the App Store" in on_card and "has real players in testing" not in on_card)
check("on: one store link, no join box", on_card.count('href="https://apps.apple.com/app/id6778868680"') == 1
      and "Get it on the App Store" in on_card and "Get the launch email" not in on_card and "<form" not in on_card)
check("on: same tab", "target=" not in on_card)
check("on: only the pill, the sentence and the join box differ",
      off_top.replace("In testing on iPhone and Android", "On the App Store for iPhone")
      .replace("has real players in testing", "is out on the App Store") == on_top
      # T-64b F4: the join box is last, under the pictures, so the pictures are what lies between the words and it
      and off_card.split("</div>\n      </div>", 1)[1].split('<div class="cjoin">')[0]
      == on_card.split("</div>\n      </div>", 1)[1].split('<div class="cjoin">')[0])
check("the pictures stay with the switch either way", off_card.count("<img") == on_card.count("<img") > 0)
bad_data = copy.deepcopy(data)
for p in bad_data["products"]:
    if p["id"] == studio.LAUNCH_ID:
        p["launched"] = "yes"
try:
    studio.launch(bad_data)
    check("launch() stops on a bad flag", False)
except SystemExit:
    check("launch() stops on a bad flag", True)

# T-102 (Dec 25, 2026): the built pages in the repo root say what the switch says, all of them together. A switch set
# without the full build (tools/board.py rebuilds Work and Local's count line only) or pages copied from the other
# state fail here. With the switch on, no line of a page offers Bird League on Android.
root = studio.HERE.parent
pages = {f: (root / f).read_text(encoding="utf-8") for f in ("local.html", "work.html")}
bl_block = pages["work.html"].split('id="birdleague"', 1)[1].split("</article>", 1)[0]
TESTING = [("local.html", pages["local.html"], "A birding league app, with real players in testing"),
           ("local.html", pages["local.html"], ">In testing on iPhone and Android<"),
           ("work.html's card", bl_block, ">In testing on iPhone and Android<"),
           ("work.html's card", bl_block, "has real players in testing"),
           ("work.html's card", bl_block, "Get the launch email")]
STORE = [("local.html", pages["local.html"], "A birding league app, with real players<"),
         ("local.html", pages["local.html"], ">On the App Store for iPhone<"),
         ("work.html's card", bl_block, ">On the App Store for iPhone<"),
         ("work.html's card", bl_block, "is out on the App Store"),
         ("work.html's card", bl_block, 'href="https://apps.apple.com/app/id6778868680"')]
is_on = studio.launch(data)
want, gone = (STORE, TESTING) if is_on else (TESTING, STORE)
for where, text, words in want:
    check(f'root, switch {"on" if is_on else "off"}: {where} has "{words}" once', text.count(words) == 1)
for where, text, words in gone:
    check(f'root, switch {"on" if is_on else "off"}: {where} doesn\'t have "{words}"', words not in text)
if is_on:
    check("root, switch on: Bird League's card doesn't name Android", "Android" not in bl_block)

print(f"{ok} ok, {bad} failed")
print("ALL AS STATED" if not bad else "FAILURES")
sys.exit(1 if bad else 0)
