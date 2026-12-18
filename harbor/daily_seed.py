"""
da Daily Seed and da six character codes

everyone on earth gets da same shift each day, counted in UTC, so nobody can say
their waves were harder

a seed is one number
da same seed always makes da same waves, signal for signal
a six character code is that number written short enough to hand to a friend,
who then keeps da same shift and races your ghost

    python harbor/daily_seed.py                 today, its code and its first wave
    python harbor/daily_seed.py K7QF2M          da shift behind a code
"""
import datetime
import sys

ALPHABET = "23456789ABCDEFGHJKMNPQRSTVWXYZ"      # no 0 O 1 I L U, so a code survives being read out loud
CODE_LEN = 6
SPACE = len(ALPHABET) ** CODE_LEN                 # 729 million shifts
CHANNELS = "ASD"                                  # da three channels, and da keys that catch them


def mulberry32(seed):
    """a small fast generator that gives da same numbers on every machine, which is da entire point"""
    state = seed & 0xFFFFFFFF

    def rnd():
        nonlocal state
        state = (state + 0x6D2B79F5) & 0xFFFFFFFF
        t = state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return rnd


def daily_seed(day=None):
    """da seed for a UTC day, da same for everybody"""
    day = day or datetime.datetime.now(datetime.timezone.utc).date()
    n = day.year * 10000 + day.month * 100 + day.day
    n = ((n ^ 0x9E3779B9) * 2654435761) & 0xFFFFFFFF        # stirred, so neighbouring days are nothing alike
    return n % SPACE


def to_code(seed):
    seed %= SPACE
    out = ""
    for _ in range(CODE_LEN):
        out = ALPHABET[seed % len(ALPHABET)] + out
        seed //= len(ALPHABET)
    return out


def from_code(code):
    code = code.strip().upper()
    if len(code) != CODE_LEN or any(c not in ALPHABET for c in code):
        raise ValueError("that is not a harbor code")
    n = 0
    for c in code:
        n = n * len(ALPHABET) + ALPHABET.index(c)
    return n


def wave(seed, number):
    """wave `number` (from 1) of a shift, as a list of (seconds from da start of da wave, channel)
    later waves are longer and da signals come closer together"""
    rnd = mulberry32(seed * 131 + number * 7919)
    count = 10 + number * 3
    gap = max(0.28, 0.9 - number * 0.06)
    t, out, last = 0.0, [], None
    for _ in range(count):
        t += gap * (0.6 + rnd() * 0.8)
        ch = CHANNELS[int(rnd() * 3)]
        if ch == last and rnd() < 0.5:             # not too many in a row down one channel
            ch = CHANNELS[(CHANNELS.index(ch) + 1 + int(rnd() * 2)) % 3]
        out.append((round(t, 2), ch))
        last = ch
        if number >= 3 and rnd() < 0.12:           # from wave three, now and then two at once
            other = CHANNELS[(CHANNELS.index(ch) + 1 + int(rnd() * 2)) % 3]
            out.append((round(t, 2), other))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1:
        seed = from_code(sys.argv[1])
        print("code %s is shift %d" % (sys.argv[1].upper(), seed))
    else:
        seed = daily_seed()
        print("today in UTC is shift %d, code %s" % (seed, to_code(seed)))
    first = wave(seed, 1)
    print("wave 1 has %d signals over %.1f seconds" % (len(first), first[-1][0]))
    print("  " + "  ".join("%s@%.2f" % (ch, t) for t, ch in first[:10]) + "  ...")
