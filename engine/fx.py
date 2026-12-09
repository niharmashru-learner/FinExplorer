"""finexplorer renderer: crypto explainers, 1080x1920 @ 30 fps, 90-120 s, English voice (Kokoro, offline).
Every script line carries a visual directive ("chain:5", "candles:range", "tx:Alice>Bob:0.1 BTC", ...) that is drawn
and animated while that line is spoken.  Local preview: python3 -m engine.fx --id FX-001 [--frames 5,20]"""
import os, sys, re, json, math, hashlib, argparse, subprocess, shutil, time, datetime as dt
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, ROOT)
os.environ.setdefault('BC_TTS_VOICE', 'am_michael'); os.environ.setdefault('BC_TTS_SPEED', '0.92')   # calm explainer voice
os.environ.setdefault('BC_MUSIC_GAIN', '0.36')                                                   # music well under the voice
from engine import audio

W, H, FPS = 1080, 1920, 30
FD = os.path.join(ROOT, 'assets', 'fonts')
BG1, BG2 = (8, 14, 30), (12, 28, 50)
ICE, MUTE, DIM = (232, 240, 252), (138, 156, 186), (60, 78, 108)
MINT, AMB, RED, BLUE, VIO = (64, 228, 170), (255, 186, 74), (255, 94, 98), (92, 150, 255), (170, 130, 255)
CARD, CARD2 = (18, 30, 54), (24, 40, 70)
CHANNEL = os.environ.get('FX_CHANNEL_NAME', 'finexplorer')
CX, CY = 540, 860                    # stage centre
_FC = {}


def F(name, size):
    k = (name, size)
    if k not in _FC:
        if name.startswith('sg'):          # Space Grotesk variable: sg, sgm, sgb
            f = ImageFont.truetype(os.path.join(FD, 'SpaceGrotesk.ttf'), size)
            f.set_variation_by_name({'sg': 'Regular', 'sgm': 'Medium', 'sgb': 'Bold'}[name])
        else:
            f = ImageFont.truetype(os.path.join(FD, {'bold': 'Inter-Bold.otf', 'semi': 'Inter-SemiBold.otf', 'med': 'Inter-Medium.otf'}[name]), size)
        _FC[k] = f
    return _FC[k]


_M = ImageDraw.Draw(Image.new('RGB', (8, 8)))
tw = lambda s, f: _M.textlength(s, font=f)
ease = lambda x: 1 - (1 - max(0.0, min(1.0, x))) ** 3
seg = lambda t, a, b: max(0.0, min(1.0, (t - a) / max(1e-6, b - a)))
plain = lambda s: re.sub(r'[{}]', '', s)
A = lambda c, a: tuple(c[:3]) + (int(max(0, min(1, a)) * 255),)


def wrap(text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        if cur and tw(plain(cur + ' ' + w), f) > maxw: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    out, open_ = [], False
    for l in lines:
        l2 = ('{' if open_ else '') + l; open_ = l2.count('{') > l2.count('}'); out.append(l2 + ('}' if open_ else ''))
    return out


def fit(text, name, maxw, maxh, smax, smin, lh=1.18):
    for s in range(smax, smin - 1, -2):
        f = F(name, s); ls = wrap(text, f, maxw)
        if len(ls) * s * lh <= maxh: return f, ls
    return F(name, smin), wrap(text, F(name, smin), maxw)


def rich(d, x, y, s, f, base=ICE, hi=MINT, a=1.0, center=True):
    x = x - tw(plain(s), f) / 2 if center else x
    for p in re.split(r'(\{[^}]*\})', s):
        if not p: continue
        q = p.strip('{}'); d.text((x, y), q, font=f, fill=A(hi if p.startswith('{') else base, a)); x += tw(q, f)


def ctext(d, x, y, s, f, col, a=1.0):
    d.text((x - tw(s, f) / 2, y), s, font=f, fill=A(col, a))


def card(d, x0, y0, x1, y1, a=1.0, fill=CARD, out=DIM, r=26, w=2):
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=A(fill, 0.92 * a), outline=A(out, a), width=w)


def check(d, x, y, s, col=MINT, a=1.0):
    d.line((x - s * 0.5, y, x - s * 0.12, y + s * 0.38, x + s * 0.55, y - s * 0.4), fill=A(col, a), width=max(3, int(s * 0.2)), joint='curve')


def cross(d, x, y, s, col=RED, a=1.0):
    w = max(3, int(s * 0.2)); d.line((x - s / 2, y - s / 2, x + s / 2, y + s / 2), fill=A(col, a), width=w); d.line((x - s / 2, y + s / 2, x + s / 2, y - s / 2), fill=A(col, a), width=w)


def num(n):
    return f'{n:,.0f}' if n >= 100 or float(n).is_integer() else (f'{n:,.4f}'.rstrip('0').rstrip('.'))


def rng_for(key):
    return np.random.default_rng(int(hashlib.md5(key.encode()).hexdigest()[:8], 16))


# ---------------- background ----------------
_BG = {}


def background(t=None):
    """Static base; with t, the chart grid drifts slowly and a few data particles float, so no frame is ever frozen."""
    if t is not None:
        im = background().copy(); d = ImageDraw.Draw(im, 'RGBA'); off = (t * 14) % 90
        for gy in range(-90, H + 90, 90): d.line((0, gy + off, W, gy + off), fill=(120, 170, 230, 16))
        r = rng_for('particles')
        for i in range(26):
            x0, y0, sp, sz = r.uniform(0, W), r.uniform(0, H), r.uniform(18, 45), r.uniform(3, 7)
            y = (y0 - t * sp) % H; x = x0 + 18 * math.sin(t * 0.6 + i)
            d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=A(MINT if i % 3 else BLUE, 0.35))
        return im
    if 'bg' not in _BG:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        img = np.zeros((H, W, 3), np.float32)
        for c in range(3): img[..., c] = BG1[c] * (1 - y) + BG2[c] * y
        glow = np.exp(-((x * 1.1) ** 2 + ((y - 0.45) * 2.4) ** 2) * 2.0)[..., None]
        img += glow * np.array([10, 40, 46], np.float32)
        img += np.random.default_rng(3).normal(0, 1.8, img.shape)
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')      # RGB + RGBA draw = real blending
        for gx in range(0, W + 1, 90): d.line((gx, 0, gx, H), fill=(120, 160, 220, 10))
        _BG['bg'] = im
    return _BG['bg']


# ======================= visuals =======================
# each: v_name(d, im, arg, e, u, t, key)  e = entrance 0..1, u = progress through the visual's lines 0..1, t = time
def v_text(d, im, arg, e, u, t, key):
    big, _, small = arg.partition('|')
    f, ls = fit(big, 'sgb', 900, 360, 150, 70, 1.05)
    h = len(ls) * f.size * 1.05; y = CY - h / 2 - 40 + (1 - e) * 40
    for l in ls: ctext(d, CX, y, l, f, ICE, e); y += f.size * 1.05
    if small:
        fs = F('semi', 44); w = tw(small, fs) + 60
        d.rounded_rectangle((CX - w / 2, y + 30, CX + w / 2, y + 110), 40, fill=A(MINT, 0.14 * e), outline=A(MINT, e), width=2)
        ctext(d, CX, y + 46, small, fs, MINT, ease(seg(e, 0.4, 1)))


def v_coin(d, im, arg, e, u, t, key):
    r = 230 * (0.7 + 0.3 * e); sq = abs(math.cos(t * 1.4)) * 0.85 + 0.15
    col = AMB if arg.upper() in ('BTC', 'BITCOIN') else VIO if arg.upper() in ('ETH', 'ETHER') else MINT
    for k in range(3):
        rr = r + 40 + k * 40 + (t * 30) % 40
        d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), outline=A(col, 0.18 * e * (1 - k / 3)), width=3)
    d.ellipse((CX - r * sq, CY - r, CX + r * sq, CY + r), fill=A(col, e), outline=A(ICE, e * 0.6), width=6)
    d.ellipse((CX - r * sq * 0.82, CY - r * 0.82, CX + r * sq * 0.82, CY + r * 0.82), outline=A((255, 255, 255), 0.35 * e), width=4)
    if sq > 0.5:
        f = F('sgb', int(130 * sq)); s = {'BTC': 'BTC', 'ETH': 'ETH'}.get(arg.upper(), arg[:4].upper())
        ctext(d, CX, CY - 80, s, f, (20, 20, 30), e)


