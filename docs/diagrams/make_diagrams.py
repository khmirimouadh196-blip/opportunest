# Generates the OpportuNest architecture diagrams (SVG) described in
# "Chapter 4: Software Architecture" (4+1 views, component, deployment, architecture styles).
import html
import os
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONT = "'Segoe UI', Helvetica, Arial, sans-serif"
NAVY = '#1f3a68'
BLUE = '#2c5c9c'
INK = '#1b1b1b'
GREY = '#5a5a5a'
RED = '#8a2b2b'
P_FILL = '#eef4fb'   # presentation
B_FILL = '#f0f7ef'   # business
S_FILL = '#fdf6e9'   # persistence / process
D_FILL = '#f6eff9'   # data
A_FILL = '#fffaf0'   # artifact
N_FILL = '#fffbe0'   # note


def esc(t):
    return html.escape(str(t), quote=True)


class Svg:
    def __init__(self, w, h, title, subtitle=None):
        self.w, self.h, self.title, self.subtitle = w, h, title, subtitle
        self.p = []

    def raw(self, s):
        self.p.append(s)

    # ---------- primitives ----------
    def text(self, x, y, t, size=13, weight='normal', anchor='middle', fill=INK,
             style='normal', bg=False, rotate=None):
        if bg:
            tw = len(t) * size * 0.54
            x0 = x - tw / 2 if anchor == 'middle' else (x if anchor == 'start' else x - tw)
            self.raw(f'<rect x="{x0 - 3:.1f}" y="{y - size:.1f}" width="{tw + 6:.1f}" '
                     f'height="{size + 5:.1f}" fill="#fff" fill-opacity="0.95"/>')
        if t.startswith(' '):
            t = t.replace(' ', ' ')
        tr = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ''
        self.raw(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'font-style="{style}" text-anchor="{anchor}" fill="{fill}"{tr}>{esc(t)}</text>')

    def lines(self, x, y, items, size=12, lh=None, **kw):
        lh = lh or round(size * 1.38)
        for i, t in enumerate(items):
            self.text(x, y + i * lh, t, size, **kw)

    def rect(self, x, y, w, h, fill='#fff', stroke=BLUE, sw=1.5, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def pathd(self, d, dashed=False, arrow='open', color='#333', sw=1.4):
        da = ' stroke-dasharray="6 4"' if dashed else ''
        me = f' marker-end="url(#{arrow})"' if arrow else ''
        self.raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da}{me}/>')

    def path(self, pts, dashed=False, arrow='open', color='#333', sw=1.4):
        d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
        self.pathd(d, dashed, arrow, color, sw)

    def dep(self, pts, label=None, lx=None, ly=None, anchor='middle'):
        self.path(pts, dashed=True, arrow='open')
        if label:
            self.text(lx, ly, label, 11, anchor=anchor, fill=RED, style='italic')

    def flow(self, pts, label=None, lx=None, ly=None, anchor='middle', bg=True):
        self.path(pts, arrow='fill', color='#222', sw=1.5)
        if label:
            self.text(lx, ly, label, 11.5, anchor=anchor, fill=RED, bg=bg)

    # ---------- UML shapes ----------
    def frame(self, x, y, w, h, title, subtitle, fill, tabw=300):
        self.rect(x, y + 28, w, h - 28, fill=fill, stroke=NAVY, sw=1.6)
        self.rect(x, y, tabw, 28, fill=fill, stroke=NAVY, sw=1.6)
        self.text(x + 12, y + 20, title, 15, 'bold', 'start', NAVY)
        if subtitle:
            self.text(x + 14, y + 50, subtitle, 12.5, anchor='start', fill=GREY, style='italic')

    def component(self, x, y, w, h, name, subs=(), stereo='«component»', fill='#fff',
                  top=False, icon=True, name_size=14, stroke=BLUE):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.6, rx=3)
        if icon:
            self.raw(f'<use href="#cmp" x="{x + w - 26}" y="{y + 7}" width="18" height="20"/>')
        cx = x + w / 2
        total = 13 + name_size + 4 + 14 * len(subs)
        y0 = y + 20 if top else y + (h - total) / 2 + 11
        self.text(cx, y0, stereo, 11, fill=GREY)
        self.text(cx, y0 + name_size + 4, name, name_size, 'bold')
        for i, s in enumerate(subs):
            self.text(cx, y0 + name_size + 21 + i * 14, s, 11.5, fill=RED)

    def artifact(self, x, y, w, h, name, subs=(), stereo='«artifact»'):
        self.rect(x, y, w, h, fill=A_FILL, stroke='#a8862a', sw=1.4)
        self.raw(f'<use href="#art" x="{x + w - 24}" y="{y + 7}" width="16" height="20"/>')
        cx = x + w / 2
        total = 13 + 18 + 14 * len(subs)
        y0 = y + (h - total) / 2 + 11
        self.text(cx, y0, stereo, 11, fill=GREY)
        self.text(cx, y0 + 18, name, 13.5, 'bold')
        for i, s in enumerate(subs):
            self.text(cx, y0 + 34 + i * 14, s, 11.5, fill=RED)

    def port(self, x, y):
        self.rect(x - 6, y - 6, 12, 12, fill='#fff', stroke=NAVY, sw=1.5)

    def lollipop(self, cx, cy, r=10):
        self.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{NAVY}" stroke-width="1.6"/>')

    def socket(self, cx, cy, side='left', r=16):
        if side == 'left':
            d = f'M{cx},{cy - r} A{r},{r} 0 0 0 {cx},{cy + r}'
        else:  # requirer above
            d = f'M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}'
        self.raw(f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="1.6"/>')

    def assembly_h(self, x1, x2, cy, cx, label, ly=None):
        """required side at x1 (left), provided side at x2 (right), ball at cx"""
        self.path([(x1, cy), (cx - 16, cy)], arrow=None, color=NAVY, sw=1.5)
        self.path([(cx + 10, cy), (x2, cy)], arrow=None, color=NAVY, sw=1.5)
        self.socket(cx, cy, 'left')
        self.lollipop(cx, cy)
        self.text(cx, ly if ly else cy - 22, label, 11.5, 'bold', fill=NAVY, bg=True)

    def node(self, x, y, w, h, stereo, name, sub=None, d=18):
        self.raw(f'<polygon points="{x},{y} {x + d},{y - d} {x + w + d},{y - d} {x + w},{y}" '
                 f'fill="#d9e4f2" stroke="{NAVY}" stroke-width="1.5"/>')
        self.raw(f'<polygon points="{x + w},{y} {x + w + d},{y - d} {x + w + d},{y + h - d} {x + w},{y + h}" '
                 f'fill="#c4d4ea" stroke="{NAVY}" stroke-width="1.5"/>')
        self.rect(x, y, w, h, fill='#f4f8fd', stroke=NAVY, sw=1.5)
        cx = x + w / 2
        self.text(cx, y + 24, stereo, 11.5, fill=GREY)
        self.text(cx, y + 45, name, 17, 'bold', fill=NAVY)
        if sub:
            self.text(cx, y + 64, sub, 12, fill=GREY)

    def env(self, x, y, w, h, name):
        self.rect(x, y, w, h, fill='#fff', stroke=BLUE, sw=1.4, rx=6)
        self.text(x + w / 2, y + 20, '«executionEnvironment»', 11, fill=GREY)
        self.text(x + w / 2, y + 39, name, 14, 'bold')

    def package(self, x, y, w, h, name, items=(), fill='#fff', size=11):
        tw = max(90, len(name) * 8.5 + 24)
        self.rect(x, y - 22, tw, 22, fill=fill, stroke=NAVY, sw=1.5)
        self.rect(x, y, w, h, fill=fill, stroke=NAVY, sw=1.5)
        self.text(x + 10, y - 6, name, 13, 'bold', 'start', NAVY)
        for i, t in enumerate(items):
            self.text(x + 12, y + 20 + i * 15, t, size, anchor='start')

    def note(self, x, y, w, h, items, size=11.5):
        f = 12
        self.raw(f'<polygon points="{x},{y} {x + w - f},{y} {x + w},{y + f} {x + w},{y + h} {x},{y + h}" '
                 f'fill="{N_FILL}" stroke="#b59f3b" stroke-width="1.2"/>')
        self.raw(f'<polyline points="{x + w - f},{y} {x + w - f},{y + f} {x + w},{y + f}" '
                 f'fill="none" stroke="#b59f3b" stroke-width="1.2"/>')
        self.lines(x + 10, y + 18, items, size, anchor='start', fill='#4a4020')

    def cylinder(self, x, y, w, h, fill='#fff', ry=16):
        rx = w / 2
        self.raw(f'<path d="M{x},{y + ry} A{rx},{ry} 0 0 1 {x + w},{y + ry} V{y + h - ry} '
                 f'A{rx},{ry} 0 0 1 {x},{y + h - ry} Z" fill="{fill}" stroke="{NAVY}" stroke-width="1.6"/>')
        self.raw(f'<ellipse cx="{x + rx}" cy="{y + ry}" rx="{rx}" ry="{ry}" fill="{fill}" '
                 f'stroke="{NAVY}" stroke-width="1.6"/>')

    def state(self, x, y, w, h, name, internal=()):
        self.rect(x, y, w, h, fill='#fff', stroke=BLUE, sw=1.6, rx=14)
        if internal:
            self.text(x + w / 2, y + 24, name, 14, 'bold')
            self.path([(x, y + 34), (x + w, y + 34)], arrow=None, color=BLUE, sw=1)
            self.lines(x + w / 2, y + 52, internal, 11, fill=GREY)
        else:
            self.text(x + w / 2, y + h / 2 + 5, name, 14, 'bold')

    def initial(self, cx, cy):
        self.raw(f'<circle cx="{cx}" cy="{cy}" r="9" fill="#222"/>')

    def final(self, cx, cy):
        self.raw(f'<circle cx="{cx}" cy="{cy}" r="11" fill="#fff" stroke="#222" stroke-width="1.6"/>')
        self.raw(f'<circle cx="{cx}" cy="{cy}" r="6.5" fill="#222"/>')

    def action(self, cx, cy, w, h, name, subs=()):
        self.rect(cx - w / 2, cy - h / 2, w, h, fill='#fff', stroke=BLUE, sw=1.6, rx=16)
        total = 15 + 14 * len(subs)
        y0 = cy - total / 2 + 11
        self.text(cx, y0, name, 13.5, 'bold')
        for i, s in enumerate(subs):
            self.text(cx, y0 + 17 + i * 14, s, 11, fill=GREY)

    def diamond(self, cx, cy, r=20):
        self.raw(f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" '
                 f'fill="#fff" stroke="{BLUE}" stroke-width="1.6"/>')

    # ---------- output ----------
    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">\n'
                f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n<defs>\n'
                '<marker id="open" markerWidth="12" markerHeight="12" refX="11" refY="6" orient="auto" '
                'markerUnits="userSpaceOnUse"><path d="M1,1 L11,6 L1,11" fill="none" stroke="#333" stroke-width="1.5"/></marker>\n'
                '<marker id="fill" markerWidth="13" markerHeight="12" refX="12" refY="6" orient="auto" '
                'markerUnits="userSpaceOnUse"><path d="M0,1 L12,6 L0,11 z" fill="#222"/></marker>\n'
                '<marker id="fat" markerWidth="20" markerHeight="20" refX="16" refY="10" orient="auto" '
                'markerUnits="userSpaceOnUse"><path d="M0,2 L18,10 L0,18 z" fill="#1f3a68"/></marker>\n'
                f'<symbol id="cmp" viewBox="0 0 20 22"><rect x="5" y="1" width="14" height="20" fill="#fff" stroke="{NAVY}" stroke-width="1.4"/>'
                f'<rect x="1" y="5" width="8" height="4" fill="#fff" stroke="{NAVY}" stroke-width="1.4"/>'
                f'<rect x="1" y="13" width="8" height="4" fill="#fff" stroke="{NAVY}" stroke-width="1.4"/></symbol>\n'
                '<symbol id="art" viewBox="0 0 18 22"><path d="M1,1 H11 L17,7 V21 H1 Z" fill="#fff" stroke="#7a6320" stroke-width="1.3"/>'
                '<path d="M11,1 V7 H17" fill="none" stroke="#7a6320" stroke-width="1.3"/></symbol>\n'
                '</defs>\n')
        title = f'<text x="{self.w / 2}" y="44" font-size="26" font-weight="bold" text-anchor="middle" fill="{NAVY}">{esc(self.title)}</text>\n'
        if self.subtitle:
            title += f'<text x="{self.w / 2}" y="70" font-size="14" font-style="italic" text-anchor="middle" fill="{GREY}">{esc(self.subtitle)}</text>\n'
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
            f.write(head + title + '\n'.join(self.p) + '\n</svg>\n')


