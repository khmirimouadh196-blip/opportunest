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
    s = Svg(1800, 1250, 'OpportuNest – Component Diagram (development view)',
            '3-tier, layered client–server · drawn from the code in frontend/, backend/ and database/ (use cases v3)')
    s.frame(30, 80, 390, 1060, 'Presentation tier', 'frontend/ — HTML, CSS, JavaScript', P_FILL, tabw=250)
    s.frame(460, 80, 960, 1060, 'Business logic tier', 'backend/ — Python + Flask REST API', B_FILL, tabw=250)
    s.frame(1490, 80, 280, 1060, 'Data tier', 'MySQL / MariaDB (XAMPP)', D_FILL, tabw=150)

    # ---- frontend ----
    s.component(60, 140, 320, 360, 'UI Pages', ['+ css/style.css'], top=True)
    pages = ['index.html – log in / register / club request', 'opportunities.html – browse, filter, apply',
             'bookmarks.html – saved opportunities', 'applications.html – track + notes',
             'manage.html – my listings + applicants', 'admin.html – review, clubs, reports',
             'profile.html – profile + CV upload']
    for i, n in enumerate(pages):
        s.rect(80, 205 + i * 40, 280, 32, fill=P_FILL, stroke='#8fb0d9', rx=4, sw=1)
        s.text(220, 226 + i * 40, n, 11.5)
    s.component(60, 540, 320, 80, 'layout.js', ['navbar + notification bell'])
    s.component(60, 650, 320, 80, 'auth.js  (Auth)', ['JWT + user kept in localStorage'])
    s.component(60, 760, 320, 100, 'api.js  (ApiClient)', ['fetch() + "Authorization: Bearer <JWT>"',
                                                          'file upload (base64) / download'])
    s.dep([(220, 500), (220, 540)], '«use»', 228, 525, 'start')
    s.dep([(220, 620), (220, 650)], '«use»', 228, 639, 'start')
    s.dep([(220, 760), (220, 730)], '«use» Auth.token()', 228, 749, 'start')
    s.dep([(60, 460), (45, 460), (45, 830), (60, 830)])
    s.text(40, 650, '«use» api()', 11, fill=RED, style='italic', rotate=-90)

    # ---- backend ----
    for x, t in [(770, 'Controllers'), (995, 'Services'), (1225, 'Repositories')]:
        s.text(x, 152, t, 13.5, 'bold', fill=NAVY)
    s.component(490, 165, 150, 720, 'app.py', ['(Flask app)'], top=True)
    s.lines(500, 240, ['• creates repositories,', '  services, controllers', '  (dependency injection)', '',
                       '• attaches the observers', '  to the 2 Subjects:', '  OpportunityService,', '  ApplicationService', '',
                       '• mounts /api routers', '', '• serves frontend/', '', '• JSON error handler'], 11.5, lh=17, anchor='start')
    rows = [  # y, h, controller, ctrl sub, service, service sub, repository, repo sub
        (165, 80, 'AuthController', '/api/auth · /api/users/me', 'AuthService', 'register · club request · login', 'UserRepository', []),
        (258, 80, 'CvController', '/api/users/me/cv', 'CvService', 'upload CV · view applicant CV', 'CvRepository', ['files: uploads/cvs/']),
        (351, 160, 'OpportunityController', '/api/opportunities', 'OpportunityService', None, 'OpportunityRepository', ['+ ReviewDecisionRepository']),
        (524, 80, 'BookmarkController', '/api/bookmarks', 'BookmarkService', 'visible listings only', 'BookmarkRepository', []),
        (617, 80, 'ApplicationController', '/api/applications', 'ApplicationService', 'Subject · apply · status', 'ApplicationRepository', ['+ notes']),
        (710, 80, 'AdminController', '/api/admin/...', 'AdminService', 'verify clubs · reports', 'ListingReportRepository', []),
        (803, 80, 'NotificationController', '/api/notifications', 'NotificationService', 'list · mark all read', 'NotificationRepository', []),
    ]
    for y, h, c, cs, sv, ss, r, rs in rows:
        mid = y + h // 2
        s.component(680, y, 180, h, c, [cs], name_size=13)
        if ss is None:
            s.component(900, y, 190, h, sv, ['Subject (Observer)'], top=True, name_size=13)
            s.component(915, y + 64, 160, 86, 'OpportunityFactory',
                        ['Factory Method →', 'Internship · Hackathon ·', 'Scholarship (models/)'],
                        fill=A_FILL, icon=False, name_size=12)
        else:
            s.component(900, y, 190, h, sv, [ss], name_size=13)
        s.component(1130, y, 190, h, r, rs, name_size=12 if len(r) > 21 else 12.5)
        s.dep([(640, mid), (680, mid)])
        s.dep([(860, mid), (900, mid)])
        s.dep([(1090, mid), (1130, mid)])
        s.path([(1320, mid), (1350, mid)], dashed=True, arrow=None)
    s.path([(1350, 205), (1350, 965)], dashed=True, arrow=None)
    s.dep([(1350, 965), (1320, 965)])
    s.text(1364, 560, '«use» Database.get_instance()', 11, fill=RED, style='italic', rotate=90)

    # bottom row
    s.component(490, 920, 150, 90, 'utils/', ['jwt_util.py · password.py', '(scrypt) · AppError'], name_size=13)
    s.component(680, 920, 180, 90, 'middleware/auth.py', ['@require_auth', '@require_role(*roles)'], name_size=13)
    s.component(900, 920, 190, 90, 'Observers', ['InAppNotifier → bell', 'EmailNotifier → Email Service'], name_size=13)
    s.component(1130, 920, 190, 90, 'db/database.py', ['Singleton', 'pool of PyMySQL connections'], name_size=13)
    s.dep([(770, 883), (770, 920)], '«use»', 778, 905, 'start')
    s.dep([(680, 965), (640, 965)])
    # the Subjects require NotificationObserver, the Observers component provides it (assembly)
    s.path([(995, 883), (995, 890)], arrow=None, color=NAVY, sw=1.5)
    s.socket(995, 902, 'up')
    s.lollipop(995, 902)
    s.path([(995, 912), (995, 920)], arrow=None, color=NAVY, sw=1.5)
    s.text(1013, 899, 'NotificationObserver.update()', 10.5, 'bold', 'start', NAVY)
    # InAppNotifier -> NotificationRepository
    s.pathd('M1090,945 L1110,945 L1110,843 L1130,843', dashed=True)
    # SQL connection
    s.port(1320, 990)
    s.assembly_h(1320, 1520, 990, 1455, 'SQL', ly=1025)
    s.text(1455, 1040, 'TCP 3306', 11, fill=NAVY, bg=True)

    # ---- data tier ----
    s.cylinder(1520, 700, 220, 380, fill='#fff')
    s.text(1630, 770, '«database»', 11, fill=GREY)
    s.text(1630, 792, 'MySQL / MariaDB', 15, 'bold')
    s.text(1630, 812, 'database: opportunest', 12.5)
    s.lines(1630, 842, ['users', 'cvs', 'opportunities', 'review_decisions', 'listing_reports', 'bookmarks',
                        'applications', 'notes', 'notifications'], 11.5, fill=RED)
    s.note(1510, 140, 240, 110, ['EmailNotifier stands for the', 'external actor "Email Service":', 'it only prints the email in', 'the server console (simulated).'])
    s.note(1510, 270, 240, 75, ['schema.sql + seed.sql are', 'loaded once by setup_db.py', '(python setup_db.py).'])
    s.note(1510, 365, 240, 92, ['CV files are stored in', 'backend/uploads/cvs/;', 'the cvs table keeps the', 'file name and path.'])

    s.port(380, 300); s.port(490, 300)
    s.assembly_h(380, 490, 300, 440, 'HTTP GET pages', ly=336)
    s.port(380, 810); s.port(490, 810)
    s.assembly_h(380, 490, 810, 440, 'REST /api/* JSON', ly=846)
    s.text(490, 1100, 'Also: Bookmark-, Application- and AdminService read OpportunityRepository / OpportunityService; '
           'AuthService uses utils/ (scrypt, JWT) and CvRepository.', 11, anchor='start', fill=GREY, style='italic')

    # ---- legend ----
    y = 1200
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
    s = Svg(1690, 990, 'OpportuNest – Deployment Diagram (physical view)',
            'nodes, execution environments, artifacts and communication paths')
    # client
    s.node(30, 230, 390, 470, '«device»', 'User PC / phone', 'student, club member or admin')
    s.env(55, 310, 340, 370, 'Web browser (Chrome / Edge / Firefox)')
    s.artifact(75, 370, 300, 80, 'frontend pages (*.html)', ['index, opportunities, bookmarks, applications,', 'manage, admin, profile'])
    s.artifact(75, 480, 300, 70, 'js/api.js · auth.js · layout.js', ['+ css/style.css'])
    s.artifact(75, 580, 300, 70, 'localStorage', ['opportunest_token (JWT), opportunest_user'], stereo='«storage»')
    s.dep([(225, 450), (225, 480)], '«use»', 233, 469, 'start')
    s.dep([(225, 550), (225, 580)], '«use»', 233, 569, 'start')

    # application server
    s.node(600, 170, 460, 690, '«device»', 'Application server', 'demo: the team laptop (localhost)')
    s.env(625, 250, 410, 590, 'Python 3 runtime')
    s.artifact(645, 295, 370, 65, 'app.py', ['Flask app · listens on port 3000'])
    s.artifact(645, 385, 370, 85, 'backend/ modules', ['controllers/ services/ repositories/ models/',
                                                       'factories/ observers/ db/ middleware/ utils/'])
    s.artifact(645, 495, 370, 65, 'Python packages', ['Flask 3 · PyMySQL (pip install -r requirements.txt)'])
    s.artifact(645, 585, 370, 65, 'config.py', ['port, database login, JWT secret'])
    s.artifact(645, 675, 370, 62, 'frontend/ (static files)', ['sent to the browser by Flask (static folder)'])
    s.artifact(645, 760, 370, 62, 'uploads/cvs/', ['CV files uploaded by students'], stereo='«storage»')
    s.dep([(830, 360), (830, 385)])
    s.dep([(830, 470), (830, 495)])
    s.dep([(645, 430), (633, 430), (633, 617), (645, 617)])
    s.dep([(1015, 327), (1027, 327), (1027, 706), (1015, 706)])
    s.text(1016, 520, '«serve»', 11, fill=RED, style='italic', rotate=90)

    # database server
    s.node(1200, 240, 440, 430, '«device»', 'Database server', 'demo: the same laptop (XAMPP)')
    s.env(1225, 320, 390, 320, 'MySQL / MariaDB — port 3306')
    s.artifact(1245, 380, 350, 115, 'opportunest', ['users · cvs · opportunities · review_decisions', 'listing_reports · bookmarks · applications',
                                                     'notes · notifications (9 tables, foreign keys)'], stereo='«schema»')
    s.artifact(1245, 530, 350, 80, 'database/schema.sql + seed.sql', ['run by setup_db.py (python setup_db.py)'])
    s.dep([(1420, 530), (1420, 495)], '«create»', 1428, 518, 'start')

    # communication paths
    s.path([(438, 450), (600, 450)], arrow=None, color='#222', sw=2)
    s.text(519, 436, 'HTTP (port 3000)', 12, 'bold', fill=RED, bg=True)
    s.text(519, 472, 'pages + JSON + JWT', 11.5, fill=GREY, bg=True)
    s.text(446, 490, '0..*', 11, anchor='start'); s.text(592, 490, '1', 11, anchor='end')
    s.path([(1078, 450), (1200, 450)], arrow=None, color='#222', sw=2)
    s.text(1139, 436, 'TCP/IP (port 3306)', 12, 'bold', fill=RED, bg=True)
    s.text(1139, 472, 'SQL via PyMySQL', 11.5, fill=GREY, bg=True)
    s.text(1086, 490, '1', 11, anchor='start'); s.text(1192, 490, '1', 11, anchor='end')

    s.rect(30, 890, 1630, 70, fill='#f5f5f5', stroke='#bbb', sw=1, rx=4)
    s.lines(46, 918, ['Demo setup: all three nodes are the same Windows PC — MySQL is started in XAMPP, the API with "python app.py", '
                      'and the app is opened at http://localhost:3000.',
                      'The tiers only talk over the network (HTTP, TCP 3306), so each node can be moved to its own machine by '
                      'changing config.py. The external Email Service is simulated: emails are printed in the console.'],
            12.5, lh=22, anchor='start')
    s.save('8_deployment_diagram.svg')