def _block(d, x, y, w, h, n, a, col=BLUE, bad=False):
    card(d, x, y, x + w, y + h, a, fill=CARD2, out=RED if bad else col, w=3)
    d.rectangle((x + 3, y + 3, x + w - 3, y + 40), fill=A(RED if bad else col, 0.25 * a))
    f = F('sgb', 30); d.text((x + 16, y + 6), f'Block {n}', font=f, fill=A(ICE, a))
    fm = F('med', 22)
    h1 = hashlib.sha1(f'{n}{bad}'.encode()).hexdigest()
    for i in range(3): d.rounded_rectangle((x + 16, y + 56 + i * 30, x + w - 16 - (i * 30), y + 72 + i * 30), 6, fill=A(MUTE, 0.35 * a))
    d.text((x + 16, y + h - 40), ('#' + h1[:6]) if not bad else 'changed!', font=fm, fill=A(RED if bad else MINT, a))


def v_chain(d, im, arg, e, u, t, key):
    brk = arg == 'break'; n = 5 if brk else max(2, min(6, int(arg or 5)))
    bw, bh, gap = 160, 200, 40; total = n * bw + (n - 1) * gap; x0 = CX - total / 2; y = CY - bh / 2
    shown = n if brk else min(n, 1 + int((n - 1) * ease(u * 1.6 + e * 0.2)))
    bad_at = 2; broke = brk and u > 0.15
    for i in range(n):
        a = ease(seg(e * n - i * 0.6, 0, 1)) if not brk else e
        if i >= shown: continue
        x = x0 + i * (bw + gap)
        if i > 0:
            lx0, lx1 = x - gap, x; red = broke and i >= bad_at + 1 and i == bad_at + 1
            d.line((lx0 + 4, y + bh / 2, lx1 - 4, y + bh / 2), fill=A(RED if (broke and i > bad_at) else MINT, a), width=6)
            if broke and i == bad_at + 1: cross(d, (lx0 + lx1) / 2, y + bh / 2 - 34, 34, RED, ease(seg(u, 0.15, 0.35)))
        _block(d, x, y + math.sin(t * 2 + i) * 4, bw, bh, 800 + i, a, bad=broke and i == bad_at)
    fs = F('semi', 36)
    if brk and broke: ctext(d, CX, y + bh + 70, 'Edit one block, every later link breaks', fs, RED, ease(seg(u, 0.2, 0.4)))
    else: ctext(d, CX, y + bh + 70, 'Each block stores the previous fingerprint', fs, MUTE, e)


def v_block(d, im, arg, e, u, t, key):
    x0, y0, x1, y1 = 170, CY - 330, 910, CY + 330
    card(d, x0, y0 + (1 - e) * 40, x1, y1 + (1 - e) * 40, e, fill=CARD2, out=BLUE, w=3)
    rows = [('Previous hash', '00000a3f...9c21', MUTE), ('Transactions', 'Alice → Bob  0.10\nCarol → Dan  2.50\nEve → Frank  0.03', ICE),
            ('Time', '2026-12-09 10:42', MUTE), ('This block\'s hash', '00000b7e...41fd', MINT)]
    y = y0 + 40 + (1 - e) * 40
    for i, (k, v, col) in enumerate(rows):
        a = ease(seg(u * 1.4 + e * 0.3, i * 0.2, i * 0.2 + 0.25))
        d.text((x0 + 40, y), k, font=F('semi', 30), fill=A(MUTE, a)); y += 44
        for ln in v.split('\n'): d.text((x0 + 40, y), ln, font=F('sgm', 40), fill=A(col, a)); y += 52
        y += 24


def v_network(d, im, arg, e, u, t, key):
    r = rng_for('net'); n = 14; pts = []
    for i in range(n):
        ang = i / n * 2 * math.pi + 0.3; rad = 300 + 80 * math.sin(i * 2.3)
        pts.append((CX + rad * math.cos(ang), CY + rad * 0.95 * math.sin(ang)))
    for i in range(n):
        for j in (i + 1, i + 3, i + 5):
            j %= n; d.line((pts[i], pts[j]), fill=A(BLUE, 0.25 * e), width=2)
    for k in range(6):                                                  # messages travelling
        i = (k * 5 + int(t * 1.2)) % n; j = (i + 3) % n; f_ = (t * 1.2 + k * 0.37) % 1
        x = pts[i][0] + (pts[j][0] - pts[i][0]) * f_; y = pts[i][1] + (pts[j][1] - pts[i][1]) * f_
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=A(MINT, e))
    for i, (x, y) in enumerate(pts):
        a = ease(seg(e * 2 - i / n, 0, 1))
        d.rounded_rectangle((x - 34, y - 26, x + 34, y + 26), 10, fill=A(CARD2, a), outline=A(MINT if (int(t * 2) + i) % 5 == 0 else BLUE, a), width=3)
        for k in range(3): d.line((x - 20, y - 12 + k * 12, x + 20, y - 12 + k * 12), fill=A(MUTE, 0.6 * a), width=3)
    ctext(d, CX, CY - 30, 'same', F('sgb', 46), ICE, e); ctext(d, CX, CY + 22, 'record', F('sgb', 46), ICE, e)


def _wallet(d, x, y, label, a, col=BLUE):
    card(d, x - 150, y - 100, x + 150, y + 100, a, fill=CARD2, out=col, w=3)
    d.rounded_rectangle((x + 60, y - 30, x + 150, y + 30), 14, fill=A(col, 0.35 * a))
    d.ellipse((x + 85, y - 10, x + 105, y + 10), fill=A(ICE, a))
    ctext(d, x - 30, y - 60, label, F('sgb', 40), ICE, a)
    d.text((x - 125, y + 20), '0x' + hashlib.md5(label.encode()).hexdigest()[:6] + '…', font=F('med', 26), fill=A(MUTE, a))


def v_tx(d, im, arg, e, u, t, key):
    parts = arg.split(':'); who = parts[0].split('>'); amt = parts[1] if len(parts) > 1 else ''
    a_, b_ = (who + ['?'])[:2]; xa, xb, y = 230, 850, CY
    _wallet(d, xa, y, a_, e); _wallet(d, xb, y, b_, e, MINT)
    p = ease(seg(u * 1.3, 0.1, 0.8)); x = xa + (xb - xa) * p; yy = y - 230 * math.sin(math.pi * p)
    d.ellipse((x - 46, yy - 46, x + 46, yy + 46), fill=A(AMB, e), outline=A(ICE, e), width=3)
    if amt:
        f = F('sgb', 42); w = tw(amt, f) + 40
        d.rounded_rectangle((x - w / 2, yy - 120, x + w / 2, yy - 60), 30, fill=A(CARD, e), outline=A(AMB, e), width=2); ctext(d, x, yy - 113, amt, f, AMB, e)
    if p >= 1:
        k = ease(seg(u * 1.3, 0.8, 1.0)); d.ellipse((xb - 40, y + 130, xb + 40, y + 210), fill=A(MINT, k)); check(d, xb, y + 170, 36, (10, 40, 30), k)
        ctext(d, CX, y + 260, 'Verified by the network', F('semi', 36), MINT, k)


def v_count(d, im, arg, e, u, t, key):
    n, _, label = arg.partition('|'); n = float(n)
    v = n * ease(min(1, u * 1.8 + 0.05)) if n > 100 else n
    f, _ = fit(num(v), 'sgb', 960, 200, 170, 80)
    ctext(d, CX, CY - 120 + (1 - e) * 30, num(v), f, AMB, e)
    ctext(d, CX, CY + 90, label, F('semi', 46), ICE, e)
    d.line((CX - 200, CY + 70, CX + 200, CY + 70), fill=A(AMB, 0.5 * e), width=3)