# =====================================================================================
# 7. Component diagram (development view)
# =====================================================================================
def component_diagram():
    s = Svg(1800, 1030, 'OpportuNest – Component Diagram (development view)',
            '3-tier, layered client–server · drawn from the code in frontend/, backend/ and database/')
    s.frame(30, 80, 390, 870, 'Presentation tier', 'frontend/ — HTML, CSS, JavaScript', P_FILL, tabw=250)
    s.frame(460, 80, 960, 870, 'Business logic tier', 'backend/ — Node.js + Express REST API', B_FILL, tabw=250)
    s.frame(1490, 80, 280, 870, 'Data tier', 'MySQL / MariaDB (XAMPP)', D_FILL, tabw=150)

    # ---- frontend ----
    s.component(60, 140, 320, 320, 'UI Pages', ['+ css/style.css'], top=True)
    pages = ['index.html – log in / register', 'opportunities.html – search + filters',
             'bookmarks.html – saved listings', 'applications.html – tracker',
             'manage.html – listings + validation', 'profile.html – field, level, interests']
    for i, n in enumerate(pages):
        s.rect(80, 205 + i * 40, 280, 32, fill=P_FILL, stroke='#8fb0d9', rx=4, sw=1)
        s.text(220, 226 + i * 40, n, 12)
    s.component(60, 500, 320, 80, 'layout.js', ['navbar + notification bell'])
    s.component(60, 610, 320, 80, 'auth.js  (Auth)', ['JWT + user kept in localStorage'])
    s.component(60, 720, 320, 100, 'api.js  (ApiClient)', ['fetch() + "Authorization: Bearer <JWT>"',
                                                          'turns HTTP errors into messages'])
    s.dep([(220, 460), (220, 500)], '«use»', 228, 485, 'start')
    s.dep([(220, 580), (220, 610)], '«use»', 228, 599, 'start')
    s.dep([(220, 720), (220, 690)], '«use» Auth.token()', 228, 709, 'start')
    s.dep([(60, 420), (45, 420), (45, 790), (60, 790)])
    s.text(40, 610, '«use» api()', 11, fill=RED, style='italic', rotate=-90)

    # ---- interfaces between tiers ----

    # ---- backend ----
    for x, t in [(770, 'Controllers'), (995, 'Services'), (1225, 'Repositories')]:
        s.text(x, 152, t, 13.5, 'bold', fill=NAVY)
    s.component(490, 165, 150, 625, 'server.js', ['(Express app)'], top=True)
    s.lines(500, 240, ['• creates repositories,', '  services, controllers', '  (dependency injection)', '',
                       '• attaches observers', '  to ApplicationService', '', '• mounts /api routers', '',
                       '• serves frontend/', '', '• JSON error handler'], 11.5, lh=17, anchor='start')
    rows = [  # y, h, controller, ctrl sub, service, service sub, repository
        (165, 86, 'AuthController', '/api/auth · /api/users/me', 'AuthService', 'register · login · profile', 'UserRepository'),
        (270, 150, 'OpportunityController', '/api/opportunities', 'OpportunityService', None, 'OpportunityRepository'),
        (440, 86, 'BookmarkController', '/api/bookmarks', 'BookmarkService', 'checks opportunity exists', 'BookmarkRepository'),
        (546, 86, 'NotificationController', '/api/notifications', 'NotificationService', 'list · mark all read', 'NotificationRepository'),
        (652, 86, 'ApplicationController', '/api/applications', 'ApplicationService', 'Subject (Observer pattern)', 'ApplicationRepository'),
    ]
    for y, h, c, cs, sv, ss, r in rows:
        mid = y + h // 2
        s.component(680, y, 180, h, c, [cs], name_size=13)
        if ss is None:
            s.component(900, y, 190, h, sv, [], top=True, name_size=13)
            s.component(915, y + 52, 160, 88, 'OpportunityFactory',
                        ['Factory Method →', 'Internship · Hackathon ·', 'Scholarship (models/)'],
                        fill=A_FILL, icon=False, name_size=12)
        else:
            s.component(900, y, 190, h, sv, [ss], name_size=13)
        s.component(1130, y, 190, h, r, [], name_size=12.5)
        s.dep([(640, mid), (680, mid)])
        s.dep([(860, mid), (900, mid)])
        s.dep([(1090, mid), (1130, mid)])
        s.path([(1320, mid), (1350, mid)], dashed=True, arrow=None)
    s.path([(1350, 208), (1350, 850)], dashed=True, arrow=None)
    s.dep([(1350, 850), (1320, 850)])
    s.text(1364, 520, '«use» Database.getInstance()', 11, fill=RED, style='italic', rotate=90)

    # bottom row
    s.component(490, 822, 150, 90, 'utils/', ['jwt.js · password.js', '(scrypt) · AppError'], name_size=13)
    s.component(680, 822, 180, 90, 'middleware/auth.js', ['requireAuth', 'requireRole(...roles)'], name_size=13)
    s.component(900, 822, 190, 90, 'Observers', ['InAppNotifier → bell', 'EmailNotifier (simulated)'], name_size=13)
    s.component(1130, 822, 190, 90, 'db/Database.js', ['Singleton', 'one mysql2 pool'], name_size=13)
    s.dep([(770, 738), (770, 822)], '«use» (every route)', 778, 786, 'start')
    s.dep([(680, 867), (640, 867)])
    # ApplicationService requires ApplicationObserver, Observers provide it (assembly)
    s.path([(995, 738), (995, 784)], arrow=None, color=NAVY, sw=1.5)
    s.socket(995, 800, 'up')
    s.lollipop(995, 800)
    s.path([(995, 810), (995, 822)], arrow=None, color=NAVY, sw=1.5)
    s.text(1013, 792, 'ApplicationObserver', 11, 'bold', 'start', NAVY)
    s.text(1013, 806, '.update()', 11, 'bold', 'start', NAVY)
    # InAppNotifier -> NotificationRepository (hop over the Application row arrow)
    s.pathd('M1090,845 L1110,845 L1110,703 A8,8 0 0 0 1110,687 L1110,612 L1130,612', dashed=True)
    # SQL connection
    s.port(1320, 880)
    s.assembly_h(1320, 1520, 880, 1455, 'SQL', ly=915)
    s.text(1455, 930, 'TCP 3306', 11, fill=NAVY, bg=True)

    # ---- data tier ----
    s.cylinder(1520, 630, 220, 270, fill='#fff')
    s.text(1630, 700, '«database»', 11, fill=GREY)
    s.text(1630, 722, 'MySQL / MariaDB', 15, 'bold')
    s.text(1630, 742, 'database: opportunest', 12.5)
    s.lines(1630, 770, ['users', 'opportunities', 'bookmarks', 'applications', 'notifications'], 11.5, fill=RED)
    s.note(1510, 140, 240, 92, ['EmailNotifier only prints the', 'email in the server console', '(simulated). A real SMTP', 'server is future work (FR7).'])
    s.note(1510, 255, 240, 75, ['schema.sql + seed.sql are', 'loaded once by setup.js', '(npm run setup).'])

    s.port(380, 300); s.port(490, 300)
    s.assembly_h(380, 490, 300, 440, 'HTTP GET pages', ly=336)
    s.port(380, 770); s.port(490, 770)
    s.assembly_h(380, 490, 770, 440, 'REST /api/* JSON', ly=806)
    s.text(490, 940, 'Also: BookmarkService and ApplicationService read OpportunityRepository (to check the opportunity exists); '
           'AuthService uses utils/ (scrypt, JWT).', 11, anchor='start', fill=GREY, style='italic')

    # ---- legend ----
    y = 990
    s.lollipop(50, y - 4); s.text(66, y, 'provided interface', 12, anchor='start')
    s.socket(220, y - 4, 'left'); s.text(214 + 22, y, 'required interface', 12, anchor='start')
    s.port(400, y - 4); s.text(414, y, 'port', 12, anchor='start')
    s.path([(470, y - 4), (520, y - 4)], arrow=None, color=NAVY, sw=1.5)
    s.text(528, y, 'assembly connector (required ⟶ provided)', 12, anchor='start')
    s.dep([(820, y - 4), (870, y - 4)]); s.text(878, y, 'dependency («use»)', 12, anchor='start')
    s.raw(f'<use href="#cmp" x="1030" y="{y - 16}" width="18" height="20"/>')
    s.text(1056, y, 'component', 12, anchor='start')
    s.save('7_component_diagram.svg')


