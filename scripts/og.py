# Builds public/og.png, the picture shown when a link to slooops.com is pasted
# into a chat or a social post: the desktop with About Jack open, drawn from the
# same colours, borders and type as index.html.
#
#   pip install pillow
#   python3 scripts/og.py
#
# Needs Inter installed as .otf files (https://rsms.me/inter/). Set INTER_DIR if
# the script can't find them.
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630

def _inter_dir():
    dirs = [os.environ.get('INTER_DIR', ''), '/usr/share/fonts/opentype/inter',
            os.path.expanduser('~/Library/Fonts'), '/Library/Fonts', '/usr/local/share/fonts']
    for d in dirs:
        if d and glob.glob(os.path.join(d, '**', 'Inter-ExtraBold.otf'), recursive=True):
            return os.path.dirname(glob.glob(os.path.join(d, '**', 'Inter-ExtraBold.otf'), recursive=True)[0])
    raise SystemExit('Inter .otf files not found; set INTER_DIR')
INTER = os.path.join(_inter_dir(), 'Inter-')
BLACK, WHITE = (0, 0, 0), (255, 255, 255)

class Canvas:
    def __init__(self, z, bg):
        self.z = z
        self.im = Image.new('RGB', (W, H), bg)
        self.d = ImageDraw.Draw(self.im)
        self.cw, self.ch = W / z, H / z          # size in CSS px

    def font(self, weight, size):
        return ImageFont.truetype(INTER + weight + '.otf', round(size * self.z))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=1):
        z = self.z
        if fill is not None:
            self.d.rectangle([round(x0 * z), round(y0 * z), round(x1 * z) - 1, round(y1 * z) - 1], fill=fill)
        if outline is not None:
            for i in range(w):  # borders sit inside the box, like CSS
                a = i
                self.d.rectangle([round((x0 + a) * z), round((y0 + a) * z), round((x1 - a) * z) - 1, round((y1 - a) * z) - 1],
                                 outline=outline, width=round(z))

    def hline(self, x0, x1, y, fill=BLACK):
        self.rect(x0, y, x1, y + 1, fill=fill)

    def text(self, x, y, s, font, fill=BLACK, anchor='la'):
        self.d.text((x * self.z, y * self.z), s, font=font, fill=fill, anchor=anchor)

    def tw(self, s, font):
        return font.getlength(s) / self.z

    def poly(self, pts, ox, oy, sc, fill=None, outline=BLACK, w=2):
        P = [((ox + x * sc) * self.z, (oy + y * sc) * self.z) for x, y in pts]
        if fill: self.d.polygon(P, fill=fill)
        if outline: self.d.line(P + [P[0]], fill=outline, width=max(1, round(w * sc * self.z)), joint='curve')

    def seg(self, a, b, ox, oy, sc, w=2, fill=BLACK):
        self.d.line([((ox + a[0] * sc) * self.z, (oy + a[1] * sc) * self.z), ((ox + b[0] * sc) * self.z, (oy + b[1] * sc) * self.z)],
                    fill=fill, width=max(1, round(w * sc * self.z)))

def mix(c, a):  # black at alpha a over colour c
    return tuple(round(v * (1 - a)) for v in c)

def pat_tiles(c):          # .pat-tiles, the site's default desktop
    c.d.rectangle([0, 0, W, H], fill=(0x5f, 0x8f, 0x8a))
    line = mix((0x5f, 0x8f, 0x8a), .18)
    step = 12 * c.z
    y = 0
    while y < H:
        c.d.rectangle([0, round(y), W, round(y + c.z) - 1], fill=line); y += step
    x = 0
    while x < W:
        c.d.rectangle([round(x), 0, round(x + c.z) - 1, H], fill=line); x += step

def logo(c, cx, cy, r):    # ◐, as in the menu bar and splash
    z = c.z
    box = [(cx - r) * z, (cy - r) * z, (cx + r) * z, (cy + r) * z]
    c.d.ellipse(box, fill=WHITE, outline=BLACK, width=max(1, round(r * 0.16 * z)))
    c.d.pieslice(box, 90, 270, fill=BLACK)

def menubar(c, items, clock):
    c.rect(0, 0, c.cw, 24, fill=WHITE)
    c.hline(0, c.cw, 24)
    f = c.font('Bold', 13)
    logo(c, 17, 12, 6.5)
    x = 32
    for s in items:
        c.text(x + 10, 12, s, f, anchor='lm'); x += c.tw(s, f) + 20
    c.text(c.cw - 12, 12, clock, f, anchor='rm')

def window(c, x, y, w, h, title, active=True):
    c.rect(x + 2, y + 2, x + w + 2, y + h + 2, fill=BLACK)            # box-shadow 2px 2px 0
    c.rect(x, y, x + w, y + h, fill=WHITE, outline=BLACK)
    c.hline(x, x + w, y + 22)
    if active:                                                          # pinstripes in the title bar
        for k in range(4 + 2, 22 - 4, 3):
            c.hline(x + 4, x + w - 4, y + k)
    f = c.font('Bold', 13)
    tw = c.tw(title, f)
    c.rect(x + w / 2 - tw / 2 - 8, y + 4, x + w / 2 + tw / 2 + 8, y + 19, fill=WHITE)
    c.text(x + w / 2, y + 11.5, title, f, anchor='mm')
    for bx in (x + 8, x + w - 8 - 15):                                  # close and zoom boxes
        c.rect(bx - 2, y + 2, bx + 17, y + 21, fill=WHITE)
        c.rect(bx, y + 4, bx + 15, y + 19, fill=WHITE, outline=BLACK)
    c.rect(x + w - 23, y + 4, x + w - 15, y + 12, outline=BLACK)
    return y + 23

