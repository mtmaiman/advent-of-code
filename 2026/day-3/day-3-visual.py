import os
import re
import sys
import time
import ctypes

import numpy as np
from PIL import Image, ImageDraw, ImageFont


SS = 2
BG       = (15, 15, 35)
GRID_DOT = (45, 45, 80)
TREE     = (0, 170, 60)
TRUNK    = (110, 70, 40)
MISS     = (230, 60, 60)
HIT      = (255, 215, 0)
TEXT     = (204, 204, 204)
SYNC_ON, SYNC_OFF = '\x1b[?2026h', '\x1b[?2026l'
RUNS = re.compile(r'(.)\1{3,}')
SIXEL_BITS = np.array([1, 2, 4, 8, 16, 32], dtype = np.uint8)[:, None]


def search(file):
    forest = [(r, c) for r, line in enumerate(open(file))
                     for c, ch in enumerate(line) if ch == '#']
    trees = set(forest)

    for index, (r1, c1) in enumerate(forest):
        for r2, c2 in forest[index + 1:]:
            if c2 <= c1:
                continue

            rstep, cstep = r2 - r1, c2 - c1
            c3 = (r1 + cstep, c1 - rstep)
            c4 = (r2 + cstep, c2 - rstep)
            yield (r1, c1), (r2, c2), c3, c4, c3 in trees and c4 in trees