# =====================================================================================
# 9. Package diagram (logical view)
# =====================================================================================
def package_diagram():
    s = Svg(1520, 950, 'OpportuNest – Package Diagram (logical view)',
            'how the code is split into packages (folders) and which package depends on which')
    s.package(30, 150, 240, 380, 'frontend', ['pages/', '  index.html · opportunities.html',
                                               '  bookmarks.html · applications.html', '  manage.html · admin.html', '  profile.html', '',
                                               'js/', '  api.js  (ApiClient)', '  auth.js  (Auth)',
                                               '  layout.js  (navbar, bell)', '', 'css/', '  style.css'], fill=P_FILL)
    s.package(300, 140, 970, 770, 'backend', [], fill=B_FILL)
    s.rect(565, 170, 215, 55, fill='#fff', stroke=BLUE, rx=3)
    s.text(672, 193, 'app.py', 13.5, 'bold')
    s.text(672, 212, 'composition root (wires all objects)', 11, fill=GREY)

    c = [315, 565, 805, 1035]
    W = 215
    s.package(c[1], 280, W, 105, 'controllers', ['auth_controller · cv_controller',
                                                 'opportunity_controller',
                                                 'bookmark_controller',
                                                 'application_controller',
                                                 'admin_controller · notification_…'], size=10.5)
    s.package(c[2], 280, W, 105, 'middleware', ['auth.py: @require_auth,', '         @require_role'])
    s.package(c[0], 450, 200, 105, 'observers', ['Subject', 'NotificationObserver «interface»', 'InAppNotifier', 'EmailNotifier'])
    s.package(c[1], 450, W, 105, 'services', ['AuthService · CvService', 'OpportunityService «subject»',
                                              'ApplicationService «subject»', 'BookmarkService · AdminService',
                                              'NotificationService'], size=10.5)
    s.package(c[2], 450, W, 105, 'factories', ['OpportunityFactory «abstract»', 'InternshipFactory',
                                               'HackathonFactory', 'ScholarshipFactory'])
    s.package(c[3], 450, W, 105, 'utils', ['AppError', 'jwt  (sign, verify)', 'password  (scrypt)'])
    s.package(c[1], 620, W, 105, 'repositories', ['User · Cv · Opportunity', 'ReviewDecision · ListingReport',
                                                  'Bookmark · Application', 'Notification', '(each one: …Repository)'], size=10.5)
    s.package(c[2], 620, W, 105, 'models', ['Opportunity «abstract»', 'Internship · Hackathon · Scholarship',
                                            'User (profile rules)', 'Application (status rules)'], size=10.5)
    s.package(c[1], 790, W, 80, 'db', ['Database «singleton»', 'PyMySQL connection pool'])
    s.package(1300, 700, 195, 200, 'database', ['schema.sql', 'seed.sql', '', '9 tables: users, cvs,', 'opportunities,',
                                               'review_decisions,', 'listing_reports, bookmarks,', 'applications, notes,', 'notifications'], fill=D_FILL, size=10.5)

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
    s.dep([(780, 830), (1300, 830)], '«SQL» via PyMySQL', 1040, 822)

    s.text(320, 893, 'Dashed arrow = dependency: the package at the tail uses or imports the package at the head. '
           'app.py also creates the services and repositories and attaches the observers.',
           11.5, anchor='start', fill=GREY, style='italic')
    s.save('9_package_diagram.svg')