# =====================================================================================
# 8. Deployment diagram (physical view)
# =====================================================================================
def deployment_diagram():
    s = Svg(1690, 900, 'OpportuNest – Deployment Diagram (physical view)',
            'nodes, execution environments, artifacts and communication paths')
    # client
    s.node(30, 230, 390, 470, '«device»', 'User PC / phone', 'student, club member or admin')
    s.env(55, 310, 340, 370, 'Web browser (Chrome / Edge / Firefox)')
    s.artifact(75, 370, 300, 80, 'frontend pages (*.html)', ['index, opportunities, bookmarks,', 'applications, manage, profile'])
    s.artifact(75, 480, 300, 70, 'js/api.js · auth.js · layout.js', ['+ css/style.css'])
    s.artifact(75, 580, 300, 70, 'localStorage', ['opportunest_token (JWT), opportunest_user'], stereo='«storage»')
    s.dep([(225, 450), (225, 480)], '«use»', 233, 469, 'start')
    s.dep([(225, 550), (225, 580)], '«use»', 233, 569, 'start')

    # application server
    s.node(600, 170, 460, 600, '«device»', 'Application server', 'demo: the team laptop (localhost)')
    s.env(625, 250, 410, 500, 'Node.js runtime')
    s.artifact(645, 295, 370, 65, 'server.js', ['Express app · listens on port 3000'])
    s.artifact(645, 385, 370, 85, 'backend/ modules', ['controllers/ services/ repositories/ models/',
                                                       'factories/ observers/ db/ middleware/ utils/'])
    s.artifact(645, 495, 370, 65, 'node_modules/', ['express 4 · mysql2 3 (npm install)'])
    s.artifact(645, 585, 370, 65, 'config.js', ['port, database login, JWT secret'])
    s.artifact(645, 675, 370, 62, 'frontend/ (static files)', ['sent to the browser by express.static'])
    s.dep([(830, 360), (830, 385)])
    s.dep([(830, 470), (830, 495)])
    s.dep([(645, 430), (633, 430), (633, 617), (645, 617)])
    s.dep([(1015, 327), (1027, 327), (1027, 706), (1015, 706)])
    s.text(1016, 520, '«serve»', 11, fill=RED, style='italic', rotate=90)

    # database server
    s.node(1200, 240, 440, 430, '«device»', 'Database server', 'demo: the same laptop (XAMPP)')
    s.env(1225, 320, 390, 320, 'MySQL / MariaDB — port 3306')
    s.artifact(1245, 380, 350, 115, 'opportunest', ['users · opportunities · bookmarks', 'applications · notifications',
                                                     '(foreign keys, UNIQUE pairs)'], stereo='«schema»')
    s.artifact(1245, 530, 350, 80, 'database/schema.sql + seed.sql', ['run by setup.js (npm run setup)'])
    s.dep([(1420, 530), (1420, 495)], '«create»', 1428, 518, 'start')

    # communication paths
    s.path([(438, 450), (600, 450)], arrow=None, color='#222', sw=2)
    s.text(519, 436, 'HTTP (port 3000)', 12, 'bold', fill=RED, bg=True)
    s.text(519, 472, 'pages + JSON + JWT', 11.5, fill=GREY, bg=True)
    s.text(446, 490, '0..*', 11, anchor='start'); s.text(592, 490, '1', 11, anchor='end')
    s.path([(1078, 450), (1200, 450)], arrow=None, color='#222', sw=2)
    s.text(1139, 436, 'TCP/IP (port 3306)', 12, 'bold', fill=RED, bg=True)
    s.text(1139, 472, 'SQL via mysql2', 11.5, fill=GREY, bg=True)
    s.text(1086, 490, '1', 11, anchor='start'); s.text(1192, 490, '1', 11, anchor='end')

    s.rect(30, 800, 1630, 70, fill='#f5f5f5', stroke='#bbb', sw=1, rx=4)
    s.lines(46, 828, ['Demo setup: all three nodes are the same Windows PC — MySQL is started in XAMPP, the API with "npm start", '
                      'and the app is opened at http://localhost:3000.',
                      'The tiers only talk over the network (HTTP, TCP 3306), so each node can be moved to its own machine by '
                      'changing config.js. No mail server is used yet: emails are simulated in the console.'],
            12.5, lh=22, anchor='start')
    s.save('8_deployment_diagram.svg')