def v_halving(d, im, arg, e, u, t, key):
    vals = [(2009, 50), (2012, 25), (2016, 12.5), (2020, 6.25), (2024, 3.125), (2028, 1.5625)]
    x0, base, bw, gap, maxh = 110, CY + 280, 118, 36, 560
    for i, (yr, v) in enumerate(vals):
        a = ease(seg(u * 1.5 + e * 0.3, i * 0.15, i * 0.15 + 0.2)); hh = maxh * v / 50 * a
        x = x0 + i * (bw + gap); col = AMB if yr <= 2024 else MUTE
        d.rounded_rectangle((x, base - hh, x + bw, base), 12, fill=A(col, (0.9 if yr != 2028 else 0.4) * e))
        ctext(d, x + bw / 2, base - hh - 56, num(v), F('sgb', 38), ICE, a)
        ctext(d, x + bw / 2, base + 18, str(yr) + ('*' if yr == 2028 else ''), F('semi', 30), MUTE, a)
    ctext(d, CX, CY - 430, 'New BTC per block', F('sgb', 50), ICE, e)
    ctext(d, CX, base + 70, '* expected', F('med', 26), MUTE, e)


def _candles(mode, n=22, key='c'):
    r = rng_for(key + mode); o = 100.0; out = []
    drift = {'up': 1.6, 'down': -1.6, 'range': 0, 'breakout': 0.0}.get(mode, 0.3)
    for i in range(n):
        if mode == 'range':
            target = 100 + 12 * math.sin(i * 0.9); c = o + (target - o) * 0.7 + r.normal(0, 1.2)
            c = min(111, max(89, c))
        elif mode == 'breakout':
            c = (100 + 10 * math.sin(i * 0.9) + r.normal(0, 1)) if i < 15 else o + 3.2 + r.normal(0, 1)
            if i < 15: c = min(109, max(91, c))
        else: c = o + drift + r.normal(0, 2.4)
        hi = max(o, c) + abs(r.normal(0, 1.6)); lo = min(o, c) - abs(r.normal(0, 1.6)); out.append((o, hi, lo, c)); o = c
    return out


def v_candles(d, im, arg, e, u, t, key):
    mode = arg or 'up'
    if mode in ('one', 'green', 'red', 'wick'):
        up = mode != 'red'; o, c, hi, lo = (40, 75, 92, 25) if up else (75, 40, 92, 25)
        sc = lambda v: CY + 320 - v * 6.4; x = CX; col = MINT if up else RED
        d.line((x, sc(hi), x, sc(lo)), fill=A(col, e), width=8)
        d.rectangle((x - 90, sc(max(o, c)), x + 90, sc(min(o, c))), fill=A(col, e))
        labels = [('High', hi), ('Low', lo)] if mode == 'wick' else [('Close' if up else 'Open', max(o, c)), ('Open' if up else 'Close', min(o, c))]
        if mode == 'one': labels = [('High', hi), ('Close', c), ('Open', o), ('Low', lo)]
        for i, (lab, v) in enumerate(labels):
            a = ease(seg(u * 1.5 + e * 0.2, i * 0.2, i * 0.2 + 0.3)); y = sc(v)
            d.line((x + 110, y, x + 220, y), fill=A(ICE, a), width=3); d.text((x + 235, y - 26), lab, font=F('sgb', 44), fill=A(ICE, a))
        if mode == 'wick':
            for v in (hi, lo): d.ellipse((x - 18, sc(v) - 18, x + 18, sc(v) + 18), outline=A(AMB, e), width=4)
        ctext(d, CX, CY - 470, {'green': 'Green: closed higher', 'red': 'Red: closed lower', 'wick': 'Wicks: highest and lowest', 'one': 'One candle = one time period'}[mode], F('sgb', 46), ICE, e)
        return
    cs = _candles(mode, key=key); n = len(cs); vals = [v for c in cs for v in c[1:3]]; lo_, hi_ = min(vals), max(vals)
    x0, x1, y0, y1 = 90, 990, CY - 380, CY + 330; sc = lambda v: y1 - (v - lo_) / (hi_ - lo_ + 1e-6) * (y1 - y0)
    d.rounded_rectangle((60, y0 - 50, 1020, y1 + 50), 26, fill=A(CARD, 0.6 * e))
    shown = max(1, int(n * min(1, 0.25 + u * 1.2)))
    for i, (o, hi, lo, c) in enumerate(cs[:shown]):
        x = x0 + (i + 0.5) * (x1 - x0) / n; col = MINT if c >= o else RED
        d.line((x, sc(hi), x, sc(lo)), fill=A(col, e), width=3)
        d.rectangle((x - 13, sc(max(o, c)), x + 13, sc(min(o, c)) + 2), fill=A(col, e))
    if mode in ('range', 'breakout'):
        for v, lab, col in ((110 if mode == 'range' else 108, 'Resistance', RED), (90 if mode == 'range' else 92, 'Support', MINT)):
            y = sc(v); k = ease(seg(u, 0.15, 0.4))
            for xx in range(80, 1000, 34): d.line((xx, y, xx + 18, y), fill=A(col, k), width=4)
            d.text((86, y - 46 if lab == 'Resistance' else y + 8), lab, font=F('sgb', 34), fill=A(col, k))
        if mode == 'breakout' and shown > 15:
            ctext(d, CX, y0 - 120, 'Breakout: old ceiling, new floor', F('sgb', 44), AMB, e)


def _series(mode, n=90):
    r = rng_for('line' + mode); xs = np.linspace(0, 1, n)
    if mode == 'up': y = 0.2 + 0.6 * xs + r.normal(0, 0.03, n).cumsum() * 0.3
    elif mode == 'down': y = 0.85 - 0.6 * xs + r.normal(0, 0.03, n).cumsum() * 0.3
    elif mode == 'flat': y = 0.5 + r.normal(0, 0.004, n)
    elif mode == 'depeg': y = 0.5 + r.normal(0, 0.004, n); y[55:70] -= np.sin(np.linspace(0, np.pi, 15)) * 0.22
    elif mode == 'supply': y = 0.1 + 0.75 * (1 - np.exp(-4 * xs))
    elif mode == 'cycle': y = 0.45 + 0.3 * np.sin(xs * 4 * math.pi - 1) * (0.6 + 0.6 * xs) + xs * 0.1
    elif mode == 'rug': y = np.where(xs < 0.6, 0.15 + 0.7 * (xs / 0.6) ** 2.2, 0.85 - (xs - 0.6) * 2.0).clip(0.05, 1) + r.normal(0, 0.01, n)
    elif mode == 'liquidation': y = 0.6 + 0.04 * np.sin(xs * 20) - np.where(xs > 0.5, (xs - 0.5) * 0.5, 0) + r.normal(0, 0.008, n)
    elif mode == 'unlock': y = 0.65 + 0.05 * np.sin(xs * 12) - 0.12 * ((xs > 0.35).astype(float) + (xs > 0.7).astype(float)) + r.normal(0, 0.01, n)
    elif mode == 'dca': y = 0.5 + 0.25 * np.sin(xs * 3 * math.pi) + r.normal(0, 0.015, n)
    else: y = 0.5 + np.cumsum(r.normal(0, 0.045, n)); y = 0.15 + 0.7 * (y - y.min()) / (np.ptp(y) + 1e-6)
    return xs, np.clip(y, 0.02, 0.98)