class Renderer:
    def __init__(self, lines, max_px):
        self.rows, self.cols = len(lines), len(lines[0])
        self.cell = max(3, min(120, max_px // max(self.rows, self.cols)))
        self.header = max(24, min(self.cell, 36))
        self.w = self.cols * self.cell
        self.h = self.rows * self.cell + self.header + self.cell // 8
        self.font = ImageFont.load_default(size=max(12, self.header * 6 // 10))
        self.base = Image.new('RGBA', (self.w * SS, self.h * SS), BG + (255,))
        trees = Image.new('RGBA', self.base.size, (0, 0, 0, 0))
        d, dt = ImageDraw.Draw(self.base), ImageDraw.Draw(trees)
        k = self.cell * SS

        for r, line in enumerate(lines):
            for c, ch in enumerate(line):
                x, y = self.xy((r, c))
                if ch == '#':
                    dt.polygon([(x, y - k * .40), (x - k * .32, y + k * .22),
                                (x + k * .32, y + k * .22)], fill = TREE)
                    dt.rectangle([x - k * .06, y + k * .22, x + k * .06, y + k * .38],
                                 fill = TRUNK)
                else:
                    rad = max(1, k * .05)
                    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill = GRID_DOT)

        size = (self.w, self.h)
        self.bg = self.base.resize(size, Image.LANCZOS)
        self.trees = trees.resize(size, Image.LANCZOS)
        self.found = Image.new('RGBA', size, (0, 0, 0, 0))
        self.pending = []

    def xy(self, p):
        r, c = p
        k = self.cell * SS
        return (c + .5) * k, (r + .5) * k + self.header * SS

    def _patch(self, target, corners, specs):
        p1, p2, c3, c4 = corners
        pts = [self.xy(p) for p in (p1, p2, c4, c3)]
        rad = self.cell * SS * .45
        pad = max(w for _, w, *_ in specs) + rad + 2 * SS
        x0 = max(0, int(min(x for x, _ in pts) - pad) // SS * SS)
        y0 = max(0, int(min(y for _, y in pts) - pad) // SS * SS)
        x1 = min(self.w * SS, -(-int(max(x for x, _ in pts) + pad) // SS) * SS)
        y1 = min(self.h * SS, -(-int(max(y for _, y in pts) + pad) // SS) * SS)

        if x1 <= x0 or y1 <= y0:
            return
        
        local = [(x - x0, y - y0) for x, y in pts]
        acc = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
        
        for colour, width, alpha, fill_alpha, rings in specs:
            layer = Image.new('RGBA', acc.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)

            if fill_alpha:
                d.polygon(local, fill = colour + (fill_alpha,))

            d.line(local + [local[0]], fill = colour + (alpha,), width = width, joint = 'curve')

            if rings:
                for x, y in local:
                    d.ellipse([x - rad, y - rad, x + rad, y + rad],
                              outline = colour + (alpha,), width = width)
                    
            acc = Image.alpha_composite(acc, layer)

        small = acc.resize(((x1 - x0) // SS, (y1 - y0) // SS), Image.LANCZOS)
        target.alpha_composite(small, dest = (x0 // SS, y0 // SS))

    def add_found(self, corners):
        self.pending.append(corners)

    def _flush_found(self):
        if not self.pending:
            return
        
        layer = Image.new('RGBA', (self.w * SS, self.h * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        w = max(SS, self.cell * SS // 10)

        for p1, p2, c3, c4 in self.pending:
            pts = [self.xy(p) for p in (p1, p2, c4, c3)]
            d.line(pts + [pts[0]], fill = HIT + (200,), width = w, joint = 'curve')

        self.pending = []

        if SS > 1:
            layer = layer.resize((self.w, self.h), Image.LANCZOS)

        self.found = Image.alpha_composite(self.found, layer)

    def fade(self, factor):
        r, g, b, a = self.found.split()
        self.found = Image.merge('RGBA', (r, g, b, a.point(lambda v: int(v * factor))))

    def frame(self, corners, is_square, status):
        self._flush_found()
        img = Image.alpha_composite(self.bg, self.found)

        if corners:
            w = max(SS, self.cell * SS // 6)

            if is_square:
                self._patch(img, corners, [(HIT, w * 4, 60, 0, False),
                                           (HIT, w, 255, 0, True)])
            else:
                self._patch(img, corners, [(MISS, w, 255, 0, True)])

        img = Image.alpha_composite(img, self.trees).convert('RGB')
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, self.w, self.header - 1], fill = BG)
        d.text((8, self.header // 2), status, fill = TEXT, font = self.font, anchor = 'lm')
        return img

def sixel_encode(img, final = False, colors = 32):
    q = img.quantize(colors=colors, method=Image.Quantize.FASTOCTREE,
                     dither=Image.Dither.NONE)
    w, h = q.size
    idx = np.asarray(q)
    pad = (-h) % 6

    if pad:
        idx = np.vstack([idx, np.full((pad, w), 255, np.uint8)])
        
    pal = q.getpalette()[:3 * colors]
    out = ['\x1bP0;1;0q', f'"1;1;{w};{h}']

    for i in range(len(pal) // 3):
        r, g, b = pal[3 * i:3 * i + 3]
        out.append(f'#{i};2;{r * 100 // 255};{g * 100 // 255};{b * 100 // 255}')

    for band in idx.reshape(-1, 6, w):
        first = True

        for c in np.unique(band):
            if c == 255 and pad:
                continue

            vals = ((band == c) * SIXEL_BITS).sum(0)
            nz = np.flatnonzero(vals)
            raw = (vals[:nz[-1] + 1] + 63).astype(np.uint8).tobytes().decode()
            runs = RUNS.sub(lambda m: f'!{len(m.group())}{m.group(1)}', raw)
            out.append(('' if first else '$') + f'#{c}' + runs)
            first = False
        out.append('-')
    out.append('\x1b\\')
    return ''.join(out)

def make_player():
    def show(img, final = False):
        sys.stdout.write(SYNC_ON + '\x1b[H' + sixel_encode(img, final) + SYNC_OFF)
        sys.stdout.flush()
    return show

def visualize(file, fps = 144, checks_per_sec = 5000, size = 800, sharp = False,
              half_life = 2.0):
    global SS
    SS = 1 if sharp else 2
    lines = [line.rstrip('\n') for line in open(file) if line.strip()]
    r = Renderer(lines, size)
    found, checks = 0, 0
    latest_hit = None

    if os.name == 'nt':
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)

    show = make_player()
    sys.stdout.write('\x1b[2J\x1b[?25l')
    interval = 1 / fps
    start = next_frame = last_frame = time.perf_counter()

    try:
        for p1, p2, c3, c4, is_square in search(file):
            checks += 1
            corners = (p1, p2, c3, c4)

            if is_square:
                found += 1
                r.add_found(corners)
                latest_hit = corners

            if checks_per_sec:
                ahead = start + checks / checks_per_sec - time.perf_counter()
                if ahead > 0.002:
                    time.sleep(ahead)

            now = time.perf_counter()

            if now >= next_frame:
                if half_life:
                    r.fade(0.5 ** ((now - last_frame) / half_life))

                last_frame = now
                status = f'checks {checks:,}   squares {found:,}'

                if latest_hit:
                    show(r.frame(latest_hit, True, status))
                    latest_hit = None
                else:
                    show(r.frame(corners, False, status))

                next_frame = time.perf_counter() + interval

        elapsed = time.perf_counter() - start
        show(r.frame(None, False, f'done: {checks:,} checks, {found:,} squares, {elapsed:.1f} s'),
             final = True)
    finally:
        sys.stdout.write('\x1b[0m\x1b[?25h\n')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    visualize(file)