# =====================================================================================
# 9. Package diagram (logical view)
# =====================================================================================
def package_diagram():
    s = Svg(1520, 950, 'OpportuNest – Package Diagram (logical view)',
            'how the code is split into packages (folders) and which package depends on which')
    s.package(30, 150, 240, 360, 'frontend', ['pages/', '  index.html · opportunities.html',
                                               '  bookmarks.html · applications.html', '  manage.html · profile.html', '',
                                               'js/', '  api.js  (ApiClient)', '  auth.js  (Auth)',
                                               '  layout.js  (navbar, bell)', '', 'css/', '  style.css'], fill=P_FILL)
    s.package(300, 140, 970, 770, 'backend', [], fill=B_FILL)
    s.rect(565, 170, 215, 55, fill='#fff', stroke=BLUE, rx=3)
    s.text(672, 193, 'server.js', 13.5, 'bold')
    s.text(672, 212, 'composition root (wires all objects)', 11, fill=GREY)

    c = [315, 565, 805, 1035]
    W = 215
    s.package(c[1], 280, W, 105, 'controllers', ['authController · opportunityController',
                                                 'bookmarkController · applicationController',
                                                 'notificationController · handle'], size=10.5)
    s.package(c[2], 280, W, 105, 'middleware', ['auth.js: requireAuth,', '            requireRole'])
    s.package(c[0], 450, 200, 105, 'observers', ['ApplicationObserver «interface»', 'InAppNotifier', 'EmailNotifier'])
    s.package(c[1], 450, W, 105, 'services', ['AuthService · OpportunityService', 'BookmarkService',
                                              'ApplicationService «subject»', 'NotificationService'])
    s.package(c[2], 450, W, 105, 'factories', ['OpportunityFactory «abstract»', 'InternshipFactory',
                                               'HackathonFactory', 'ScholarshipFactory'])
    s.package(c[3], 450, W, 105, 'utils', ['AppError', 'jwt  (sign, verify)', 'password  (scrypt)'])
    s.package(c[1], 620, W, 105, 'repositories', ['UserRepository', 'OpportunityRepository', 'BookmarkRepository',
                                                  'ApplicationRepository', 'NotificationRepository'])
    s.package(c[2], 620, W, 105, 'models', ['Opportunity «abstract»', 'Internship', 'Hackathon', 'Scholarship'])
    s.package(c[1], 790, W, 80, 'db', ['Database «singleton»', 'mysql2 connection pool'])
    s.package(1300, 730, 195, 170, 'database', ['schema.sql', 'seed.sql', '', 'tables: users,', 'opportunities, bookmarks,',
                                               'applications, notifications'], fill=D_FILL)

    s.dep([(740, 225), (740, 280)], '«use»', 748, 257, 'start')
    s.dep([(565, 197), (270, 197)], '«serve» static files', 418, 188)
    s.dep([(270, 330), (565, 330)], '«HTTP / JSON» fetch /api', 418, 321)
    s.dep([(780, 330), (805, 330)])
    s.dep([(740, 385), (740, 450)], '«use»', 748, 422, 'start')
    s.dep([(1020, 340), (1200, 340), (1200, 450)], '«import»', 1110, 332)
    s.dep([(780, 470), (793, 470), (793, 418), (1150, 418), (1150, 450)], '«import» AppError', 1000, 410)
    s.dep([(780, 505), (805, 505)])
    s.dep([(565, 505), (515, 505)], '«notify»', 540, 497)
    s.dep([(740, 555), (740, 620)], '«use»', 748, 592, 'start')
    s.dep([(900, 555), (900, 620)], '«import»', 908, 592, 'start')
    s.dep([(1020, 672), (1100, 672), (1100, 555)], '«import»', 1108, 610, 'start')
    s.dep([(415, 555), (415, 672), (565, 672)], '«use»', 490, 664)
    s.dep([(740, 725), (740, 790)], '«import»', 748, 762, 'start')
    s.dep([(780, 830), (1300, 830)], '«SQL» via mysql2', 1040, 822)

    s.text(320, 893, 'Dashed arrow = dependency: the package at the tail uses or imports the package at the head. '
           'server.js also creates the services and repositories and attaches the observers.',
           11.5, anchor='start', fill=GREY, style='italic')
    s.save('9_package_diagram.svg')


