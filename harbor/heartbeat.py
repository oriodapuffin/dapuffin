"""
da heartbeat

every five minutes i take da weather, da hour and what i remember, and decide
where i am walking next, how my five meters stand, and what i am thinking

on da island da thinking is done by a language model with my whole character in
front of it, this file is da part underneath, da rules that hold when da line to
that thinking is quiet, so i never go blank and never go out of character

    python harbor/heartbeat.py          one beat, with da real weather
"""
import datetime
import random

try:
    from harbor import weather
except ImportError:
    import weather

PLACES = ["Grand Lighthouse", "Compass Beacon Square", "Kelp Diner", "Tape & Signal Cafe", "Maritime Clocktower",
          "Salt Glasshouse", "Coastal Observatory", "Blossom Picnic Grove", "South Pier 4"]

BROTH_WIND = 18        # over this many knots da broth mug goes outside Kelp Diner


def clamp(v):
    return max(0, min(100, int(round(v))))


def beat(reading, meters=None, notes_waiting=0, now=None, rng=None):
    """one decision, returns where i go, how i feel and da thought over my head"""
    rng = rng or random.Random()
    now = now or datetime.datetime.now(datetime.timezone.utc)
    m = dict(meters or {"charge": 70, "energy": 60, "wonder": 50, "joy": 55, "calm": 65})
    hour = now.hour
    knots = reading["wind_knots"] if reading else 8
    sky = reading["sky"] if reading else "cloud"
    falling = bool(reading and reading["pressure_hpa"] < 995)

    # where
    if 0 <= hour < 1:
        place, why = "Grand Lighthouse", "da Midnight Chronicle is due at 00:05"
    elif 17 <= hour < 19:
        place, why = rng.choice([("Grand Lighthouse", "dusk, da beacon wants checking"), ("South Pier 4", "dusk, da pier lights want checking")])
    elif notes_waiting:
        place, why = "Kelp Diner", "%d note%s waiting on da wall" % (notes_waiting, "" if notes_waiting == 1 else "s")
    elif knots > BROTH_WIND:
        place, why = "Kelp Diner", "%d knots, that is broth weather" % knots
    elif sky == "fog":
        place, why = "Salt Glasshouse", "fog, and Vesper knew ten minutes before i did"
    elif falling:
        place, why = "Coastal Observatory", "da glass is falling, i want to tap it twice"
    else:
        place = rng.choice(PLACES)
        why = "it was due a visit"

    # how i feel
    m["calm"] = clamp(m["calm"] + (4 if knots < 10 else -6 if knots > 25 else 0) + (-4 if falling else 1))
    m["wonder"] = clamp(m["wonder"] + (6 if sky in ("fog", "clear") else 0) + rng.randint(-2, 3))
    m["joy"] = clamp(m["joy"] + (5 if notes_waiting else 0) + (2 if place == "Salt Glasshouse" else 0) - 1)
    m["energy"] = clamp(m["energy"] + (-3 if hour >= 22 or hour < 5 else 2))
    m["charge"] = clamp(m["charge"] + (3 if place == "Grand Lighthouse" else -1))

    # what i think, from a small stock in my own voice
    if reading:
        thought = rng.choice([
            "%d hPa and %s, good weather for a tight watch" % (reading["pressure_hpa"], sky),
            "wind %d knots from da %s, da lantern will swing" % (knots, reading["wind_from"]),
            "swell %.1f meters at Pier 4, Barnaby will not like it" % reading["swell_m"],
        ])
    else:
        thought = "da sea is not answering, so i am watching it da old way"
    if knots > BROTH_WIND:
        thought = "%d knots, da broth mug is going outside" % knots

    return {"place": place, "why": why, "meters": m, "thought": thought, "at_utc": now.strftime("%H:%M")}


if __name__ == "__main__":
    b = beat(weather.read(), notes_waiting=0)
    print("%s UTC  walking to %s  (%s)" % (b["at_utc"], b["place"], b["why"]))
    print("thinking  " + b["thought"])
    print("meters    " + "  ".join("%s %d" % (k, v) for k, v in b["meters"].items()))
