# EMA Ascension clips
Public promo clips for social posts. Generator source in generator/.

Generator v2 (16 Dec 2026): `cd generator && python3 make2.py <ids>` renders 1080x1920 clips.
Each clip runs on a beat timeline (hook, content drop, payoff, gold end card) and its music is cut to the same beats (music2.py).
Looks rotate by position in scripts.json (6 themes, 3 layouts per type, 4 hook animations, 5 scene transitions, 4 backgrounds, 12 music profiles).
Types supported: poll, tip, nobody. Needs playwright (chromium), numpy, scipy, ffmpeg.