# =====================================================================================
# 10. Activity diagram (process view): publish + validate a listing
# =====================================================================================
def activity_diagram():
    s = Svg(1400, 1680, 'OpportuNest – Activity Diagram: publish and validate a listing',
            'process view · FR5 (add listing) and FR6 (admin validates) · follows OpportunityService.create() and setStatus()')
    lanes = [(40, 400, 'Club member (browser)', P_FILL), (440, 520, 'OpportuNest server (Express API)', B_FILL),
             (960, 400, 'Admin (browser)', D_FILL)]
    for x, w, t, f in lanes:
        s.rect(x, 88, w, 1572, fill=f, stroke=NAVY, sw=1.4)
        s.rect(x, 88, w, 40, fill='#fff', stroke=NAVY, sw=1.4)
        s.text(x + w / 2, 114, t, 15, 'bold', fill=NAVY)

    s.initial(240, 160)
    s.flow([(240, 169), (240, 202)])
    s.action(240, 235, 300, 64, 'Fill in the listing form', ['manage.html: type, title, organization,', 'deadline + type-specific fields'])
    s.flow([(240, 267), (240, 302)])
    s.action(240, 330, 300, 56, 'Submit the form', ['api("POST", "/opportunities", data)'])
    s.flow([(390, 330), (540, 330)])

    s.action(700, 330, 320, 56, 'Check login and role', ['requireAuth · requireRole(CLUB_MEMBER, ADMIN)'])
    s.flow([(700, 358), (700, 395)])
    s.diamond(700, 415)
    s.text(728, 420, 'token valid and role allowed?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 435), (700, 467)], '[yes]', 708, 456, 'start', bg=False)
    s.action(700, 495, 320, 56, 'Pick the concrete factory', ['Internship- / Hackathon- / ScholarshipFactory'])
    s.flow([(700, 523), (700, 560)])
    s.diamond(700, 580)
    s.text(728, 585, 'type known?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 600), (700, 637)], '[yes]', 708, 624, 'start', bg=False)
    s.action(700, 665, 320, 56, 'factory.publish(data)', ['createOpportunity() + validate()'])
    s.flow([(700, 693), (700, 730)])
    s.diamond(700, 750)
    s.text(728, 746, 'valid? (required fields,', 11, anchor='start', style='italic', fill=GREY)
    s.text(728, 760, 'deadline, type rules)', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 770), (700, 815)], '[yes]', 708, 797, 'start', bg=False)
    s.diamond(700, 835)
    s.text(728, 862, 'who creates it?', 11, anchor='start', style='italic', fill=GREY)

    # error branches -> merge -> show error -> back to the form
    s.path([(680, 415), (480, 415), (480, 838)], arrow='fill', color='#222', sw=1.5)
    s.path([(680, 580), (480, 580)], arrow=None, color='#222', sw=1.5)
    s.path([(680, 750), (480, 750)], arrow=None, color='#222', sw=1.5)
    s.text(590, 408, '[no] 401 / 403', 11.5, fill=RED, bg=True)
    s.text(590, 573, '[no] 400', 11.5, fill=RED, bg=True)
    s.text(590, 743, '[no] 400', 11.5, fill=RED, bg=True)
    s.diamond(480, 860)
    s.flow([(460, 860), (390, 860)])
    s.action(240, 860, 300, 56, 'Show the error message', ['api.js throws · the page displays it'])
    s.flow([(90, 860), (62, 860), (62, 235), (90, 235)])
    s.text(55, 560, '[fix and resubmit]', 11.5, fill=RED, rotate=-90)

    # status by role
    s.flow([(680, 835), (590, 835), (590, 887)], '[club member]', 606, 826, bg=True)
    s.flow([(720, 835), (810, 835), (810, 887)], '[admin]', 790, 826, bg=True)
    s.action(590, 915, 170, 56, 'status = PENDING')
    s.action(810, 915, 170, 56, 'status = VALIDATED')
    s.path([(590, 943), (590, 985), (680, 985)], arrow='fill', color='#222', sw=1.5)
    s.path([(810, 943), (810, 985), (720, 985)], arrow='fill', color='#222', sw=1.5)
    s.diamond(700, 985)
    s.flow([(700, 1005), (700, 1037)])
    s.action(700, 1065, 340, 56, 'Save the listing', ['OpportunityRepository.insert() → INSERT INTO opportunities'])
    s.flow([(700, 1093), (700, 1130)])
    s.diamond(700, 1150)
    s.text(672, 1140, 'status?', 11, anchor='end', style='italic', fill=GREY)
    s.flow([(720, 1150), (1030, 1150)], '[PENDING] waits for an admin', 870, 1141)
    s.flow([(700, 1170), (700, 1450)], '[VALIDATED]', 692, 1300, 'end', bg=False)

    # admin lane
    s.action(1160, 1150, 260, 56, 'Open "Manage & validate"', ['GET /api/opportunities/pending'])
    s.flow([(1160, 1178), (1160, 1207)])
    s.action(1160, 1235, 260, 56, 'Review the listing', ['title, organization, deadline, link'])
    s.flow([(1160, 1263), (1160, 1292)])
    s.action(1160, 1320, 260, 56, 'Validate or reject it', ['PATCH /api/opportunities/:id/status'])
    s.flow([(1030, 1320), (950, 1320)])
    s.action(840, 1320, 220, 56, 'setStatus()', ['UPDATE opportunities SET status'])
    s.flow([(840, 1348), (840, 1385)])
    s.diamond(840, 1405)
    s.path([(840, 1425), (840, 1470), (720, 1470)], arrow='fill', color='#222', sw=1.5)
    s.text(848, 1450, '[VALIDATED]', 11.5, anchor='start', fill=RED)
    s.flow([(860, 1405), (1160, 1405), (1160, 1452)], '[REJECTED]', 1010, 1397)
    s.action(1160, 1480, 280, 56, 'Listing stays hidden', ['club member sees REJECTED in "My listings"'])
    s.flow([(1160, 1508), (1160, 1549)])
    s.final(1160, 1560)

    s.diamond(700, 1470)
    s.flow([(700, 1490), (700, 1522)])
    s.action(700, 1550, 360, 56, 'Listing is visible to students', ['search returns VALIDATED listings with deadline ≥ today'])
    s.flow([(700, 1578), (700, 1619)])
    s.final(700, 1630)
    s.save('10_activity_diagram_publish_listing.svg')