def v_line(d, im, arg, e, u, t, key):
    mode = arg or 'volatile'; xs, ys = _series(mode)
    x0, x1, y0, y1 = 90, 990, CY - 360, CY + 300
    d.rounded_rectangle((60, y0 - 60, 1020, y1 + 60), 26, fill=A(CARD, 0.6 * e))
    k = min(1, 0.15 + u * 1.3); n = max(2, int(len(xs) * k))
    pts = [(x0 + x * (x1 - x0), y1 - y * (y1 - y0)) for x, y in zip(xs[:n], ys[:n])]
    col = {'down': RED, 'rug': AMB, 'liquidation': AMB, 'depeg': AMB, 'flat': MINT, 'supply': AMB}.get(mode, MINT if ys[-1] >= ys[0] else RED)
    poly = pts + [(pts[-1][0], y1), (pts[0][0], y1)]
    d.polygon(poly, fill=A(col, 0.12 * e)); d.line(pts, fill=A(col, e), width=6, joint='curve')
    hx, hy = pts[-1]; d.ellipse((hx - 12, hy - 12, hx + 12, hy + 12), fill=A(ICE, e))
    lab = F('sgb', 38)
    if mode in ('flat', 'depeg'):
        y = y1 - 0.5 * (y1 - y0); [d.line((xx, y, xx + 16, y), fill=A(MUTE, e), width=3) for xx in range(80, 1000, 30)]; d.text((x1 - 70, y - 50), '$1', font=lab, fill=A(ICE, e))
        if mode == 'depeg' and n > 60: ctext(d, CX, y0 - 40, 'Lost the peg', lab, RED, e)
    if mode == 'supply':
        y = y1 - 0.88 * (y1 - y0); [d.line((xx, y, xx + 16, y), fill=A(AMB, e), width=3) for xx in range(80, 1000, 30)]; d.text((x0, y - 52), '21 million cap', font=lab, fill=A(AMB, e))
    if mode == 'liquidation':
        y = y1 - 0.47 * (y1 - y0); [d.line((xx, y, xx + 16, y), fill=A(RED, e), width=4) for xx in range(80, 1000, 30)]; d.text((x0, y + 10), 'Liquidation price', font=lab, fill=A(RED, e))
        if hy >= y - 2: ctext(d, CX, y0 - 40, 'Position closed', lab, RED, e)
    if mode == 'unlock':
        for xv in (0.35, 0.7):
            if k > xv:
                x = x0 + xv * (x1 - x0); d.line((x, y0, x, y1), fill=A(VIO, e), width=3); d.text((x + 8, y0 + 4), 'unlock', font=F('semi', 30), fill=A(VIO, e))
    if mode == 'dca':
        for i in range(0, n, 10):
            x, y = pts[i]; d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=A(AMB, e), outline=A(ICE, e), width=2)
        d.text((x0, y0 - 46), 'Same amount, every week', font=lab, fill=A(AMB, e))
    if mode == 'rug' and k > 0.62: ctext(d, CX, y0 - 40, 'Creators sell, price collapses', lab, RED, e)


def _pairs(arg):
    out = []
    for p in arg.split(','):
        k, _, v = p.partition('='); out.append((k.strip(), float(v or 0)))
    return out


def v_bars(d, im, arg, e, u, t, key):
    ps = _pairs(arg); mx = max(v for _, v in ps) or 1; n = len(ps); top = CY - 60 * n - 40
    for i, (k, v) in enumerate(ps):
        a = ease(seg(u * 1.5 + e * 0.3, i * 0.18, i * 0.18 + 0.3)); y = top + i * 150
        d.text((100, y), k, font=F('sgb', 40), fill=A(ICE, e))
        wv = 700 * v / mx * a; col = [MINT, AMB, BLUE, VIO, RED][i % 5]
        d.rounded_rectangle((100, y + 56, 100 + max(20, wv), y + 110), 14, fill=A(col, e))


def v_pie(d, im, arg, e, u, t, key):
    ps = _pairs(arg); tot = sum(v for _, v in ps) or 1; r = 250; cx, cy = CX, CY - 120; start = -90
    for i, (k, v) in enumerate(ps):
        sweep = 360 * v / tot * ease(min(1, u * 1.6 + e * 0.3)); col = [MINT, AMB, BLUE, VIO, RED][i % 5]
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start, start + sweep, fill=A(col, e)); start += 360 * v / tot
    d.ellipse((cx - 140, cy - 140, cx + 140, cy + 140), fill=A(BG1, 1))
    for i, (k, v) in enumerate(ps):
        y = cy + r + 60 + i * 58; col = [MINT, AMB, BLUE, VIO, RED][i % 5]
        d.rounded_rectangle((220, y, 260, y + 40), 8, fill=A(col, e)); d.text((280, y - 2), f'{k}', font=F('semi', 40), fill=A(ICE, e))
        d.text((780, y - 2), f'{v / tot * 100:.0f}%', font=F('sgb', 40), fill=A(ICE, e))


def v_compare(d, im, arg, e, u, t, key):
    L, _, R = arg.partition('|')
    for side, txt in ((0, L), (1, R)):
        it = [x.strip() for x in txt.split(';') if x.strip()]; x0 = 60 + side * 500; col = BLUE if side == 0 else MINT
        a = ease(seg(e * 1.4 - side * 0.3, 0, 1)); y0 = CY - 360 + (1 - a) * 40
        card(d, x0, y0, x0 + 460, CY + 360, a, fill=CARD2, out=col, w=3)
        f, ls = fit(it[0] if it else '', 'sgb', 400, 140, 50, 34)
        yy = y0 + 40
        for l in ls: d.text((x0 + 30, yy), l, font=f, fill=A(col, a)); yy += f.size * 1.15
        yy += 30
        for j, s in enumerate(it[1:]):
            b = ease(seg(u * 1.4 + e * 0.2, 0.15 + j * 0.15 + side * 0.08, 0.35 + j * 0.15 + side * 0.08))
            fb, lb = fit(s, 'semi', 360, 150, 38, 28, 1.2)
            d.ellipse((x0 + 30, yy + 12, x0 + 46, yy + 28), fill=A(col, b))
            for l in lb: d.text((x0 + 64, yy), l, font=fb, fill=A(ICE, b)); yy += fb.size * 1.2
            yy += 26


def v_list(d, im, arg, e, u, t, key):
    it = [x.strip() for x in arg.split(';') if x.strip()]; n = len(it); top = CY - n * 75
    for i, s in enumerate(it):
        a = ease(seg(u * 1.4 + e * 0.25, i * 0.16, i * 0.16 + 0.25)); y = top + i * 150 + (1 - a) * 30
        card(d, 90, y, 990, y + 120, a, fill=CARD2, out=DIM)
        d.ellipse((120, y + 30, 180, y + 90), fill=A(MINT, a)); check(d, 150, y + 60, 26, (10, 40, 30), a)
        f, ls = fit(s, 'sgm', 760, 100, 46, 30, 1.1)
        yy = y + 60 - len(ls) * f.size * 1.1 / 2
        for l in ls: d.text((210, yy), l, font=f, fill=A(ICE, a)); yy += f.size * 1.1


def v_warn(d, im, arg, e, u, t, key):
    p = 1 + 0.04 * math.sin(t * 5); s = 230 * p * (0.6 + 0.4 * e); cy = CY - 170
    pts = [(CX, cy - s * 0.9), (CX + s, cy + s * 0.75), (CX - s, cy + s * 0.75)]
    d.polygon(pts, fill=A(AMB, e)); d.line(pts + [pts[0]], fill=A(ICE, 0.5 * e), width=4)
    ctext(d, CX, cy - s * 0.35, '!', F('sgb', int(s * 0.9)), (30, 20, 10), e)
    f, ls = fit(arg, 'sgb', 900, 260, 64, 40, 1.12); y = CY + 160
    for l in ls: ctext(d, CX, y, l, f, ICE, ease(seg(e, 0.3, 1))); y += f.size * 1.12


