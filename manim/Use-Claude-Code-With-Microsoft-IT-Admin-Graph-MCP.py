from manim import *

# ---- parr color scheme (Source/parr/styles.css), light background ----
config.background_color = "#f5f7fa"
INK = "#222222"
BURGUNDY = "#7a1f3d"
WHITE = INK
BLACK = "#ffffff"
GRAY_B = "#6b7280"
GREEN = "#2e7d5b"
RED = "#b91c1c"
TEAL = "#0f766e"
SLATE = "#475569"
GOLD = "#b8860b"

Text.set_default(font="Arial", color=INK)


def node(title, sub, color, w, h, pos, fs=14):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.1, color=color,
                         fill_color=color, fill_opacity=0.14, stroke_width=3).move_to([pos[0], pos[1], 0])
    parts = [Text(title, font_size=fs, color=color)]
    if sub:
        parts.append(Text(sub, font_size=fs - 3, color=GRAY_B, line_spacing=0.9))
    g = VGroup(*parts).arrange(DOWN, buff=0.06).move_to(r)
    return VGroup(r, g)


def packet(label, color):
    box = RoundedRectangle(width=max(0.5, 0.1 * len(label) + 0.25), height=0.3, corner_radius=0.08,
                           color=color, fill_color=color, fill_opacity=0.95, stroke_width=1)
    return VGroup(box, Text(label, font_size=11, color=BLACK).move_to(box))