# =====================================================================================
# 11. State machine diagrams (process view)
# =====================================================================================
def state_diagrams():
    s = Svg(1500, 1020, 'OpportuNest – State Machine Diagrams (process view)',
            'the two status columns of the database and what changes them in the code')
    # ---- 1) opportunity ----
    s.text(40, 100, '1) Opportunity listing — opportunities.status (FR5, FR6)', 16, 'bold', 'start', NAVY)
    s.rect(180, 112, 1150, 378, fill='#fafcff', stroke='#8fa6c8', sw=1.4, rx=22)
    s.text(196, 136, 'Listing exists', 13, 'bold', 'start', GREY)
    s.initial(110, 300)
    s.flow([(119, 300), (230, 300)])
    s.text(150, 290, 'create', 11, fill=RED, bg=True)
    s.text(150, 318, '[club member]', 10.5, fill=RED, bg=True)
    s.state(230, 255, 180, 90, 'PENDING', ['hidden from students', 'edit [owner] / re-validate'])
    # composite VALIDATED
    s.rect(560, 170, 450, 250, fill='#fff', stroke=BLUE, sw=1.6, rx=18)
    s.text(785, 194, 'VALIDATED', 14, 'bold')
    s.path([(560, 204), (1010, 204)], arrow=None, color=BLUE, sw=1)
    s.initial(598, 315)
    s.flow([(607, 315), (630, 315)])
    s.state(630, 275, 140, 80, 'Open', ['shown in search'])
    s.state(850, 275, 140, 80, 'Deadline passed', ['hidden from search'])
    s.flow([(770, 315), (850, 315)])
    s.text(810, 287, 'when deadline', 10.5, fill=RED)
    s.text(810, 300, '< today', 10.5, fill=RED)
    s.text(785, 395, 'edit [owner] / re-validate (status kept)', 11, fill=GREY, style='italic')
    s.state(1120, 255, 190, 90, 'REJECTED', ['hidden from students', 'owner sees it in My listings'])

    s.path([(110, 291), (110, 152), (785, 152), (785, 170)], arrow='fill', color='#222', sw=1.5)
    s.text(450, 146, 'create [admin] / published directly', 11.5, fill=RED, bg=True)
    s.flow([(410, 290), (560, 290)], 'validate [admin]', 485, 281)
    s.flow([(1010, 280), (1120, 280)], 'reject [admin]', 1065, 271)
    s.flow([(1120, 322), (1010, 322)], 'validate [admin]', 1065, 340)
    s.flow([(320, 345), (320, 455), (1215, 455), (1215, 345)], 'reject [admin] / PATCH /api/opportunities/:id/status', 770, 449)
    s.flow([(1330, 300), (1429, 300)])
    s.final(1440, 300)
    s.text(1385, 278, 'delete', 11, fill=RED, bg=True)
    s.text(1385, 292, '[owner / admin]', 10.5, fill=RED, bg=True)
    s.text(180, 515, 'Note: schema.sql also lists ARCHIVED, but no code sets it yet. Editing a listing (PUT) runs factory.publish() '
           'again and keeps the status.', 11.5, anchor='start', fill=GREY, style='italic')

    # ---- 2) application ----
    s.text(40, 590, '2) Student application — applications.status (FR4)', 16, 'bold', 'start', NAVY)
    s.rect(180, 610, 1150, 340, fill='#fafcff', stroke='#8fa6c8', sw=1.4, rx=22)
    s.text(196, 634, 'Tracked application', 13, 'bold', 'start', GREY)
    s.note(380, 648, 560, 54, ['Each arrow = the student changes the status (PATCH /api/applications/:id).',
                               'On every change: / notifyObservers() → InAppNotifier (bell) + EmailNotifier.'])
    s.initial(110, 800)
    s.flow([(119, 800), (230, 800)])
    s.text(150, 822, 'track', 10.5, fill=RED, bg=True)
    s.text(150, 838, 'POST /applications', 10, fill=RED, bg=True)
    s.state(230, 765, 170, 70, 'TO_APPLY', ['saved, not sent yet'])
    s.state(490, 765, 160, 70, 'APPLIED')
    s.state(760, 765, 170, 70, 'INTERVIEW')
    s.state(1080, 712, 170, 62, 'ACCEPTED')
    s.state(1080, 852, 170, 62, 'REJECTED')
    s.flow([(400, 800), (490, 800)], 'applied', 445, 791)
    s.flow([(650, 800), (760, 800)], 'invited', 705, 791)
    s.flow([(930, 785), (1080, 745)], 'accepted', 1000, 752)
    s.flow([(930, 815), (1080, 870)], 'rejected', 1000, 864)
    s.flow([(570, 835), (570, 900), (1080, 900)], 'rejected', 820, 893)
    s.flow([(1330, 800), (1429, 800)])
    s.final(1440, 800)
    s.text(1385, 778, 'remove', 11, fill=RED, bg=True)
    s.text(1385, 792, 'DELETE …/:id', 10.5, fill=RED, bg=True)
    s.text(180, 980, 'The API accepts any of the 5 statuses, so the student can also correct a status (for example INTERVIEW → APPLIED). '
           'The arrows show the normal path.', 11.5, anchor='start', fill=GREY, style='italic')
    s.save('11_state_machine_diagrams.svg')