def v_scale(d, im, arg, e, u, t, key):
    a_, _, b_ = arg.partition('|'); tilt = math.sin(t * 1.3) * 0.06
    d.line((CX, CY - 260, CX, CY + 300), fill=A(MUTE, e), width=10); d.rectangle((CX - 120, CY + 300, CX + 120, CY + 330), fill=A(MUTE, e))
    lx, ly = CX - 330, CY - 220 + 330 * math.sin(tilt); rx, ry = CX + 330, CY - 220 - 330 * math.sin(tilt)
    d.line((lx, ly, rx, ry), fill=A(ICE, e), width=8); d.ellipse((CX - 18, CY - 238, CX + 18, CY - 202), fill=A(ICE, e))
    for x, y, txt, col in ((lx, ly, a_, AMB), (rx, ry, b_, MINT)):
        d.line((x, y, x - 110, y + 220), fill=A(MUTE, e), width=3); d.line((x, y, x + 110, y + 220), fill=A(MUTE, e), width=3)
        d.chord((x - 150, y + 150, x + 150, y + 290), 0, 180, fill=A(col, e))
        f, ls = fit(txt, 'sgb', 300, 120, 42, 28)
        for i, l in enumerate(ls): ctext(d, x, y + 300 + i * f.size * 1.15, l, f, ICE, e)


def v_gauge(d, im, arg, e, u, t, key):
    v = float(arg or 50); r = 330; cx, cy = CX, CY + 120
    for i in range(60):
        a0 = 180 + i * 3; col = tuple(int(RED[c] + (MINT[c] - RED[c]) * i / 59) for c in range(3))
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 3.2, fill=A(col, e), width=60)
    vv = v * ease(min(1, u * 1.5 + e * 0.4)) + math.sin(t * 3) * 1.5; ang = math.radians(180 + vv * 1.8)
    d.line((cx, cy, cx + (r - 70) * math.cos(ang), cy + (r - 70) * math.sin(ang)), fill=A(ICE, e), width=12)
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=A(ICE, e))
    d.text((cx - r - 10, cy + 30), 'Fear', font=F('sgb', 44), fill=A(RED, e)); d.text((cx + r - 110, cy + 30), 'Greed', font=F('sgb', 44), fill=A(MINT, e))
    lab = 'Extreme fear' if v < 25 else 'Fear' if v < 45 else 'Neutral' if v < 56 else 'Greed' if v < 75 else 'Extreme greed'
    ctext(d, cx, cy + 120, lab, F('sgb', 64), AMB, e)


def v_book(d, im, arg, e, u, t, key):
    r = rng_for('book'); mid = CY; rows = 7
    d.text((100, CY - 480), 'Sell orders (asks)', font=F('sgb', 38), fill=A(RED, e)); d.text((100, CY + 420), 'Buy orders (bids)', font=F('sgb', 38), fill=A(MINT, e))
    eat = ease(seg(u, 0.2, 0.8))
    for i in range(rows):
        a = ease(seg(e * 1.5 - i * 0.08, 0, 1)); size = 0.3 + 0.7 * r.random()
        y = mid - 70 - i * 56; gone = i < int(eat * 4)
        d.rounded_rectangle((540, y - 20, 540 + 420 * size, y + 20), 8, fill=A(RED, (0.15 if gone else 0.55) * a))
        d.text((110, y - 22), f'{100.0 + 0.5 * (i + 1):.2f}', font=F('sgm', 36), fill=A(MUTE if gone else ICE, a))
        y2 = mid + 70 + i * 56; size2 = 0.3 + 0.7 * r.random()
        d.rounded_rectangle((540, y2 - 20, 540 + 420 * size2, y2 + 20), 8, fill=A(MINT, 0.55 * a))
        d.text((110, y2 - 22), f'{100.0 - 0.5 * (i + 1):.2f}', font=F('sgm', 36), fill=A(ICE, a))
    d.line((90, mid, 990, mid), fill=A(AMB, e), width=3); ctext(d, CX, mid - 26, 'price', F('semi', 34), AMB, e)


def v_layers(d, im, arg, e, u, t, key):
    l1, _, l2 = arg.partition('|')
    d.rounded_rectangle((110, CY + 120, 970, CY + 330), 30, fill=A(BLUE, 0.35 * e), outline=A(BLUE, e), width=4)
    ctext(d, CX, CY + 190, l1 or 'Layer 1', F('sgb', 56), ICE, e)
    if l2:
        a = ease(seg(e * 1.3, 0.3, 1)); y = CY - 280
        d.rounded_rectangle((170, y, 910, y + 190), 30, fill=A(MINT, 0.25 * a), outline=A(MINT, a), width=4)
        ctext(d, CX, y + 64, l2, F('sgb', 52), ICE, a)
        for k in range(10):                                         # many small transactions -> one bundle
            ph = (t * 0.7 + k * 0.1) % 1; x = 200 + k * 70; yy = y - 160 + ph * 150
            d.ellipse((x - 10, yy - 10, x + 10, yy + 10), fill=A(AMB, a * (1 - ph)))
        ph = (t * 0.5) % 1; yb = y + 200 + ph * 100
        d.rounded_rectangle((CX - 70, yb, CX + 70, yb + 50), 12, fill=A(AMB, a * (1 - ph * 0.6))); ctext(d, CX, yb + 6, 'bundle', F('semi', 28), (30, 20, 10), a)
    else:
        for k in range(14):
            x = 160 + (k * 61 + t * 60) % 760; d.rounded_rectangle((x, CY - 40, x + 40, CY + 0), 8, fill=A(AMB, e))
        ctext(d, CX, CY - 150, 'Limited space per block', F('semi', 40), MUTE, e)


def v_formula(d, im, arg, e, u, t, key):
    k = ease(min(1, u * 1.6 + e * 0.4)); n = max(1, int(len(arg) * k)); s = arg[:n]
    f, ls = fit(arg, 'sgb', 940, 420, 86, 50, 1.15)
    full = ' '.join(ls); y = CY - len(ls) * f.size * 1.15 / 2 - 60; shown = 0
    card(d, 60, CY - 300, 1020, CY + 240, e, fill=CARD, out=AMB, w=3)
    for l in ls:
        part = l[:max(0, n - shown)]; shown += len(l) + 1
        x = CX - tw(l, f) / 2; d.text((x, y), part, font=f, fill=A(ICE, e))
        if '=' in part:
            i = part.index('='); d.text((x + tw(part[:i], f), y), '=', font=f, fill=A(AMB, e))
        y += f.size * 1.15


def v_lever(d, im, arg, e, u, t, key):
    lev = float(arg or 10); grow = ease(min(1, u * 1.6 + e * 0.3))
    d.rounded_rectangle((120, CY - 400, 320, CY - 260), 18, fill=A(MINT, e)); ctext(d, 220, CY - 372, '$100', F('sgb', 52), (10, 30, 25), e)
    ctext(d, 220, CY - 240, 'your money', F('semi', 30), MUTE, e)
    wbig = 200 + 560 * min(1, lev / 10) * grow
    d.rounded_rectangle((120, CY - 140, 120 + wbig, CY + 20), 18, fill=A(AMB, e))
    d.text((150, CY - 112), f'${100 * lev:,.0f} position', font=F('sgb', 48), fill=A((30, 20, 10), e))
    ctext(d, CX, CY + 60, f'{lev:g}x leverage', F('sgb', 60), ICE, e)
    pct = 100 / lev; x0, x1, y = 120, 960, CY + 260
    d.rounded_rectangle((x0, y, x1, y + 40), 20, fill=A(CARD2, e))
    xm = x0 + (x1 - x0) * min(1, pct / 20); d.rounded_rectangle((x0, y, xm, y + 40), 20, fill=A(RED, e))
    d.text((x0, y + 60), f'About {pct:g}% against you = wiped out', font=F('sgb', 42), fill=A(RED, e))


def v_mine(d, im, arg, e, u, t, key):
    r = rng_for('mine'); found = u > 0.55; rows = 9
    ctext(d, CX, CY - 480, 'Guessing a valid hash', F('sgb', 48), ICE, e)
    for i in range(rows):
        y = CY - 380 + i * 82
        if found and i == rows // 2:
            card(d, 80, y - 10, 1000, y + 66, e, fill=(20, 60, 50), out=MINT, w=3)
            d.text((110, y + 2), '0000000' + hashlib.sha1(b'win').hexdigest()[:17], font=F('sgm', 44), fill=A(MINT, e)); check(d, 960, y + 28, 30, MINT, e)
            continue
        h = hashlib.sha1(f'{int(t * 12)}-{i}'.encode()).hexdigest()[:24]
        d.text((110, y + 2), h, font=F('sgm', 44), fill=A(MUTE, e * (0.35 if found else 0.8)))
    ctext(d, CX, CY + 400, f'{int(1e12 * (t % 7 + 1)):,} guesses' if not found else 'Found it: block added', F('sgb', 42), AMB if not found else MINT, e)


