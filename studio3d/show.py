"""Moon or Doom in 3D: Charlie is a wolf, Moon Max a bull, Bear Betty a bear; the live chart is the card above them."""
import random, sys
from pathlib import Path
import cairo
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core

CAST = dict(charlie=58, moon_max=46, bear_betty=3)


def grab(draw, rect):
    x, y, w, h = [int(v) for v in rect]; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); draw(cairo.Context(s)); s.flush()
    im = Image.frombuffer('RGBA', (1080, 1920), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).copy()
    c = Image.new('RGBA', im.size, '#0f1424'); c.alpha_composite(im); im = c.crop((max(0, x - 6), max(0, y - 6), min(1080, x + w + 6), y + h + 6)); im = im.resize((980, int(im.height * 980 / im.width)), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 40, fill=255); im.putalpha(m); return im


def render(video, out, R, n=0, preview_png=None):
    if not core.on(n): return None
    try:
        d = video['coins']['a']; ep = core.Ep(Path(out) / 'ep', 'en', 'epik' if video['mood'] != 'bullish' else 'dans'); Lo = R.LAYOUTS['short']; x, y, w, h = Lo['panel']; rect = (x, y, w, min(h, int(w * .76)))
        ch = R.Chart(d, rect); logo = R.logo_surface(d, 300); started, pics = {}, {}; pl = 'sehir' if video['mood'] == 'bullish' else 'gece'; L = video['lines']; last = None
        chg = d.get('change_24h_pct') or 0; tag = core.banner(f"{(d.get('coin') or {}).get('symbol', '').upper()} {'+' if chg >= 0 else ''}{chg:.1f}% TODAY", '#19c37d' if chg >= 0 else '#ff4d4f', '#ffffff', 760, 84)
        for i, l in enumerate(L):
            me = CAST[l['char']]; other = next((CAST[c] for c in video['cast'] if c != l['char']), -1); sc = l['scene']; g = (sc, l.get('board'))
            if l.get('chart_action', 'none') != 'none': started[l['chart_action']] = 0.0
            if sc == 'chart': im = ep.pic(grab(lambda c: ch.draw(c, {'started': dict(started), 'active': None}, 60.0), rect))
            elif sc == 'board':
                k = ('b', l.get('board')); pics[k] = im = pics.get(k) or ep.pic(grab(lambda c: R.boards.draw(c, l.get('board') or 'stats', rect, d, 60.0, logo, l.get('label', '')), rect))
            else: pics['tag'] = im = pics.get('tag') or ep.pic(tag)
            ep.say(pl, me, other, l['display'], [im], str(g))
        p = core.make(ep, Path(out) / 'video.mp4')
        if p and preview_png: import subprocess; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '6', '-i', str(p), '-frames:v', '1', str(preview_png)], check=False)
        return p
    except Exception as e:
        print(f'::warning::3D episode failed, old look: {type(e).__name__} {str(e)[:200]}', flush=True); return None