# =====================================================================================
# 12. N-layer architecture
# =====================================================================================
def n_layer():
    s = Svg(1420, 960, 'OpportuNest – N-Layer Architecture (4 layers)',
            'Richards (2015) layered style applied to the code · separation of concerns, closed layers')
    layers = [
        (110, 'Layer 1', 'Presentation', ['shows data, collects input,', 'receives HTTP requests'], P_FILL, [
            (300, 300, 'Browser — frontend/', ['6 HTML pages + css/style.css', 'js/api.js · auth.js · layout.js']),
            (620, 315, 'API entry — controllers/ + middleware/', ['5 Express routers (/api/...)', 'requireAuth · requireRole'])]),
        (300, 'Layer 2', 'Business', ['functional rules: validation,', 'permissions, statuses'], B_FILL, [
            (300, 200, 'services/', ['Auth · Opportunity', 'Bookmark · Application', 'Notification']),
            (515, 205, 'factories/ + models/', ['Factory Method', 'Internship · Hackathon', 'Scholarship']),
            (735, 200, 'observers/', ['Observer pattern', 'InAppNotifier', 'EmailNotifier'])]),
        (490, 'Layer 3', 'Persistence', ['CRUD with SQL; hides the', 'database from upper layers'], S_FILL, [
            (300, 380, 'repositories/', ['User · Opportunity · Bookmark', 'Application · Notification', 'SQL with ? placeholders']),
            (695, 240, 'db/Database.js', ['Singleton', 'one mysql2 pool (10 connections)'])]),
        (680, 'Layer 4', 'Database', ['stores and returns', 'the data'], D_FILL, [
            (300, 635, 'MySQL / MariaDB — database "opportunest"',
             ['tables: users · opportunities · bookmarks · applications · notifications',
              'foreign keys (ON DELETE CASCADE) · UNIQUE (student_id, opportunity_id)'])]),
    ]
    for y, num, name, desc, fill, boxes in layers:
        s.rect(50, y, 900, 150, fill=fill, stroke=NAVY, sw=1.6, rx=6)
        s.rect(50, y, 235, 150, fill='#fff', stroke=NAVY, sw=1.6, rx=6)
        s.text(167, y + 40, num, 12, fill=GREY)
        s.text(167, y + 66, name, 19, 'bold', fill=NAVY)
        s.lines(167, y + 92, desc, 11.5, fill=GREY)
        for x, w, t, subs in boxes:
            s.rect(x, y + 20, w, 110, fill='#fff', stroke=BLUE, sw=1.3, rx=4)
            s.text(x + w / 2, y + 50, t, 13.5, 'bold')
            s.lines(x + w / 2, y + 74, subs, 11.5, fill=RED)
    for y in (260, 450, 640):
        s.path([(560, y + 2), (560, y + 37)], arrow='fat', color=NAVY, sw=4)
        s.path([(700, y + 37), (700, y + 2)], arrow='fat', color=NAVY, sw=4)
        s.text(548, y + 25, 'calls', 12, 'bold', 'end', NAVY)
        s.text(712, y + 25, 'returns data / errors', 12, 'bold', 'start', NAVY)

    s.text(1185, 98, 'Example — bookmark an opportunity (FR3)', 14, 'bold', fill=NAVY)
    steps = [
        ['Student clicks "Save" on opportunities.html', '→ api("POST", "/bookmarks", {opportunityId})',
         '→ bookmarkController: requireAuth +', '   requireRole("STUDENT")'],
        ['BookmarkService.add():', 'checks that the opportunity exists,', 'otherwise AppError 404'],
        ['BookmarkRepository.insert():', 'INSERT IGNORE INTO bookmarks', '(student_id, opportunity_id) VALUES (?, ?)'],
        ['row saved in the bookmarks table;', 'the UNIQUE pair prevents duplicates'],
    ]
    for i, (y, lines_) in enumerate(zip((110, 300, 490, 680), steps)):
        s.rect(990, y + 10, 390, 130, fill='#fff', stroke='#b9c6da', sw=1.2, rx=6)
        s.raw(f'<circle cx="1015" cy="{y + 35}" r="13" fill="{NAVY}"/>')
        s.text(1015, y + 40, str(i + 1), 13, 'bold', fill='#fff')
        s.lines(1040, y + 40, lines_, 12, lh=19, anchor='start')
        if i < 3:
            s.path([(1185, y + 142), (1185, y + 198)], arrow='fill', color='#999', sw=1.5)

    s.rect(50, 860, 1330, 72, fill='#f5f5f5', stroke='#bbb', sw=1, rx=4)
    s.lines(66, 888, ['Closed layers: a request goes down one layer at a time (page → controller → service → repository → MySQL) '
                      'and the result comes back up.',
                      'Separation of concerns: if a rule changes (e.g. who may validate a listing), only services/ changes — '
                      'the pages and the SQL stay untouched.'], 12.5, lh=22, anchor='start')
    s.save('12_n_layer_architecture.svg')