def v_stake(d, im, arg, e, u, t, key):
    d.rounded_rectangle((CX - 260, CY - 120, CX + 260, CY + 300), 40, fill=A(CARD2, e), outline=A(VIO, e), width=5)
    d.ellipse((CX - 80, CY - 10, CX + 80, CY + 150), outline=A(VIO, e), width=10)
    d.rectangle((CX - 12, CY + 60, CX + 12, CY + 120), fill=A(VIO, e))
    n = int(1 + 6 * ease(min(1, u * 1.5 + e * 0.3)))
    for k in range(n):
        y = CY - 170 - k * 34; d.ellipse((CX - 110, y - 26, CX + 110, y + 26), fill=A(AMB, e), outline=A(ICE, 0.4 * e), width=3)
    ctext(d, CX, CY + 360, 'Coins locked as a deposit', F('sgb', 46), ICE, e)


def v_contract(d, im, arg, e, u, t, key):
    x0, y0, x1, y1 = CX - 280, CY - 420, CX + 280, CY + 380
    card(d, x0, y0, x1, y1, e, fill=CARD2, out=BLUE, w=4)
    d.rounded_rectangle((x0 + 40, y0 + 40, x1 - 40, y0 + 400), 20, fill=A(BG1, e))
    for i, (k, col) in enumerate((('IF  payment received', AMB), ('THEN  deliver', MINT))):
        a = ease(seg(u * 1.5 + e * 0.3, 0.1 + i * 0.3, 0.4 + i * 0.3))
        d.text((x0 + 70, y0 + 90 + i * 140), k, font=F('sgb', 46), fill=A(col, a))
    ph = seg(u, 0.05, 0.35); yc = y0 - 120 + ph * 220
    if ph < 1: d.ellipse((x1 - 140, yc, x1 - 80, yc + 60), fill=A(AMB, e))
    d.rounded_rectangle((x1 - 150, y0 + 420, x1 - 70, y0 + 450), 8, fill=A(MUTE, e))
    k = ease(seg(u, 0.6, 0.85))
    d.rounded_rectangle((CX - 120, y1 - 200 + (1 - k) * -80, CX + 120, y1 - 60), 20, fill=A(MINT, k)); ctext(d, CX, y1 - 160, 'Done', F('sgb', 50), (10, 30, 25), k)
    ctext(d, CX, y1 + 40, 'Smart contract', F('sgb', 50), ICE, e)


def v_keys(d, im, arg, e, u, t, key):
    for i, (title, sub, col, secret) in enumerate((('Public key', 'Share it: your address', MINT, False), ('Private key', 'Never share: signs payments', RED, True))):
        a = ease(seg(e * 1.4 - i * 0.35, 0, 1)); y0 = CY - 400 + i * 440
        card(d, 90, y0, 990, y0 + 380, a, fill=CARD2, out=col, w=4)
        d.text((140, y0 + 40), title, font=F('sgb', 60), fill=A(col, a)); d.text((140, y0 + 120), sub, font=F('semi', 38), fill=A(ICE, a))
        s = ('bc1q' + hashlib.sha1(b'pub').hexdigest()[:26]) if not secret else ('•' * 24)
        d.rounded_rectangle((140, y0 + 210, 940, y0 + 300), 16, fill=A(BG1, a)); d.text((170, y0 + 228), s, font=F('sgm', 42), fill=A(MUTE if not secret else RED, a))


def v_wallet(d, im, arg, e, u, t, key):
    y = CY - 60 + (1 - e) * 40
    card(d, 140, y - 280, 940, y + 260, e, fill=CARD2, out=BLUE, w=4)
    d.rounded_rectangle((700, y - 80, 940, y + 60), 24, fill=A(BLUE, 0.4 * e)); d.ellipse((760, y - 30, 800, y + 10), fill=A(ICE, e))
    d.text((190, y - 230), 'Wallet', font=F('sgb', 64), fill=A(ICE, e))
    d.text((190, y - 130), 'holds your keys', font=F('semi', 40), fill=A(MINT, e))
    d.text((190, y + 120), 'Address: bc1q' + hashlib.sha1(b'w').hexdigest()[:10] + '…', font=F('sgm', 36), fill=A(MUTE, e))
    k = ease(seg(u, 0.2, 0.5)); kx = 540; ky = y + 400
    d.ellipse((kx - 160, ky - 40, kx - 80, ky + 40), outline=A(AMB, k), width=12); d.line((kx - 80, ky, kx + 120, ky), fill=A(AMB, k), width=14)
    d.line((kx + 70, ky, kx + 70, ky + 40), fill=A(AMB, k), width=12); d.line((kx + 110, ky, kx + 110, ky + 50), fill=A(AMB, k), width=12)


SEED_WORDS = ['ocean', 'maple', 'rocket', 'silver', 'garden', 'tiger', 'lemon', 'violet', 'anchor', 'puzzle', 'candle', 'harbor']


