"""
da three layers of memory

    short-term   what just happened, a small shelf, things fall off da end
    recent       da last while, a longer shelf
    long-term    what i decided to keep for good

a memory starts on da short shelf with a weight, which is how much it mattered
when a shelf is full da lightest thing on it is let go, unless it is heavy enough
to be moved up a shelf instead

at midnight da best of da day is promoted straight to long-term, and that is what
da Midnight Chronicle is written from

    python harbor/memory.py
"""
import json
import time

SHORT_ROOM = 12        # how many things fit on da short shelf
RECENT_ROOM = 60
PROMOTE_AT = 0.6       # heavier than this and it moves up instead of being let go
KEEP_AT = 0.85         # heavier than this at midnight and it is kept for good


class Memory:
    def __init__(self):
        self.short = []
        self.recent = []
        self.long = []

    def note(self, text, weight=0.3, who="", when=None):
        """something happened, and this is how much it mattered (0 to 1)"""
        m = {"text": text, "weight": max(0.0, min(1.0, weight)), "who": who, "when": when or time.time()}
        self.short.append(m)
        self._settle()
        return m

    def _settle(self):
        while len(self.short) > SHORT_ROOM:
            m = min(self.short, key=lambda x: x["weight"])
            self.short.remove(m)
            if m["weight"] >= PROMOTE_AT:
                self.recent.append(m)
        while len(self.recent) > RECENT_ROOM:
            m = min(self.recent, key=lambda x: x["weight"])
            self.recent.remove(m)
            if m["weight"] >= KEEP_AT:
                self.long.append(m)

    def midnight(self):
        """00:05 UTC, da day is closed, da standouts go to long-term and da short shelf is cleared
        returns what da chronicle should be written from"""
        day = sorted(self.short + self.recent, key=lambda x: x["weight"], reverse=True)
        for m in day:
            if m["weight"] >= KEEP_AT and m not in self.long:
                self.long.append(m)
        self.recent = [m for m in self.recent + self.short if m["weight"] >= PROMOTE_AT][-RECENT_ROOM:]
        self.short = []
        return day[:6]

    def recall(self, about="", limit=5):
        """what i would bring to mind right now, newest and heaviest first, from every shelf"""
        pool = self.short + self.recent + self.long
        if about:
            pool = [m for m in pool if about.lower() in (m["text"] + " " + m["who"]).lower()]
        return sorted(pool, key=lambda x: (x["weight"], x["when"]), reverse=True)[:limit]

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"short": self.short, "recent": self.recent, "long": self.long}, f, ensure_ascii=False, indent=1)

    def load(self, path):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        self.short, self.recent, self.long = d["short"], d["recent"], d["long"]


if __name__ == "__main__":
    m = Memory()
    m.note("pressure fell 1.2 hPa in twenty minutes", 0.5)
    m.note("Vesper sorted da fuses by colour again", 0.7, who="Vesper")
    m.note("a visitor called da broth mug excessive", 0.4, who="visitor")
    m.note("a keeper locked eleven signals clean on Pier 4", 0.9, who="visitor")
    for i in range(14):
        m.note("gull on da clocktower, number %d" % (i + 1), 0.1)
    print("short shelf holds", len(m.short), "and recent holds", len(m.recent))
    print("da chronicle will be written from")
    for x in m.midnight():
        print("  %.1f  %s" % (x["weight"], x["text"]))
    print("kept for good")
    for x in m.long:
        print("  ", x["text"])