class ClaudeCodeGraphMCP(Scene):
    def construct(self):
        self.header = None
        self.status = None

        def next_part(text):
            if self.mobjects:
                self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            self.clear()
            self.header = Text(text, font_size=28, color=BURGUNDY).to_edge(UP, buff=0.25)
            self.status = Text("", font_size=19).to_edge(DOWN, buff=0.2)
            self.add(self.status, self.header)

        def say(msg, color=WHITE):
            self.status.become(Text(msg, font_size=19, color=color).to_edge(DOWN, buff=0.2))

        # ======================= intro =======================
        title = Text("Use Claude Code With\nMicrosoft IT Admin Graph MCP", font_size=36, line_spacing=0.9,
                     color=BURGUNDY)
        sub = Text("Sign in with Entra ID, then query recent sign-ins", font_size=22,
                   color=GRAY_B).next_to(title, DOWN, buff=0.6)
        self.add(title)
        self.play(FadeIn(sub))
        self.wait(2)
        self.play(FadeOut(title), FadeOut(sub))

        # ======================= part 1: sign-on flow =======================
        next_part("1. Initial sign-on flow with Entra ID")

        lanes = [("Claude Code", "MCP client", SLATE, -5.5), ("Browser", "you", GRAY_B, -2.0),
                 ("Entra ID", "identity provider", BURGUNDY, 1.6), ("Graph MCP server", "resource", TEAL, 5.2)]
        lane_x = {}
        for n, s, c, x in lanes:
            lane_x[n] = x
            box = node(n, s, c, 2.5, 0.7, (x, 2.8), 13)
            line = DashedLine([x, 2.4, 0], [x, -2.9, 0], color=c, stroke_width=2, dash_length=0.12)
            self.add(box, line)
        self.wait(0.5)

        def msg(a, b, y, label, color=SLATE, up=True):
            xa, xb = lane_x[a], lane_x[b]
            arr = Arrow([xa, y, 0], [xb, y, 0], buff=0.05, color=color, stroke_width=3,
                        max_tip_length_to_length_ratio=0.1, tip_length=0.15)
            t = Text(label, font_size=12, color=color)
            t.move_to([(xa + xb) / 2, y + 0.2, 0])
            self.play(Create(arr), FadeIn(t), run_time=0.8)

        y0, dy = 2.0, 0.5
        steps = [
            ("Claude Code", "Browser", "open sign-in URL (auth code + PKCE)", SLATE,
             "In Claude Code, /mcp starts the sign-in for the Graph MCP server"),
            ("Browser", "Entra ID", "GET /authorize", GRAY_B, "The browser goes to Entra ID's authorize endpoint"),
            ("Entra ID", "Browser", "sign-in page + MFA prompt", BURGUNDY, "Entra ID challenges you: password and MFA"),
            ("Browser", "Entra ID", "credentials + MFA", GRAY_B, "You sign in as yourself. There is no shared service account"),
            ("Entra ID", "Browser", "consent: delegated read scopes", GOLD,
             "First time only: consent to read-only delegated Graph permissions"),
            ("Entra ID", "Claude Code", "redirect to localhost with auth code", BURGUNDY,
             "Entra ID redirects back to the local Claude Code listener with a one-time code"),
            ("Claude Code", "Entra ID", "POST /token (code + verifier)", SLATE,
             "Claude Code swaps the code for tokens, proving it with the PKCE verifier"),
            ("Entra ID", "Claude Code", "access token (JWT)", BURGUNDY,
             "Entra ID issues an access token scoped to what you are allowed to see"),
            ("Claude Code", "Graph MCP server", "connect with Bearer token", TEAL,
             "Claude Code connects to the MCP server. The sign-on is done"),
        ]
        for i, (a, b, lbl, c, note) in enumerate(steps):
            msg(a, b, y0 - i * dy, lbl, c)
            say(note, c)
            self.wait(1.4)
        self.wait(2)

        # ======================= part 2: query sign-ins =======================
        next_part("2. Query recent sign-ins")

        prompt = RoundedRectangle(width=9.2, height=0.6, corner_radius=0.1, color=SLATE, fill_color=BLACK,
                                  fill_opacity=1, stroke_width=2).move_to([0, 2.65, 0])
        pt = Text("> Show me the 5 most recent sign-ins in our tenant and flag anything unusual",
                  font_size=14, color=SLATE).move_to(prompt)
        cc = node("Claude Code", "MCP client", SLATE, 2.4, 0.9, (-5.2, 1.3))
        mcp = node("Graph MCP server", "delegated, read-only", TEAL, 2.8, 0.9, (-0.4, 1.3))
        gr = node("Microsoft Graph", "Entra sign-in logs", BURGUNDY, 2.6, 0.9, (5.0, 1.3))
        self.play(FadeIn(prompt), FadeIn(pt))
        self.play(FadeIn(cc), FadeIn(mcp), FadeIn(gr))
        say("You ask in plain English. Claude Code picks the Graph MCP tool for the job", WHITE)
        self.wait(2)

        def hop(label, color, a, b, t=1.0):
            p = packet(label, color).move_to(a)
            self.play(FadeIn(p), run_time=0.2)
            self.play(p.animate.move_to(b), run_time=t)
            self.play(FadeOut(p), run_time=0.2)

        hop("prompt", SLATE, prompt.get_bottom(), cc[0].get_top(), 0.7)
        req = Text("GET /auditLogs/signIns?$top=5", font_size=13, color=TEAL).move_to([-2.8, 0.55, 0])
        hop("tool call", TEAL, cc[0].get_right(), mcp[0].get_left(), 0.9)
        self.play(FadeIn(req))
        say("Claude turns the question into a Graph query and calls the MCP tool", TEAL)
        self.wait(2)
        hop("Bearer token", GOLD, mcp[0].get_right(), gr[0].get_left(), 1.0)
        chk = Text("checks your token:\nAuditLog.Read.All + a reader role", font_size=12, color=BURGUNDY,
                   line_spacing=0.9).move_to([2.4, 0.55, 0])
        self.play(FadeIn(chk))
        say("Graph runs the query as you. You only get what your Entra roles allow", BURGUNDY)
        self.wait(3)

        card_lines = ['{', '  "createdDateTime": "2026-12-10T10:42:11Z",', '  "userDisplayName": "Alice Admin",',
                      '  "appDisplayName": "Azure portal",', '  "ipAddress": "81.x.x.x",',
                      '  "location": { "city": "Stockholm", "countryOrRegion": "SE" },',
                      '  "status": { "errorCode": 0 },', '  "conditionalAccessStatus": "success"', '}']
        code = VGroup(*[Text(l, font="Consolas", font_size=13, color=INK) for l in card_lines])
        code.arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        cbox = RoundedRectangle(width=code.width + 0.5, height=code.height + 0.5, corner_radius=0.1, color=BURGUNDY,
                                fill_color=BLACK, fill_opacity=1, stroke_width=2).move_to([0, -1.0, 0])
        code.move_to(cbox)
        cap = Text("one of 5 sign-in records returned (example data)", font_size=12, color=GRAY_B).next_to(cbox, DOWN, buff=0.08)
        hop("5 records (JSON)", BURGUNDY, gr[0].get_bottom(), cbox.get_top() + UP * 0.1, 1.0)
        self.play(FadeIn(cbox), FadeIn(code), FadeIn(cap))
        say("Graph returns JSON: who, which app, from where, and whether it succeeded", BURGUNDY)
        self.wait(4)
        self.play(FadeOut(cbox), FadeOut(code), FadeOut(cap), FadeOut(req), FadeOut(chk))

        # claude's answer table
        cols = [("Time", -6.5), ("User", -5.3), ("App", -3.3), ("IP / location", -0.9), ("Result", 2.6)]
        rows = [("10:42", "Alice Admin", "Azure portal", "81.x.x.x  Stockholm, SE", "Success (MFA)", GREEN),
                ("10:15", "Bob Dev", "Microsoft Teams", "203.x.x.x  London, GB", "Success", GREEN),
                ("09:58", "Carol Ops", "Office 365", "45.x.x.x  Lagos, NG", "FAILED 50126 bad password", RED),
                ("09:31", "Alice Admin", "Graph Explorer", "81.x.x.x  Stockholm, SE", "Success (MFA)", GREEN),
                ("09:12", "Dan Sales", "Outlook", "92.x.x.x  Malmo, SE", "Success", GREEN)]
        ty = 0.2
        hdr = VGroup(*[Text(n, font_size=13, color=SLATE).move_to([x, ty, 0]).align_to([x, 0, 0], LEFT) for n, x in cols])
        line = Line([-6.6, ty - 0.22, 0], [6.6, ty - 0.22, 0], color=GRAY_B, stroke_width=2)
        say("Claude Code turns the raw JSON into a readable summary", WHITE)
        self.play(FadeIn(hdr), Create(line))
        trs = []
        for i, r in enumerate(rows):
            y = ty - 0.55 - i * 0.45
            cells = VGroup(*[Text(v, font_size=12, color=(r[5] if k == 4 else INK)).move_to([x, y, 0]).align_to([x, 0, 0], LEFT)
                             for k, ((n, x), v) in enumerate(zip(cols, r[:5]))])
            trs.append(cells)
            self.play(FadeIn(cells, shift=UP * 0.1), run_time=0.5)
        self.wait(1.5)
        flag = SurroundingRectangle(trs[2], color=RED, buff=0.08, stroke_width=3)
        note = Text("Flagged: failed sign-in for Carol Ops from Lagos, NG. Worth checking for password spray",
                    font_size=14, color=RED).move_to([0, -2.6, 0])
        self.play(Create(flag), FadeIn(note))
        say("Claude flags the failure and explains it, using the error code Entra ID returned", RED)
        self.wait(5)

        # ======================= part 3: recap =======================
        next_part("3. What to remember")
        pts = [("Delegated", "Tokens are yours. Claude sees only what your Entra roles allow.", SLATE),
               ("Read-only", "The preview server reads directory and sign-in data. It cannot change anything.", TEAL),
               ("Audited", "Requests appear in the Graph activity logs, so AI queries leave a trail.", BURGUNDY)]
        for i, (h, d, c) in enumerate(pts):
            y = 1.7 - i * 1.5
            bx = node(h, "", c, 2.6, 0.9, (-4.2, y), 18)
            tx = Text(d, font_size=16, color=INK).move_to([1.0, y, 0]).align_to([-2.4, 0, 0], LEFT)
            self.play(FadeIn(bx), FadeIn(tx), run_time=0.8)
            self.wait(2)
        self.wait(2.5)