def v_seed(d, im, arg, e, u, t, key):
    card(d, 80, CY - 430, 1000, CY + 330, e, fill=CARD2, out=AMB, w=4)
    d.text((120, CY - 400), 'Seed phrase (example)', font=F('sgb', 48), fill=A(AMB, e))
    blur = ease(seg(u, 0.5, 0.8))
    for i, w_ in enumerate(SEED_WORDS):
        a = ease(seg(u * 1.6 + e * 0.3, i * 0.04, i * 0.04 + 0.2)); cx_ = 120 + (i % 3) * 295; cy_ = CY - 300 + (i // 3) * 140
        d.rounded_rectangle((cx_, cy_, cx_ + 265, cy_ + 110), 18, fill=A(BG1, a))
        d.text((cx_ + 18, cy_ + 32), f'{i + 1}.', font=F('semi', 34), fill=A(MUTE, a))
        d.text((cx_ + 80, cy_ + 28), w_ if blur < 0.5 else '•' * 6, font=F('sgb', 40), fill=A(ICE, a))
    ctext(d, CX, CY + 370, 'Keep it offline. Never share it.', F('sgb', 46), RED, e)


def v_lock(d, im, arg, e, u, t, key):
    s = 1 + 0.03 * math.sin(t * 3); cy = CY - 80
    pts = [(CX, cy - 300 * s), (CX + 250 * s, cy - 200 * s), (CX + 230 * s, cy + 120 * s), (CX, cy + 320 * s), (CX - 230 * s, cy + 120 * s), (CX - 250 * s, cy - 200 * s)]
    d.polygon(pts, fill=A(CARD2, e), outline=A(MINT, e)); d.line(pts + [pts[0]], fill=A(MINT, e), width=8)
    check(d, CX, cy, 160, MINT, ease(seg(u, 0.1, 0.4)))


VISUALS = {k[2:]: v for k, v in globals().items() if k.startswith('v_')}


def visual(d, im, directive, e, u, t):
    name, _, arg = directive.partition(':')
    fn = VISUALS.get(name.strip().lower(), v_text)
    if fn is v_text and name.strip().lower() != 'text': arg = directive
    fn(d, im, arg.strip(), e, u, t, directive)


# ---------------- timeline ----------------
OUTRO = 'This is education, not financial advice. Follow {finexplorer} for one crypto concept every day.'


def spoken(item):
    L = [('hook', item['hook'])] + [('line', s) for _, s in item['lines']] + [('takeaway', 'Key takeaway: ' + item['takeaway']), ('outro', OUTRO)]
    return L


def chunk(sub, start, dur, maxw=7):
    words = sub.split(); ch, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or (w.endswith(('.', ',', '?', '!', ':')) and len(cur) >= 3): ch.append(' '.join(cur)); cur = []
    if cur:
        if ch and len(cur) <= 2: ch[-1] += ' ' + ' '.join(cur)
        else: ch.append(' '.join(cur))
    fixed, buf = [], ''
    for c in ch:
        buf = (buf + ' ' + c).strip()
        if buf.count('{') == buf.count('}'): fixed.append(buf); buf = ''
    if buf: fixed.append(buf)
    tot = sum(len(plain(c)) for c in fixed); t = start; out = []
    for c in fixed:
        d_ = dur * len(plain(c)) / tot; out.append((t, t + d_, c)); t += d_
    return out


def build_timeline(item, cache):
    lines = spoken(item); voice, cues, sfx = [], [], []; T = {'lines': []}
    t = 0.5; sfx.append((0.0, audio.sfx_whoosh(0.5), 0.5)); vi = 0
    gap = float(os.environ.get('FX_LINE_GAP', '0.75'))
    for sec, sub in lines:
        if sec == 'line' and T['lines'] and T['lines'][-1][0] == 'hook': t += 0.4
        if sec == 'takeaway': t += 0.6; sfx.append((t - 0.2, audio.sfx_chime(), 0.5))
        if sec == 'outro': t += 1.2          # let the takeaway card sit
        a = audio.speak(plain(sub).replace('×', 'times').replace('−', 'minus').replace('≠', 'is not'), cache); d_ = len(a) / audio.SR
        voice.append((t, a)); cues.extend(chunk(sub, t, d_))
        vis = item['lines'][vi][0] if sec == 'line' else None
        T['lines'].append((sec, t, t + d_, sub, vis)); vi += sec == 'line'
        if sec == 'line': sfx.append((t, audio.sfx_pop(), 0.22))
        t += d_ + (gap if sec == 'line' else 0.4)
    T['dur'] = t + 1.6
    # runs of identical visuals share one animation
    runs = []
    for i, x in enumerate(T['lines']):
        if x[0] != 'line': continue
        if runs and runs[-1][0] == x[4] and runs[-1][2] == i - 1: runs[-1][2] = i; runs[-1][4] = x[2]
        else: runs.append([x[4], i, i, x[1], x[2]])
    T['runs'] = runs
    for sec in ('hook', 'takeaway', 'outro'):
        xs = [(a, b) for s, a, b, *_ in T['lines'] if s == sec]; T[sec] = (xs[0][0], xs[-1][1])
    return T, voice, cues, sfx, lines


# ---------------- frames ----------------
def subs(d, t, cues, y0=1440):
    for a, b, c in cues:
        if a <= t < b:
            f = F('bold', 54); ls = wrap(c, f, 920); k = ease((t - a) / 0.12)
            for i, l in enumerate(ls):
                yy = y0 + i * 70 + (1 - k) * 8; w = tw(plain(l), f)
                d.rounded_rectangle((W / 2 - w / 2 - 22, yy - 8, W / 2 + w / 2 + 22, yy + 64), 16, fill=(6, 10, 22, 175))
                rich(d, W / 2, yy, l, f, ICE, MINT)
            return


def header(d, item, a=1.0):
    d.text((70, 70), CHANNEL, font=F('sgb', 42), fill=A(MINT, a))
    tp = item.get('topic', ''); f = F('semi', 30); w = tw(tp, f)
    if tp:
        d.rounded_rectangle((W - 70 - w - 40, 68, W - 70, 122), 27, outline=A(MUTE, a), width=2); d.text((W - 70 - w - 20, 78), tp, font=f, fill=A(MUTE, a))
    ft, ls = fit(item['title'], 'sgb', 940, 150, 66, 48, 1.08)
    y = 170
    for l in ls: d.text((70, y), l, font=ft, fill=A(ICE, a)); y += ft.size * 1.08


def frame(item, T, cues, t):
    im = background(t); d = ImageDraw.Draw(im, 'RGBA')
    dur = T['dur']; hs, he = T['hook']; ts, te = T['takeaway']; os_, oe = T['outro']
    header(d, item)
    d.rounded_rectangle((70, 1690, 1010, 1698), 4, fill=(60, 78, 108, 120)); d.rounded_rectangle((70, 1690, 70 + 940 * min(1, t / dur), 1698), 4, fill=A(MINT, 0.9))
    if t < he + 0.3:
        k = ease(seg(t, 0, 0.7)); f, ls = fit(item['hook'], 'sgb', 920, 640, 92, 56, 1.12)
        words = sum(len(l.split()) for l in ls); shown = int(words * seg(t, hs, he) * 1.05) + 1; y = CY - len(ls) * f.size * 1.12 / 2; n = 0
        for l in ls:
            ws = l.split(); vis = ' '.join(ws[:max(0, shown - n)]); n += len(ws)
            if vis: d.text((W / 2 - tw(l, f) / 2, y + (1 - k) * 30), vis, font=f, fill=A(ICE, k))
            y += f.size * 1.12
    elif t < ts - 0.4:
        run = None
        for r in T['runs']:
            if t >= r[3] - 0.25: run = r
        if run:
            vis, i0, i1, a, b = run
            nxt = next((r for r in T['runs'] if r[3] > a), None); end = (nxt[3] - 0.25) if nxt else ts - 0.4
            e = ease(seg(t, a - 0.25, a + 0.45)) * (1 - ease(seg(t, end - 0.25, end)))
            visual(d, im, vis, e, seg(t, a, b), t)
        subs(d, t, cues)
    elif t < os_ - 0.2:
        k = ease(seg(t, ts - 0.4, ts + 0.2))
        card(d, 70, CY - 340, 1010, CY + 300, k, fill=CARD2, out=MINT, w=4)
        d.text((120, CY - 300), 'Key takeaway', font=F('sgb', 50), fill=A(MINT, k))
        f, ls = fit(item['takeaway'], 'sgb', 840, 480, 66, 40, 1.18); y = CY - 200
        for l in ls: d.text((120, y), l, font=f, fill=A(ICE, k)); y += f.size * 1.18
    else:
        k = ease(seg(t, os_ - 0.2, os_ + 0.4))
        ctext(d, CX, CY - 260, CHANNEL, F('sgb', 110), MINT, k)
        ctext(d, CX, CY - 110, 'One crypto concept, every day', F('semi', 46), ICE, k)
        d.rounded_rectangle((CX - 230, CY + 10, CX + 230, CY + 120), 55, fill=A(MINT, k)); ctext(d, CX, CY + 30, 'Follow', F('sgb', 58), (8, 30, 24), k)
        ctext(d, CX, CY + 200, 'Educational content. Not financial advice.', F('semi', 34), MUTE, k)
        fs = F('med', 30); src = 'Source: ' + item['source']
        for i, l in enumerate(wrap(src, fs, 900)[:2]): ctext(d, CX, CY + 260 + i * 42, l, fs, MUTE, k)
        subs(d, t, cues)
    a = max(1 - seg(t, 0, 0.3), seg(t, dur - 0.45, dur))
    if a > 0: im = Image.blend(im, Image.new('RGB', (W, H), BG1), a)
    return im


def encode(fn, dur, path):
    n = int(round(dur * FPS)); tmp = path[:-4] + '.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fn(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError('ffmpeg failed')
    os.replace(tmp, path)


def thumbs(item, cover, yt):
    im = background().copy(); d = ImageDraw.Draw(im, 'RGBA')
    vis = item['lines'][0][0]; visual(d, im, vis, 1.0, 1.0, 0.0)
    d.rectangle((0, 0, W, 560), fill=BG1 + (235,)); d.rectangle((0, 1300, W, H), fill=BG1 + (235,))
    d.text((70, 70), CHANNEL, font=F('sgb', 42), fill=A(MINT, 1))
    f, ls = fit(item['thumb'], 'sgb', 940, 380, 130, 70, 1.02); y = 160
    for l in ls: d.text((70, y), l, font=f, fill=A(ICE if l != ls[-1] else MINT, 1)); y += f.size * 1.02
    d.text((70, 1360), item['title'], font=F('sgb', 56), fill=A(ICE, 1))
    im.convert('RGB').save(cover, quality=92)
    T = background().crop((0, 600, W, 600 + 607)).resize((1280, 720)); dd = ImageDraw.Draw(T, 'RGBA')
    sub = background().copy(); sd = ImageDraw.Draw(sub, 'RGBA'); visual(sd, sub, vis, 1.0, 1.0, 0.0)
    st = sub.crop((40, CY - 520, 1040, CY + 480)).resize((560, 560)); T.paste(st, (690, 80))
    f, ls = fit(item['thumb'], 'sgb', 640, 470, 120, 60, 1.02); y = 360 - len(ls) * f.size * 1.02 / 2
    for i, l in enumerate(ls): dd.text((60, y), l, font=f, fill=A(MINT if i == len(ls) - 1 else ICE, 1)); y += f.size * 1.02
    dd.text((60, 40), CHANNEL, font=F('sgb', 40), fill=A(MINT, 1))
    T.convert('RGB').save(yt, quality=92)


# ---------------- QC ----------------
SCHEDULE_RE = re.compile(r'\b(\d{1,2}:\d{2}\s*(IST|am|pm)|IST|morning slot|evening slot)\b', re.I)
ADVICE_RE = re.compile(r'\b(guaranteed (profit|returns)|will (definitely|surely) (go up|rise|moon)|buy now|100x gem|price target)\b', re.I)


def loudness(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1))


