"""
da weather reader

this asks da real North Atlantic what it is doing at Torshavn in da Faroe Islands
(62.01 north, 6.77 west) and gives it back in da units i log in

    pressure     hPa
    wind         knots, and where it is from
    swell        meters
    visibility   kilometers
    sky          clear, cloud, fog, rain and so on

plain python, nothing to install, no key needed

    python harbor/weather.py
"""
import json
import urllib.request

LAT, LON = 62.01, -6.77

FORECAST = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
            "&current=temperature_2m,pressure_msl,wind_speed_10m,wind_direction_10m,weather_code,visibility"
            "&wind_speed_unit=kn&timezone=UTC") % (LAT, LON)
MARINE = ("https://marine-api.open-meteo.com/v1/marine?latitude=%s&longitude=%s"
          "&current=wave_height&timezone=UTC") % (LAT, LON)

COMPASS = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"]


def sky_of(code):
    """da weather code as a word i would actually write in da log"""
    if code == 0:
        return "clear"
    if code in (1, 2):
        return "some cloud"
    if code == 3:
        return "overcast"
    if code in (45, 48):
        return "fog"
    if code in (51, 53, 55, 56, 57):
        return "drizzle"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if code >= 95:
        return "thunder"
    return "cloud"


def swell_from_wind(knots):
    """if da buoy does not answer, a fair guess at da swell from da wind alone
    (a fully risen sea goes roughly with da square of da wind)"""
    return round(0.0055 * knots * knots, 1)


def _get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.load(r)["current"]


def read():
    """one reading of da harbor, as a dict, or None if da sea is not answering"""
    try:
        cur = _get(FORECAST)
    except Exception:
        return None
    knots = round(cur["wind_speed_10m"])
    reading = {
        "time_utc": cur["time"],
        "pressure_hpa": round(cur["pressure_msl"]),
        "wind_knots": knots,
        "wind_from": COMPASS[int((cur["wind_direction_10m"] + 22.5) // 45) % 8],
        "air_c": round(cur["temperature_2m"]),
        "visibility_km": round(cur["visibility"] / 1000.0) if cur.get("visibility") is not None else None,
        "sky": sky_of(int(cur.get("weather_code", 0))),
    }
    try:
        reading["swell_m"] = round(_get(MARINE)["wave_height"], 1)
        reading["swell_measured"] = True
    except Exception:
        reading["swell_m"] = swell_from_wind(knots)
        reading["swell_measured"] = False
    return reading


def log_line(r):
    """da reading da way it goes in da logbook"""
    bits = ["%s UTC" % r["time_utc"][11:], r["sky"], "%d hPa" % r["pressure_hpa"],
            "wind %d knots from da %s" % (r["wind_knots"], r["wind_from"]), "swell %.1f m" % r["swell_m"]]
    if r["visibility_km"] is not None:
        bits.append("visibility %d km" % r["visibility_km"])
    return ", ".join(bits)


if __name__ == "__main__":
    now = read()
    print(log_line(now) if now else "da sea is not answering, try again in five minutes")