def wrap(c, s, font, width):
    words, lines, cur = s.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if c.tw(t, font) <= width: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur)
    return lines

def pbtn(c, x, y, label, f):
    w = c.tw(label, f) + 32
    c.rect(x, y, x + w, y + 26, fill=WHITE, outline=BLACK, w=2)
    c.text(x + w / 2, y + 13, label, f, anchor='mm')
    return x + w

FOLDER = [(2, 8), (18, 8), (22, 12), (46, 12), (46, 38), (2, 38)]
def icon(c, kind, cx, y, label):
    sc = 44 / 48
    if kind == 'folder':
        ox, oy = cx - 22, y + 4
        c.poly(FOLDER, ox, oy, sc, fill=(0xc9, 0xc9, 0xff))
        c.seg((2, 14), (46, 14), ox, oy, sc)
    elif kind == 'doc':
        ox, oy = cx - 18, y + 2
        c.poly([(2, 2), (28, 2), (38, 12), (38, 46), (2, 46)], ox, oy, sc * 0.95, fill=WHITE)
        c.poly([(28, 2), (28, 12), (38, 12)], ox, oy, sc * 0.95, fill=(0xdd, 0xdd, 0xdd))
        for yy, x1 in [(20, 32), (26, 32), (32, 32), (38, 24)]:
            c.seg((8, yy), (x1, yy), ox, oy, sc * 0.95)
    elif kind == 'terminal':
        ox, oy = cx - 21, y + 4
        c.poly([(2, 2), (42, 2), (42, 34), (2, 34)], ox, oy, sc, fill=BLACK)
        c.seg((8, 12), (14, 17), ox, oy, sc, w=2.5, fill=WHITE); c.seg((14, 17), (8, 22), ox, oy, sc, w=2.5, fill=WHITE)
        c.seg((17, 23), (26, 23), ox, oy, sc, w=2.5, fill=WHITE)
        c.poly([(12, 34), (32, 34), (32, 38), (12, 38)], ox, oy, sc, fill=WHITE)
    f = c.font('SemiBold', 12)
    tw = c.tw(label, f)
    ly = y + 52
    c.rect(cx - tw / 2 - 4, ly, cx + tw / 2 + 4, ly + 16, fill=WHITE)
    c.text(cx, ly + 8, label, f, anchor='mm')

def photo(c, x, y, size):
    im = Image.open(REPO + '/public/assets/img/jacksloop.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, WHITE); bg.alpha_composite(im)
    g = ImageOps.grayscale(bg.convert('RGB'))
    g = ImageEnhance.Contrast(g).enhance(1.2)
    px = round(size * c.z)
    g = g.resize((px, px), Image.LANCZOS)
    c.im.paste(g.convert('RGB'), (round(x * c.z), round(y * c.z)))
    c.rect(x, y, x + size, y + size, outline=BLACK)

# ---------- the desktop with About Jack open ----------
def option_desktop():
    c = Canvas(2, (0x5f, 0x8f, 0x8a))
    pat_tiles(c)
    menubar(c, ['File', 'View', 'Elsewhere', 'Special'], 'Fri 9:41 PM')
    # icons down the right edge, like the page
    cx = c.cw - 18 - 46
    for i, (kind, label) in enumerate([('folder', 'Featured'), ('folder', 'Mac Apps'), ('folder', 'More Work')]):
        icon(c, kind, cx, 44 + i * 86, label)
    # About Jack
    x, y, w = 22, 40, 438
    body = 14
    f_p = c.font('Regular', 13); f_h = c.font('ExtraBold', 20); f_b = c.font('Bold', 13)
    para = 'I’m a front-end engineer and designer in San Francisco, and after dark I make iPhone apps and odd little web machines (some more useful than others!).'
    lines = wrap(c, para, f_p, w - 32 - 96 - 14)
    h = 23 + 14 + max(96, 30 + len(lines) * 13 * 1.45) + 14 + 26 + 16
    y = round(25 + (c.ch - 25 - h) / 2) - 2
    top = window(c, x, y, w, h, 'About Jack')
    photo(c, x + 16, top + body, 96)
    tx = x + 16 + 96 + 14
    c.text(tx, top + body, 'Hi, I’m Jack!', f_h)
    for i, ln in enumerate(lines):
        c.text(tx, top + body + 30 + i * 13 * 1.45, ln, f_p)
    by = top + body + max(96, 30 + len(lines) * 13 * 1.45) + 14
    bx = x + 16
    for label in ['My Apps', 'GitHub', 'LinkedIn', 'Email']:
        bx = pbtn(c, bx, by, label, f_b) + 10
    return c.im

out = os.path.join(REPO, 'public', 'og.png')
option_desktop().save(out, optimize=True)
print('wrote public/og.png')