def run_qc(video, item, T, cues, lines, mixinfo, images, work):
    checks = []; add = lambda n, ok, det='': checks.append(dict(check=n, passed=bool(ok), detail=str(det)))
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', video], capture_output=True, text=True, check=True).stdout)
    vs = next(s for s in info['streams'] if s['codec_type'] == 'video'); aus = [s for s in info['streams'] if s['codec_type'] == 'audio']
    dur = float(info['format']['duration']); fr = lambda x: (lambda a, b: float(a) / float(b) if float(b) else 0)(*(x.split('/') + ['1'])[:2])
    add('dimensions_1080x1920', (vs['width'], vs['height']) == (1080, 1920), f"{vs['width']}x{vs['height']}")
    add('frame_rate_30', vs['r_frame_rate'] == '30/1' and abs(fr(vs['avg_frame_rate']) - 30) < 0.05, vs['avg_frame_rate'])
    lo, hi = float(os.environ.get('FX_MIN_SEC', 80)), float(os.environ.get('FX_MAX_SEC', 130))
    add(f'duration_{int(lo)}_{int(hi)}s', lo <= dur <= hi, round(dur, 2))
    add('audio_aac', len(aus) == 1 and aus[0]['codec_name'] == 'aac')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-f', 'null', '-'], capture_output=True, text=True)
    add('decodes_cleanly', r.returncode == 0 and not r.stderr.strip(), r.stderr[:200])
    I, tp = loudness(video); add('loudness_-14_LUFS', -16.5 <= I <= -12.5, I); add('true_peak_below_-1', tp <= -1.0, tp)
    ratio = 20 * math.log10(mixinfo['voice_rms'] / max(mixinfo['music_rms_under_voice'], 1e-9)); add('voice_over_music_>=15dB', ratio >= 15, f'{ratio:.1f} dB')
    fdir = os.path.join(work, 'qc'); shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf', 'fps=1,scale=270:480', os.path.join(fdir, 'f%03d.png')], check=True)
    arrs = [np.asarray(Image.open(os.path.join(fdir, f)).convert('L'), dtype=np.float32) for f in sorted(os.listdir(fdir))]
    add('no_blank_frames', not [i for i, a in enumerate(arrs[1:-1]) if a.std() < 5])
    static = sum(1 for a, b in zip(arrs, arrs[1:]) if np.abs(a - b).mean() < 0.15); add('motion_present', static <= len(arrs) * 0.25, f'{static}/{len(arrs)}')
    sub_text = re.sub(r'\s+', ' ', plain(' '.join(c[2] for c in cues))).strip()
    add('subtitles_cover_script', sub_text == re.sub(r'\s+', ' ', plain(' '.join(s for _, s in lines))).strip())
    add('subtitles_no_overlap', all(cues[i][1] <= cues[i + 1][0] + 1e-6 for i in range(len(cues) - 1)))
    add('no_schedule_labels', not SCHEDULE_RE.search(sub_text))
    add('no_advice_language', not ADVICE_RE.search(sub_text + ' ' + json.dumps(item.get('seo', {}))), (ADVICE_RE.search(sub_text) or [''])[0])
    add('disclaimer_present', 'not financial advice' in sub_text.lower())
    add('visuals_known', all(v.split(':')[0].strip().lower() in VISUALS for v, _ in item['lines']), [v for v, _ in item['lines'] if v.split(':')[0].strip().lower() not in VISUALS])
    add('thumbnails', [Image.open(p).size for p in images] == [(1080, 1920), (1280, 720)])
    return dict(passed=all(c['passed'] for c in checks), checks=checks, duration=round(dur, 2), loudness=I, true_peak=tp)


def srt(cues, path):
    ts = lambda s: f'{int(s // 3600):02}:{int(s % 3600 // 60):02}:{int(s % 60):02},{int(round(s % 1 * 1000)) % 1000:03}'
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, c) in enumerate(cues, 1): f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{plain(c)}\n\n')


def produce(item, out_root=None):
    sid = item['id']; out = os.path.join(out_root or os.path.join(ROOT, 'out'), sid)
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out); work = os.path.join(out, '_work'); os.makedirs(work)
    cache = os.environ.get('FX_VOICE_CACHE') or os.path.join(ROOT, 'cache', 'voice'); t0 = time.time()
    T, voice, cues, sfx, lines = build_timeline(item, cache); dur = T['dur']
    v = os.path.join(work, 'video.mp4'); encode(lambda t: frame(item, T, cues, t), dur, v)
    wav = os.path.join(work, 'mix.wav')
    mixinfo = audio.mix(dur, voice, sfx, 'cool', wav, seed=int(hashlib.md5(sid.encode()).hexdigest()[:6], 16))
    mp4 = os.path.join(out, f'{sid}.mp4')
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', v, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', mp4], check=True)
    cover = os.path.join(out, f'{sid}_cover_1080x1920.jpg'); yt = os.path.join(out, f'{sid}_thumb_1280x720.jpg')
    thumbs(item, cover, yt); srt(cues, os.path.join(out, f'{sid}.srt'))
    qc = run_qc(mp4, item, T, cues, lines, mixinfo, [cover, yt], work)
    json.dump(dict(id=sid, qc=qc, voice=audio.VOICE, seconds=round(time.time() - t0, 1)), open(os.path.join(out, 'manifest.json'), 'w'), indent=2)
    if not os.environ.get('FX_KEEP_WORK'): shutil.rmtree(work, ignore_errors=True)
    return dict(status='COMPLETED' if qc['passed'] else 'QC_FAILED', qc=qc, out=out, finished=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', required=True); ap.add_argument('--frames', default='')
    a = ap.parse_args(); sys.path.insert(0, os.path.join(ROOT, 'tools')); import content
    item = content.local_item(a.id)
    if a.frames:
        T, voice, cues, sfx, lines = build_timeline(item, os.path.join(ROOT, 'cache', 'voice')); os.makedirs(os.path.join(ROOT, 'out', 'frames'), exist_ok=True)
        for ts in a.frames.split(','):
            frame(item, T, cues, float(ts)).convert('RGB').save(os.path.join(ROOT, 'out', 'frames', f'{a.id}_{float(ts):05.1f}.jpg'), quality=86)
        print('dur', round(T['dur'], 1), [(r[0], round(r[3], 1)) for r in T['runs']])
    else:
        r = produce(item); print(json.dumps(r['qc'], indent=1)); print(r['status'])