# =====================================================================================
# 10. Activity diagram (process view): publish + validate a listing
# =====================================================================================
def activity_diagram():
    s = Svg(1400, 1560, 'OpportuNest – Activity Diagram: publish, review and resubmit a listing',
            'process view · use cases Add listing, Review listing (Validate / Reject), Resubmit rejected listing, Receive listing decision')
    lanes = [(40, 400, 'Club member (browser)', P_FILL), (440, 520, 'OpportuNest server (Flask API)', B_FILL),
             (960, 400, 'Admin (browser)', D_FILL)]
    for x, w, t, f in lanes:
        s.rect(x, 88, w, 1440, fill=f, stroke=NAVY, sw=1.4)
        s.rect(x, 88, w, 40, fill='#fff', stroke=NAVY, sw=1.4)
        s.text(x + w / 2, 114, t, 15, 'bold', fill=NAVY)

    s.initial(240, 160)
    s.flow([(240, 169), (240, 202)])
    s.action(240, 235, 300, 64, 'Fill in the listing form', ['manage.html: type, title, organization,', 'deadline + type-specific fields'])
    s.flow([(240, 267), (240, 302)])
    s.action(240, 330, 300, 56, 'Submit the form', ['POST /opportunities  or  PUT /opportunities/:id'])
    s.flow([(390, 330), (540, 330)])

    s.action(700, 330, 320, 56, 'Check login and role', ['@require_auth · @require_role(CLUB_MEMBER, ADMIN)'])
    s.flow([(700, 358), (700, 395)])
    s.diamond(700, 415)
    s.text(728, 420, 'token valid and role allowed?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 435), (700, 467)], '[yes]', 708, 456, 'start', bg=False)
    s.action(700, 495, 320, 56, 'Pick the concrete factory', ['Internship- / Hackathon- / ScholarshipFactory'])
    s.flow([(700, 523), (700, 560)])
    s.diamond(700, 580)
    s.text(728, 585, 'type known?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 600), (700, 637)], '[yes]', 708, 624, 'start', bg=False)
    s.action(700, 665, 320, 56, 'factory.publish(data)', ['create_opportunity() + validate()'])
    s.flow([(700, 693), (700, 730)])
    s.diamond(700, 750)
    s.text(728, 746, 'valid? (required fields,', 11, anchor='start', style='italic', fill=GREY)
    s.text(728, 760, 'deadline, type rules)', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 770), (700, 807)], '[yes]', 708, 792, 'start', bg=False)
    s.action(700, 835, 340, 56, 'Save with status = PENDING', ['new listing or resubmitted REJECTED listing', '→ hidden from students'])

    # error branches -> merge -> show error -> back to the form
    s.path([(680, 415), (480, 415), (480, 918)], arrow='fill', color='#222', sw=1.5)
    s.path([(680, 580), (480, 580)], arrow=None, color='#222', sw=1.5)
    s.path([(680, 750), (480, 750)], arrow=None, color='#222', sw=1.5)
    s.text(590, 408, '[no] 401 / 403', 11.5, fill=RED, bg=True)
    s.text(590, 573, '[no] 400', 11.5, fill=RED, bg=True)
    s.text(590, 743, '[no] 400', 11.5, fill=RED, bg=True)
    s.diamond(480, 940)
    s.flow([(460, 940), (390, 940)])
    s.action(240, 940, 300, 56, 'Show the error message', ['api.js throws · the page displays it'])
    s.flow([(90, 940), (62, 940), (62, 235), (90, 235)])
    s.text(55, 600, '[fix and submit again]', 11.5, fill=RED, rotate=-90)

    # admin lane
    s.flow([(870, 835), (1030, 835)], '[waits for an admin]', 950, 826)
    s.action(1160, 835, 260, 56, 'Open "Administration"', ['GET /api/opportunities/pending'])
    s.flow([(1160, 863), (1160, 892)])
    s.action(1160, 920, 260, 56, 'Review the listing', ['description, deadline, link, owner'])
    s.flow([(1160, 948), (1160, 980)])
    s.diamond(1160, 1000)
    s.text(1188, 990, 'listing OK?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(1160, 1020), (1160, 1052)], '[yes]', 1168, 1040, 'start', bg=False)
    s.action(1160, 1080, 260, 56, 'Click "Validate"', ['POST /opportunities/:id/validate'])
    s.path([(1180, 1000), (1330, 1000), (1330, 1165), (1290, 1165)], arrow='fill', color='#222', sw=1.5)
    s.text(1300, 992, '[no]', 11.5, fill=RED, bg=True)
    s.action(1160, 1165, 260, 64, 'Write a comment, click "Reject"', ['POST /opportunities/:id/reject', '{comment} (required)'])

    # server: save the decision and notify the owner (Observer)
    s.path([(1030, 1080), (900, 1080), (900, 1110), (870, 1110)], arrow='fill', color='#222', sw=1.5)
    s.path([(1030, 1165), (900, 1165), (900, 1135), (870, 1135)], arrow='fill', color='#222', sw=1.5)
    s.action(700, 1122, 340, 72, 'Save the decision', ['UPDATE opportunities SET status', 'INSERT INTO review_decisions',
                                                       'notify_observers() → bell + email'])
    s.flow([(700, 1158), (700, 1200)])
    s.diamond(700, 1220)
    s.text(728, 1214, 'decision?', 11, anchor='start', style='italic', fill=GREY)
    s.flow([(700, 1240), (700, 1392)], '[VALIDATED]', 708, 1300, 'start', bg=False)
    s.action(700, 1420, 360, 56, 'Listing is visible to students', ['VALIDATED and deadline ≥ today (isVisibleToStudents)'])
    s.flow([(700, 1448), (700, 1479)])
    s.final(700, 1490)

    # club member lane: rejected → resubmit
    s.flow([(680, 1220), (390, 1220)], '[REJECTED]', 535, 1212)
    s.action(240, 1220, 300, 64, 'Receive listing decision', ['bell + email; the comment is shown', 'in "My listings"'])
    s.flow([(240, 1252), (240, 1287)])
    s.action(240, 1315, 300, 56, 'Edit & resubmit', ['Resubmit rejected listing (extends Edit)'])
    s.flow([(90, 1315), (50, 1315), (50, 330), (90, 330)])
    s.text(44, 1000, '[resubmit: back to PENDING]', 11.5, fill=RED, rotate=-90)
    s.save('10_activity_diagram_publish_listing.svg')


# =====================================================================================
# 11. State machine diagrams (process view)
# =====================================================================================
def state_diagrams():
    s = Svg(1500, 1430, 'OpportuNest – State Machine Diagrams (process view)',
            'the status columns of the database (enumerations ListingStatus, ApplicationStatus, AccountStatus) and what changes them')
    # ---- 1) listing ----
    s.text(40, 100, '1) Listing — opportunities.status (enumeration ListingStatus)', 16, 'bold', 'start', NAVY)
    s.rect(180, 112, 1150, 410, fill='#fafcff', stroke='#8fa6c8', sw=1.4, rx=22)
    s.text(196, 136, 'Listing exists', 13, 'bold', 'start', GREY)
    s.initial(110, 300)
    s.flow([(119, 300), (230, 300)])
    s.text(160, 282, 'add listing', 11, fill=RED, bg=True)
    s.text(160, 322, '[owner]', 10.5, fill=RED, bg=True)
    s.state(230, 255, 180, 90, 'PENDING', ['hidden from students', 'edit [owner]'])
    # composite VALIDATED
    s.rect(560, 170, 450, 250, fill='#fff', stroke=BLUE, sw=1.6, rx=18)
    s.text(785, 194, 'VALIDATED', 14, 'bold')
    s.path([(560, 204), (1010, 204)], arrow=None, color=BLUE, sw=1)
    s.initial(598, 315)
    s.flow([(607, 315), (630, 315)])
    s.state(630, 275, 140, 80, 'Open', ['students can apply'])
    s.state(850, 275, 140, 80, 'Expired', ['/isExpired = true'])
    s.flow([(770, 315), (850, 315)])
    s.text(810, 287, 'when deadline', 10.5, fill=RED)
    s.text(810, 300, '< today', 10.5, fill=RED)
    s.text(785, 395, 'edit [owner] (status kept)', 11, fill=GREY, style='italic')
    s.state(1120, 160, 190, 80, 'CLOSED', ['no more applications'])
    s.state(1120, 320, 190, 90, 'REJECTED', ['hidden · comment shown', 'to the owner'])

    s.flow([(410, 290), (560, 290)], 'validate [admin]', 485, 281)
    s.flow([(1010, 200), (1120, 200)], 'close [owner]', 1065, 191)
    s.flow([(1010, 365), (1120, 365)], 'reject [admin]', 1065, 356)
    s.text(1065, 384, '(handle report)', 10.5, fill=RED)
    s.flow([(320, 345), (320, 460), (1180, 460), (1180, 410)], 'reject [admin] / comment + notify owner', 760, 452)
    s.flow([(1260, 410), (1260, 500), (270, 500), (270, 345)], 'edit & resubmit [owner] (Resubmit rejected listing)', 760, 492)
    s.flow([(1330, 300), (1429, 300)])
    s.final(1440, 300)
    s.text(1385, 278, 'delete', 11, fill=RED, bg=True)
    s.text(1385, 292, '[owner]', 10.5, fill=RED, bg=True)
    s.text(180, 545, 'Every admin decision is saved as a ReviewDecision (history) and sent to the owner by the Observer '
           '(Receive listing decision: bell + email).', 11.5, anchor='start', fill=GREY, style='italic')

    # ---- 2) application ----
    s.text(40, 610, '2) Application — applications.status (enumeration ApplicationStatus)', 16, 'bold', 'start', NAVY)
    s.rect(180, 630, 1150, 330, fill='#fafcff', stroke='#8fa6c8', sw=1.4, rx=22)
    s.text(196, 654, 'Application exists', 13, 'bold', 'start', GREY)
    s.initial(110, 820)
    s.flow([(119, 820), (250, 820)])
    s.text(160, 800, 'apply', 11, fill=RED, bg=True)
    s.text(160, 842, '[profile complete,', 10, fill=RED, bg=True)
    s.text(160, 856, ' listing open]', 10, fill=RED, bg=True)
    s.state(250, 785, 160, 70, 'APPLIED', ['owner gets an alert'])
    s.state(520, 785, 170, 70, 'INTERVIEW')
    s.state(820, 728, 170, 62, 'ACCEPTED')
    s.state(820, 872, 170, 62, 'REJECTED')
    s.rect(1110, 785, 180, 70, fill='#fff', stroke=BLUE, sw=1.6, rx=14, dash='6 4')
    s.text(1200, 815, 'WITHDRAWN', 14, 'bold')
    s.text(1200, 834, '(planned)', 11, fill=GREY)
    s.flow([(410, 820), (520, 820)], 'interview', 465, 811)
    s.flow([(690, 805), (820, 762)], 'accept', 760, 770)
    s.flow([(690, 835), (820, 890)], 'reject', 760, 882)
    s.flow([(330, 855), (330, 920), (820, 920)], 'reject', 580, 913)
    s.path([(330, 785), (330, 700), (1200, 700), (1200, 785)], dashed=True, arrow='open')
    s.path([(605, 785), (605, 700)], dashed=True, arrow=None)
    s.text(760, 692, 'withdraw [student] (planned: Withdraw application)', 11.5, fill=RED, bg=True)
    s.note(1010, 880, 300, 66, ['Each solid arrow: the club member who', 'owns the listing changes the status →', 'notify_observers() → bell + email to the student.'], size=10.5)

    # ---- 3) account ----
    s.text(40, 1030, '3) Account — users.account_status (enumeration AccountStatus)', 16, 'bold', 'start', NAVY)
    s.rect(180, 1050, 1150, 300, fill='#fafcff', stroke='#8fa6c8', sw=1.4, rx=22)
    s.initial(110, 1130)
    s.flow([(119, 1130), (300, 1130)], 'request club account', 205, 1121)
    s.initial(110, 1270)
    s.flow([(119, 1270), (640, 1270), (640, 1230)], 'register [student] · setup script [admin]', 380, 1262)
    s.state(300, 1095, 230, 70, 'PENDING_VERIFICATION', ['cannot log in'])
    s.state(560, 1160, 170, 70, 'ACTIVE', ['/isActive = true'])
    s.state(950, 1160, 170, 70, 'BLOCKED', ['cannot log in'])
    s.flow([(530, 1130), (645, 1130), (645, 1160)], 'verify club account [admin]', 655, 1112, 'start')
    s.path([(730, 1185), (950, 1185)], dashed=True, arrow='open')
    s.text(840, 1176, 'block [admin] (planned)', 11, fill=RED, bg=True)
    s.path([(950, 1210), (730, 1210)], dashed=True, arrow='open')
    s.text(840, 1229, 'unblock [admin] (planned)', 11, fill=RED, bg=True)
    s.text(180, 1380, 'Dashed = planned in the use case diagram (Manage users, Withdraw application): the status value exists, '
           'the use case is not built yet.', 11.5, anchor='start', fill=GREY, style='italic')
    s.save('11_state_machine_diagrams.svg')


# =====================================================================================
# 12. N-layer architecture
# =====================================================================================
def n_layer():
    s = Svg(1420, 960, 'OpportuNest – N-Layer Architecture (4 layers)',
            'Richards (2015) layered style applied to the code · separation of concerns, closed layers')
    layers = [
        (110, 'Layer 1', 'Presentation', ['shows data, collects input,', 'receives HTTP requests'], P_FILL, [
            (300, 300, 'Browser — frontend/', ['7 HTML pages + css/style.css', 'js/api.js · auth.js · layout.js']),
            (620, 315, 'API entry — controllers/ + middleware/', ['7 Flask Blueprints (/api/...)', '@require_auth · @require_role'])]),
        (300, 'Layer 2', 'Business', ['functional rules: validation,', 'permissions, statuses'], B_FILL, [
            (300, 200, 'services/', ['Auth · Cv · Opportunity', 'Bookmark · Application', 'Admin · Notification']),
            (515, 205, 'factories/ + models/', ['Factory Method', 'Opportunity hierarchy', 'User · Application rules']),
            (735, 200, 'observers/', ['Observer pattern: Subject', 'InAppNotifier', 'EmailNotifier'])]),
        (490, 'Layer 3', 'Persistence', ['CRUD with SQL; hides the', 'database from upper layers'], S_FILL, [
            (300, 380, 'repositories/', ['User · Cv · Opportunity · ReviewDecision', 'ListingReport · Bookmark · Application', 'Notification · SQL with ? placeholders']),
            (695, 240, 'db/database.py', ['Singleton', 'PyMySQL pool (10 connections)'])]),
        (680, 'Layer 4', 'Database', ['stores and returns', 'the data'], D_FILL, [
            (300, 635, 'MySQL / MariaDB — database "opportunest"',
             ['users · cvs · opportunities · review_decisions · listing_reports',
              'bookmarks · applications · notes · notifications · foreign keys · UNIQUE pairs'])]),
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
         '→ bookmark_controller: @require_auth +', '   @require_role("STUDENT")'],
        ['BookmarkService.add():', 'checks that the opportunity is visible', '(VALIDATED, not expired), else AppError 404'],
        ['BookmarkRepository.insert():', 'INSERT IGNORE INTO bookmarks', '(student_id, opportunity_id) VALUES (%s, %s)'],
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
                      'Separation of concerns: if a rule changes (e.g. who may update an application status), only services/ changes — '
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
        (550, 'TIER 2 · BUSINESS LOGIC', 'Application server', 'Python + Flask · port 3000', B_FILL,
         ['• Business rules in services/', '• Login + role check on every route', '• Factory Method creates listings',
          '• Observer: bell + email notifications', '• Stores CVs, serves the frontend files']),
        (1060, 'TIER 3 · DATA', 'Database server', 'MySQL / MariaDB (XAMPP) · port 3306', D_FILL,
         ['• 9 tables: users, cvs, opportunities,', '   applications, notes, reports, ...',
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
                      '• Scalability: each tier can move to its own machine (config.py only)',
                      '• Easier updates: a rule change in services/ does not touch the UI'], 12.5, lh=24, anchor='start')
    s.rect(760, 600, 700, 230, fill='#fbf3f2', stroke='#c99491', sw=1.3, rx=8)
    s.text(780, 630, 'Disadvantages / costs', 15, 'bold', 'start', '#8a2b2b')
    s.lines(780, 658, ['• More pieces to run: XAMPP (MySQL) + python app.py',
                       '• Extra network hops (browser → API → database) add latency',
                       '• Needs a reliable network between the tiers',
                       '• More code than a single monolith for a small app'], 12.5, lh=24, anchor='start')
    s.text(750, 866, 'Compared with 2-tier: the browser never accesses the database. Towards N-tier later: add a separate web '
           'server / API gateway (e.g. Nginx) and a real mail server for the Email Service.', 12, fill=GREY, style='italic')
    s.save('13_3_tier_architecture.svg')


# =====================================================================================
# 14. 4+1 view model
# =====================================================================================
def four_plus_one():
    s = Svg(1500, 950, 'OpportuNest – 4+1 View Model (Kruchten, 1995)',
            'each view answers one question for one group of stakeholders; the scenarios tie them together')
    boxes = [
        (40, 110, 'Logical view', P_FILL, '#d3e3f6', 'What does the system do? (classes, objects, packages)',
         ['2_class_diagram (v3) — User and Opportunity hierarchies,', '      Application / Bookmark association classes, CV, Note',
          '9_package_diagram — backend packages and dependencies'],
         'End users: students, club members, admins'),
        (900, 110, 'Development view', B_FILL, '#d4ead2', 'How is the code organised? (components, layers)',
         ['7_component_diagram — components, interfaces, ports',
          '12_n_layer_architecture — controllers → services → repositories',
          'folders: frontend/, backend/, database/'],
         'Developers, Scrum Master, Product Owner'),
        (40, 580, 'Process view', S_FILL, '#f3e2c0', 'How does it behave at run time? (interactions, states)',
         ['3–6 sequence diagrams — login, search + bookmark,', '      status update (Observer), add listing (Factory)',
          '10_activity_diagram — publish, review, resubmit a listing',
          '11_state_machine_diagrams — listing, application, account'],
         'System designer, integrators, testers'),
        (900, 580, 'Physical view', D_FILL, '#e6d6ef', 'Where does it run? (nodes, deployment, network)',
         ['8_deployment_diagram — browser PC, Python server, MySQL',
          '13_3_tier_architecture — client / app server / DB server'],
         'System engineers, operators (XAMPP + python app.py)'),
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
    s.lines(750, 468, ['1_use_case_diagram (v3)', 'Student · Club Member · Admin', '+ Email Service (external)'], 12.5, lh=21)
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