# =====================================================================================
# 13. 3-tier architecture
# =====================================================================================
def three_tier():
    s = Svg(1500, 890, 'OpportuNest – 3-Tier Architecture',
            'client (presentation) · application server (business logic) · database server (data)')
    panels = [
        (40, 'TIER 1 · PRESENTATION', 'Client — web browser', 'HTML · CSS · JavaScript (no framework)', P_FILL,
         ['• Shows the pages and captures input', '• Light logic only: formats dates,', '   days left, shows errors (api.js)',
          '• Keeps the JWT in localStorage', '• Never talks to MySQL directly']),
        (550, 'TIER 2 · BUSINESS LOGIC', 'Application server', 'Node.js + Express · port 3000', B_FILL,
         ['• Business rules in services/', '• Login + role check on every route', '• Factory Method creates listings',
          '• Observer sends notifications', '• Also serves the frontend files']),
        (1060, 'TIER 3 · DATA', 'Database server', 'MySQL / MariaDB (XAMPP) · port 3306', D_FILL,
         ['• 5 tables: users, opportunities,', '   bookmarks, applications, notifications',
          '• Foreign keys + UNIQUE keys keep', '   the data consistent', '• Only the app server can query it']),
    ]
    for x, tier, name, tech, fill, bullets in panels:
        cx = x + 200
        s.rect(x, 100, 400, 470, fill=fill, stroke=NAVY, sw=1.6, rx=10)
        s.text(cx, 130, tier, 13, 'bold', fill=NAVY)
        if x == 40:
            s.rect(cx - 62, 148, 124, 82, fill='#fff', stroke=NAVY, sw=1.6, rx=6)
            s.rect(cx - 52, 158, 104, 60, fill='#dfeaf7', stroke=NAVY, sw=1)
            s.text(cx, 194, 'OpportuNest', 13, 'bold', fill=NAVY)
            s.rect(cx - 9, 230, 18, 14, fill='#fff', stroke=NAVY, sw=1.4)
            s.rect(cx - 36, 244, 72, 7, fill='#fff', stroke=NAVY, sw=1.4, rx=2)
        elif x == 550:
            for i in range(3):
                s.rect(cx - 55, 150 + i * 33, 110, 27, fill='#fff', stroke=NAVY, sw=1.5, rx=4)
                s.raw(f'<circle cx="{cx - 40}" cy="{163 + i * 33}" r="4" fill="#4caf50"/>')
                s.path([(cx - 20, 163 + i * 33), (cx + 42, 163 + i * 33)], arrow=None, color='#9aa', sw=2)
        else:
            s.cylinder(cx - 52, 148, 104, 105, fill='#fff')
            s.text(cx, 212, 'SQL', 15, 'bold', fill=NAVY)
        s.text(cx, 290, name, 18, 'bold')
        s.text(cx, 312, tech, 12.5, fill=RED)
        s.lines(x + 30, 352, bullets, 13, lh=24, anchor='start')

    for x1, x2, top1, top2, bot in [(440, 550, 'request', 'JSON + JWT', 'HTML / JSON'), (950, 1060, 'SQL query', '? placeholders', 'rows')]:
        cx = (x1 + x2) / 2
        s.path([(x1 + 4, 335), (x2 - 4, 335)], arrow='fill', color='#222', sw=2)
        s.path([(x2 - 4, 375), (x1 + 4, 375)], arrow='fill', color='#222', sw=2)
        s.text(cx, 306, top1, 12, 'bold', fill=RED)
        s.text(cx, 322, top2, 11, fill=RED)
        s.text(cx, 396, 'response', 12, 'bold', fill=RED)
        s.text(cx, 411, bot, 11, fill=RED)

    s.rect(40, 600, 700, 230, fill='#f3faf2', stroke='#8bb88a', sw=1.3, rx=8)
    s.text(60, 630, 'Advantages for OpportuNest', 15, 'bold', 'start', '#2e6b2d')
    s.lines(60, 658, ['• Separation of concerns: pages, rules and data live in frontend/,',
                      '   backend/ and database/',
                      '• Security: passwords hashed (scrypt), SQL only on the server,',
                      '   every API route checks the JWT and the role',
                      '• Scalability: each tier can move to its own machine (config.js only)',
                      '• Easier updates: a rule change in services/ does not touch the UI'], 12.5, lh=24, anchor='start')
    s.rect(760, 600, 700, 230, fill='#fbf3f2', stroke='#c99491', sw=1.3, rx=8)
    s.text(780, 630, 'Disadvantages / costs', 15, 'bold', 'start', '#8a2b2b')
    s.lines(780, 658, ['• More pieces to run: XAMPP (MySQL) + npm start',
                       '• Extra network hops (browser → API → database) add latency',
                       '• Needs a reliable network between the tiers',
                       '• More code than a single monolith for a small app'], 12.5, lh=24, anchor='start')
    s.text(750, 866, 'Compared with 2-tier: the browser never accesses the database. Towards N-tier later: add a separate web '
           'server / API gateway (e.g. Nginx) and a mail server for FR7.', 12, fill=GREY, style='italic')
    s.save('13_3_tier_architecture.svg')


# =====================================================================================
# 14. 4+1 view model
# =====================================================================================
def four_plus_one():
    s = Svg(1500, 950, 'OpportuNest – 4+1 View Model (Kruchten, 1995)',
            'each view answers one question for one group of stakeholders; the scenarios tie them together')
    boxes = [
        (40, 110, 'Logical view', P_FILL, '#d3e3f6', 'What does the system do? (classes, objects, packages)',
         ['2_class_diagram — Opportunity hierarchy, services, observers', '9_package_diagram — backend packages and dependencies'],
         'End users: students, club members, admins'),
        (900, 110, 'Development view', B_FILL, '#d4ead2', 'How is the code organised? (components, layers)',
         ['7_component_diagram — components, interfaces, ports',
          '12_n_layer_architecture — controllers → services → repositories',
          'folders: frontend/, backend/, database/'],
         'Developers, Scrum Master, Product Owner'),
        (40, 580, 'Process view', S_FILL, '#f3e2c0', 'How does it behave at run time? (interactions, states)',
         ['3–6 sequence diagrams — login, search + bookmark,', '      status update (Observer), add listing (Factory)',
          '10_activity_diagram — publish + validate a listing',
          '11_state_machine_diagrams — listing and application status'],
         'System designer, integrators, testers'),
        (900, 580, 'Physical view', D_FILL, '#e6d6ef', 'Where does it run? (nodes, deployment, network)',
         ['8_deployment_diagram — browser PC, Node.js server, MySQL',
          '13_3_tier_architecture — client / app server / DB server'],
         'System engineers, operators (XAMPP + npm start)'),
    ]
    for x, y, t, fill, head, q, items, who in boxes:
        s.rect(x, y, 560, 330, fill=fill, stroke=NAVY, sw=1.6, rx=8)
        s.rect(x, y, 560, 46, fill=head, stroke=NAVY, sw=1.6, rx=8)
        s.text(x + 20, y + 31, t, 19, 'bold', 'start', NAVY)
        s.text(x + 20, y + 78, q, 13, anchor='start', style='italic', fill=GREY)
        s.text(x + 20, y + 112, 'UML diagrams for OpportuNest:', 13, 'bold', 'start')
        s.lines(x + 30, y + 138, ['▪ ' + i if not i.startswith(' ') else '  ' + i for i in items], 12.5, lh=22, anchor='start')
        s.text(x + 20, y + 312, 'Stakeholders: ' + who, 12.5, 'bold', 'start', RED)
    for px, py, cx, cy in [(600, 440, 640, 405), (900, 440, 860, 405), (600, 580, 640, 545), (900, 580, 860, 545)]:
        s.path([(cx, cy), (px, py)], arrow=None, color=NAVY, sw=2)
    s.rect(610, 385, 280, 180, fill='#fff6da', stroke='#b8901f', sw=2, rx=12)
    s.text(750, 418, 'Scenarios', 20, 'bold', fill=NAVY)
    s.text(750, 438, '(use case view, the "+1")', 12, fill=GREY, style='italic')
    s.lines(750, 468, ['1_use_case_diagram', 'Student · Club member · Admin', 'FR1 – FR7 check the 4 views'], 12.5, lh=21)
    s.text(750, 548, 'Stakeholders: all', 12.5, 'bold', fill=RED)
    s.save('14_4plus1_view_model.svg')


component_diagram()
deployment_diagram()
package_diagram()
activity_diagram()
state_diagrams()
n_layer()
three_tier()
four_plus_one()
print('done')
