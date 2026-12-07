"""T-63 (Dec 6, 2026): checks Bird League's launch switch in tools/studio.py, with Python alone
(no build, no browser, no network). Run from anywhere: python3 _build/tools/test_launch.py

- the repo's studio.json has the switch (true or false) and the App Store address beside it;
- launched() stops on a missing or non-boolean flag, and on a launched app whose "app_store"
  isn't an https://apps.apple.com/ address, with the reason in the message;
- the card's status words and the join box follow the flag, and nothing else changes with it off.
"""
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

off_intro = studio.app_intro(bl)
on_intro = studio.app_intro(on)
check("off: the status and the join box as before", 'pill">In testing on iPhone and Android<' in off_intro
      and "Get the launch email" in off_intro and "apps.apple.com" not in off_intro)
check("on: the launch status", 'pill">On the App Store for iPhone<' in on_intro and "In testing" not in on_intro)
check("on: one store link, no join box", on_intro.count('href="https://apps.apple.com/app/id6778868680"') == 1
      and "Get it on the App Store" in on_intro and "Get the launch email" not in on_intro and "<form" not in on_intro)
check("on: same tab", "target=" not in on_intro)
check("on: only the pill and the join box differ",
      off_intro.replace("In testing on iPhone and Android", "On the App Store for iPhone").split('<div class="gjoin">')[0]
      == on_intro.split('<div class="gjoin">')[0])
bad_data = copy.deepcopy(data)
for p in bad_data["products"]:
    if p["id"] == studio.LAUNCH_ID:
        p["launched"] = "yes"
try:
    studio.launch(bad_data)
    check("launch() stops on a bad flag", False)
except SystemExit:
    check("launch() stops on a bad flag", True)

print(f"{ok} ok, {bad} failed")
print("ALL AS STATED" if not bad else "FAILURES")
sys.exit(1 if bad else 0)
