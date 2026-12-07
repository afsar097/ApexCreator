import datetime
import os
import random
import string
from urllib.parse import quote

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

try:
    Window.size = (412, 860)
except Exception:
    pass

BG_DARK = (0.04, 0.02, 0.08, 1)
CARD_DARK = (0.09, 0.05, 0.16, 0.88)
CARD_BORDER = (0.62, 0.25, 1.0, 0.92)
PURPLE_GLOW = (0.58, 0.16, 0.98, 1)
PURPLE_DIM = (0.18, 0.08, 0.30, 0.88)
GREEN_ACTIVE = (0.12, 0.72, 0.32, 1)
RED_OFF = (0.78, 0.16, 0.24, 1)
TEXT_LIGHT = (0.96, 0.94, 1.0, 1)
TEXT_MUTED = (0.68, 0.63, 0.82, 1)
NAV_BG = (0.08, 0.05, 0.14, 0.98)

DEFAULT_SIGNUP_URL = "https://accounts.google.com/signup"


def _asset_path(filename):
    app = App.get_running_app()
    base = app.user_data_dir if (app and getattr(app, "user_data_dir", None)) else ""
    candidates = [
        os.path.join(os.getcwd(), "assets", filename),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", filename),
    ]
    if base:
        candidates.append(os.path.join(base, "assets", filename))
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return candidates[0]


def _storage_dir():
    app = App.get_running_app()
    base = app.user_data_dir if (app and getattr(app, "user_data_dir", None)) else os.getcwd()
    path = os.path.join(base, "apex_creator")
    os.makedirs(path, exist_ok=True)
    return path


def _today_email_filename(dt=None):
    d = dt if dt is not None else datetime.date.today()
    return "{} {} email file.txt".format(d.day, d.strftime("%B"))


def _today_email_filepath(dt=None):
    return os.path.join(_storage_dir(), _today_email_filename(dt))


def append_email_credential(email, password, dt=None):
    filepath = _today_email_filepath(dt)
    clean_email = (email or "").strip()
    clean_pass = (password or "").strip()
    with open(filepath, "a", encoding="utf-8") as fh:
        fh.write("{} {}\n".format(clean_email, clean_pass))
    return filepath


def generate_account_pair():
    first_pool = ["aarav", "rohan", "kabir", "dev", "neha", "ananya", "priya", "diya", "liam", "noah"]
    last_pool = ["sharma", "verma", "patel", "nair", "mehta", "kapoor", "das", "rao", "miller", "cole"]
    rng = random.Random()
    user = "{}{}{}".format(rng.choice(first_pool), rng.choice(last_pool), rng.randint(100, 9999))
    email = "{}@gmail.com".format(user)
    pw_chars = string.ascii_lowercase + string.digits
    password = "".join(rng.choice(pw_chars) for _ in range(9))
    return email, password


class NeonCard(BoxLayout):
    def __init__(self, fill_rgba=CARD_DARK, border_rgba=CARD_BORDER, radius=18, **kwargs):
        super().__init__(**kwargs)
        self._fill_rgba = fill_rgba
        self._border_rgba = border_rgba
        self._radius = radius
        with self.canvas.before:
            self._fill_col = Color(*self._fill_rgba)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            self._line_col = Color(*self._border_rgba)
            self._line = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, self._radius),
                width=1.4,
            )
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._line.rounded_rectangle = (self.x, self.y, self.width, self.height, self._radius)


class NeonButton(ButtonBehavior, Label):
    def __init__(self, active=False, bg_rgba=None, accent_rgba=PURPLE_GLOW, dim_rgba=PURPLE_DIM, radius=16, **kwargs):
        kwargs.setdefault("color", TEXT_LIGHT)
        kwargs.setdefault("bold", True)
        super().__init__(**kwargs)
        self._active = active
        self._custom_bg = bg_rgba
        self._accent = accent_rgba
        self._dim = dim_rgba
        self._radius = radius
        if self._custom_bg is not None:
            initial_bg = self._custom_bg
        elif self._active:
            initial_bg = self._accent
        else:
            initial_bg = self._dim
        with self.canvas.before:
            self._bg_col = Color(*initial_bg)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            self._bd_col = Color(*self._accent)
            self._bd = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, self._radius),
                width=1.3,
            )
        self.bind(pos=self._sync, size=self._sync)

    def set_active(self, active, custom_bg=None):
        self._active = active
        self._custom_bg = custom_bg
        if custom_bg is not None:
            self._bg_col.rgba = custom_bg
        elif self._active:
            self._bg_col.rgba = self._accent
        else:
            self._bg_col.rgba = self._dim

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._bd.rounded_rectangle = (self.x, self.y, self.width, self.height, self._radius)


class CircleIconButton(ButtonBehavior, Label):
    def __init__(self, **kwargs):
        kwargs.setdefault("color", TEXT_LIGHT)
        kwargs.setdefault("bold", True)
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*CARD_DARK)
            self._fill = Ellipse(pos=self.pos, size=self.size)
            Color(*CARD_BORDER)
            self._ring = Line(circle=(self.center_x, self.center_y, 1.0), width=1.4)
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_):
        self._fill.pos = self.pos
        self._fill.size = self.size
        r = max(1.0, min(self.width, self.height) / 2.0)
        self._ring.circle = (self.center_x, self.center_y, r)


class AndroidWebViewController:
    def __init__(self):
        self.webview = None
        self.available = False
        if platform == "android":
            try:
                from jnius import autoclass

                self._autoclass = autoclass
                self.PythonActivity = autoclass("org.kivy.android.PythonActivity")
                self.WebView = autoclass("android.webkit.WebView")
                self.WebViewClient = autoclass("android.webkit.WebViewClient")
                self.ViewGroupLayoutParams = autoclass("android.view.ViewGroup$LayoutParams")
                self.available = True
            except Exception:
                self.available = False

    def ensure_mounted(self):
        if not self.available or self.webview is not None:
            return self.webview is not None
        try:
            activity = self.PythonActivity.mActivity
            View = self._autoclass("android.view.View")
            WebView = self.WebView
            WebViewClient = self.WebViewClient
            params = self.ViewGroupLayoutParams(
                self.ViewGroupLayoutParams.MATCH_PARENT,
                self.ViewGroupLayoutParams.MATCH_PARENT,
            )
            ctrl = self

            def _create():
                wv = WebView(activity)
                settings = wv.getSettings()
                settings.setJavaScriptEnabled(True)
                settings.setDomStorageEnabled(True)
                settings.setDatabaseEnabled(True)
                settings.setUseWideViewPort(True)
                settings.setLoadWithOverviewMode(True)
                wv.setWebViewClient(WebViewClient())
                activity.addContentView(wv, params)
                wv.setVisibility(View.GONE)
                ctrl.webview = wv

            from android.runnable import run_on_ui_thread

            run_on_ui_thread(_create)()
            return True
        except Exception:
            return False

    def show_url(self, url):
        target = (url or "").strip()
        if not target:
            return
        if not target.startswith(("http://", "https://")):
            target = "https://" + target
        if not self.ensure_mounted():
            return
        try:
            from android.runnable import run_on_ui_thread

            View = self._autoclass("android.view.View")
            wv = self.webview

            def _load():
                wv.setVisibility(View.VISIBLE)
                wv.loadUrl(target)

            run_on_ui_thread(_load)()
        except Exception:
            pass

    def hide(self):
        if not self.available or self.webview is None:
            return
        try:
            from android.runnable import run_on_ui_thread

            View = self._autoclass("android.view.View")
            wv = self.webview

            def _hide():
                wv.setVisibility(View.GONE)

            run_on_ui_thread(_hide)()
        except Exception:
            pass


class BottomNavBar(BoxLayout):
    def __init__(self, on_select, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None, height=64, padding=[8, 6], spacing=6, **kwargs)
        with self.canvas.before:
            Color(*NAV_BG)
            self._bg = Rectangle(pos=self.pos, size=self.size)
            Color(*CARD_BORDER)
            self._top_line = Line(points=[self.x, self.top, self.right, self.top], width=1.1)
        self.bind(pos=self._sync, size=self._sync)

        self.buttons = {}
        for key, label in [("home", "Home"), ("download", "Download"), ("vpn", "VPN"), ("profile", "Profile")]:
            btn = NeonButton(text=label, active=(key == "home"), radius=12, font_size="13sp")
            btn.bind(on_release=lambda _, k=key: on_select(k))
            self.buttons[key] = btn
            self.add_widget(btn)

    def set_current(self, active_key):
        for k, b in self.buttons.items():
            b.set_active(k == active_key)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._top_line.points = [self.x, self.top, self.right, self.top]


class HomeScreen(Screen):
    def __init__(self, webview_ctrl, on_switch_tab, **kwargs):
        super().__init__(**kwargs)
        self.webview_ctrl = webview_ctrl
        self.on_switch_tab = on_switch_tab
        self.running = False
        self._cycle_event = None

        root = FloatLayout()

        bg_img_path = _asset_path("home_bg.jpg")
        self.bg_image = Image(
            source=bg_img_path,
            allow_stretch=True,
            keep_ratio=False,
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        root.add_widget(self.bg_image)

        content = BoxLayout(orientation="vertical", padding=[18, 16, 18, 12], spacing=14, size_hint=(1, 1))

        top_row = BoxLayout(size_hint_y=None, height=48)
        menu_btn = CircleIconButton(text="=", size_hint=(None, None), size=(46, 46), font_size="20sp")
        menu_btn.bind(on_release=lambda *_: self.on_switch_tab("profile"))
        badge_btn = CircleIconButton(text="AC", size_hint=(None, None), size=(46, 46), font_size="13sp")
        badge_btn.bind(on_release=lambda *_: self.on_switch_tab("vpn"))
        top_row.add_widget(menu_btn)
        top_row.add_widget(BoxLayout())
        top_row.add_widget(badge_btn)
        content.add_widget(top_row)

        logo_box = BoxLayout(size_hint_y=None, height=138)
        logo_path = _asset_path("logo.png")
        if os.path.exists(logo_path):
            logo_box.add_widget(Image(source=logo_path, allow_stretch=True, keep_ratio=True))
        else:
            logo_box.add_widget(Label(text="APEX", bold=True, font_size="30sp", color=TEXT_LIGHT))
        content.add_widget(logo_box)

        title_box = BoxLayout(orientation="vertical", size_hint_y=None, height=62, spacing=2)
        title_box.add_widget(Label(
            text="APEX CREATOR",
            bold=True,
            font_size="26sp",
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=34,
        ))
        title_box.add_widget(Label(
            text="BROWSER",
            bold=True,
            font_size="15sp",
            color=(0.74, 0.48, 1.0, 1),
            size_hint_y=None,
            height=24,
        ))
        content.add_widget(title_box)

        url_card = NeonCard(orientation="horizontal", size_hint_y=None, height=54, padding=[14, 6], spacing=8, radius=27)
        self.url_input = TextInput(
            text=DEFAULT_SIGNUP_URL,
            hint_text="Search or enter URL",
            multiline=False,
            background_color=(0, 0, 0, 0),
            foreground_color=TEXT_LIGHT,
            cursor_color=PURPLE_GLOW,
            font_size="14sp",
        )
        self.url_input.bind(on_text_validate=lambda *_: self.open_search_target())
        go_btn = NeonButton(text="GO", size_hint=(None, None), size=(56, 38), active=True, radius=18, font_size="12sp")
        go_btn.bind(on_release=lambda *_: self.open_search_target())
        url_card.add_widget(self.url_input)
        url_card.add_widget(go_btn)
        content.add_widget(url_card)

        control_card = NeonCard(orientation="horizontal", size_hint_y=None, height=54, padding=6, spacing=6, radius=27)
        self.btn_start = NeonButton(text="START", active=False, radius=21, font_size="13sp")
        self.btn_auto = NeonButton(
            text="AUTO",
            active=False,
            bg_rgba=RED_OFF,
            radius=21,
            font_size="13sp",
            disabled=True,
        )
        self.btn_off = NeonButton(text="OFF", active=True, radius=21, font_size="13sp")

        self.btn_start.bind(on_release=lambda *_: self.trigger_start())
        self.btn_off.bind(on_release=lambda *_: self.trigger_off())

        control_card.add_widget(self.btn_start)
        control_card.add_widget(self.btn_auto)
        control_card.add_widget(self.btn_off)
        content.add_widget(control_card)

        content.add_widget(BoxLayout())
        root.add_widget(content)
        self.add_widget(root)

    def open_search_target(self):
        raw = (self.url_input.text or "").strip() or DEFAULT_SIGNUP_URL
        if " " in raw or "." not in raw:
            target = "https://www.google.com/search?q={}".format(quote(raw))
        elif not raw.startswith(("http://", "https://")):
            target = "https://" + raw
        else:
            target = raw
        self.url_input.text = target
        self.webview_ctrl.show_url(target)

    def trigger_start(self):
        self.running = True
        self.btn_start.set_active(True)
        self.btn_off.set_active(False)
        self.btn_auto.set_active(True, custom_bg=GREEN_ACTIVE)

        self.open_search_target()
        if self._cycle_event is None:
            self._cycle_event = Clock.schedule_interval(lambda *_: self._record_account_entry(), 5.0)
        Clock.schedule_once(lambda *_: self._record_account_entry(), 1.0)

    def trigger_off(self):
        self.running = False
        if self._cycle_event is not None:
            self._cycle_event.cancel()
            self._cycle_event = None
        self.btn_start.set_active(False)
        self.btn_off.set_active(True)
        self.btn_auto.set_active(False, custom_bg=RED_OFF)
        self.webview_ctrl.hide()

    def _record_account_entry(self):
        if not self.running:
            return
        email, password = generate_account_pair()
        append_email_credential(email, password)


class DownloadScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", spacing=10, padding=[14, 14, 14, 10])

        layout.add_widget(Label(
            text="DOWNLOADS",
            bold=True,
            font_size="20sp",
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=40,
            halign="left",
        ))

        card = NeonCard(orientation="vertical", padding=12, spacing=8, radius=18)
        self.file_header = Label(
            text="",
            bold=True,
            color=TEXT_LIGHT,
            font_size="13sp",
            size_hint_y=None,
            height=40,
            halign="left",
        )
        self.file_header.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
        card.add_widget(self.file_header)

        self.file_box = TextInput(
            text="",
            readonly=False,
            background_color=(0.07, 0.04, 0.13, 1),
            foreground_color=TEXT_LIGHT,
            font_size="13sp",
        )
        card.add_widget(self.file_box)

        btn_row = BoxLayout(size_hint_y=None, height=42, spacing=8)
        refresh_btn = NeonButton(text="Refresh", active=True, radius=12, font_size="13sp")
        refresh_btn.bind(on_release=lambda *_: self.load_today_file())
        save_btn = NeonButton(text="Save File", active=False, radius=12, font_size="13sp")
        save_btn.bind(on_release=lambda *_: self.save_today_file())
        btn_row.add_widget(refresh_btn)
        btn_row.add_widget(save_btn)
        card.add_widget(btn_row)

        layout.add_widget(card)
        self.add_widget(layout)

    def on_pre_enter(self, *_):
        self.load_today_file()

    def load_today_file(self):
        path = _today_email_filepath()
        self.file_header.text = "Today File: {}\n{}".format(os.path.basename(path), path)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as fh:
                self.file_box.text = fh.read()
        else:
            self.file_box.text = ""

    def save_today_file(self):
        path = _today_email_filepath()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.file_box.text)
        self.load_today_file()


class VpnScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_proto = "SOCKS5"
        self.profiles = []

        root = BoxLayout(orientation="vertical", spacing=8, padding=[14, 12, 14, 8])
        root.add_widget(Label(
            text="Apex Creator VPN",
            bold=True,
            font_size="19sp",
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=38,
            halign="left",
        ))

        scroll = ScrollView(do_scroll_x=False)
        inner = BoxLayout(orientation="vertical", spacing=10, size_hint_y=None)
        inner.bind(minimum_height=inner.setter("height"))

        card = NeonCard(orientation="vertical", padding=12, spacing=8, radius=20, size_hint_y=None)
        card.bind(minimum_height=card.setter("height"))
        card.add_widget(Label(
            text="+ Add New Proxy Profile",
            bold=True,
            font_size="15sp",
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=28,
            halign="left",
        ))

        proto_row = BoxLayout(size_hint_y=None, height=38, spacing=8)
        self.btn_socks5 = NeonButton(text="SOCKS5", active=True, radius=12, font_size="13sp")
        self.btn_http = NeonButton(text="HTTP", active=False, radius=12, font_size="13sp")
        self.btn_socks5.bind(on_release=lambda *_: self.set_proto("SOCKS5"))
        self.btn_http.bind(on_release=lambda *_: self.set_proto("HTTP"))
        proto_row.add_widget(self.btn_socks5)
        proto_row.add_widget(self.btn_http)
        card.add_widget(proto_row)

        def _inp(hint, default=""):
            return TextInput(
                text=default,
                hint_text=hint,
                multiline=False,
                size_hint_y=None,
                height=38,
                background_color=(0.12, 0.06, 0.21, 1),
                foreground_color=TEXT_LIGHT,
                cursor_color=PURPLE_GLOW,
                font_size="13sp",
            )

        self.inp_name = _inp("Profile Name")
        self.inp_host = _inp("Server Host / IP")
        self.inp_port = _inp("Port", default="1080")
        self.inp_user = _inp("Username (Optional)")
        self.inp_pass = _inp("Password (Optional)")

        hp_row = BoxLayout(size_hint_y=None, height=38, spacing=8)
        self.inp_host.size_hint_x = 0.65
        self.inp_port.size_hint_x = 0.35
        hp_row.add_widget(self.inp_host)
        hp_row.add_widget(self.inp_port)

        card.add_widget(self.inp_name)
        card.add_widget(hp_row)
        card.add_widget(self.inp_user)
        card.add_widget(self.inp_pass)

        btn_row = BoxLayout(size_hint_y=None, height=40, spacing=8)
        ping_btn = NeonButton(text="Test Ping", active=False, radius=12, font_size="13sp")
        save_btn = NeonButton(text="Save", active=True, radius=12, font_size="13sp")
        ping_btn.bind(on_release=lambda *_: self.on_ping())
        save_btn.bind(on_release=lambda *_: self.on_save())
        btn_row.add_widget(ping_btn)
        btn_row.add_widget(save_btn)
        card.add_widget(btn_row)

        self.status_lbl = Label(
            text="No proxy active.",
            color=TEXT_MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=28,
            halign="left",
        )
        self.status_lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
        card.add_widget(self.status_lbl)

        inner.add_widget(card)

        self.list_card = NeonCard(orientation="vertical", padding=12, spacing=6, radius=18, size_hint_y=None)
        self.list_card.bind(minimum_height=self.list_card.setter("height"))
        self._render_list()
        inner.add_widget(self.list_card)

        scroll.add_widget(inner)
        root.add_widget(scroll)
        self.add_widget(root)

    def set_proto(self, proto):
        self.selected_proto = proto
        self.btn_socks5.set_active(proto == "SOCKS5")
        self.btn_http.set_active(proto == "HTTP")

    def _apply_proxy(self, proto, host, port):
        h = (host or "").strip()
        p = (port or "").strip()
        if not h or not p:
            return "Host and Port required."
        os.environ["HTTP_PROXY"] = "http://{}:{}".format(h, p)
        os.environ["HTTPS_PROXY"] = "http://{}:{}".format(h, p)
        if platform == "android":
            try:
                from jnius import autoclass

                System = autoclass("java.lang.System")
                System.setProperty("http.proxyHost", h)
                System.setProperty("http.proxyPort", p)
                System.setProperty("https.proxyHost", h)
                System.setProperty("https.proxyPort", p)
                if proto == "SOCKS5":
                    System.setProperty("socksProxyHost", h)
                    System.setProperty("socksProxyPort", p)
                return "Applied {}: {}:{}".format(proto, h, p)
            except Exception as exc:
                return "Proxy error: {}".format(exc)
        return "Saved {} ({}:{})".format(proto, h, p)

    def on_ping(self):
        import socket
        import time

        h = (self.inp_host.text or "").strip()
        try:
            p = int((self.inp_port.text or "").strip())
        except ValueError:
            self.status_lbl.text = "Invalid port."
            return
        t0 = time.monotonic()
        try:
            with socket.create_connection((h, p), timeout=3.0):
                self.status_lbl.text = "Ping OK ({} ms)".format(int((time.monotonic() - t0) * 1000))
        except Exception as exc:
            self.status_lbl.text = "Ping failed: {}".format(exc)

    def on_save(self):
        prof = {
            "name": (self.inp_name.text or "").strip() or "{} Server".format(self.selected_proto),
            "proto": self.selected_proto,
            "host": (self.inp_host.text or "").strip(),
            "port": (self.inp_port.text or "").strip(),
        }
        self.status_lbl.text = self._apply_proxy(prof["proto"], prof["host"], prof["port"])
        if prof["host"] and prof["port"]:
            self.profiles.insert(0, prof)
            self._render_list()

    def _render_list(self):
        self.list_card.clear_widgets()
        if not self.profiles:
            self.list_card.add_widget(Label(
                text="+  No Server Profile Added",
                bold=True,
                color=TEXT_LIGHT,
                font_size="14sp",
                size_hint_y=None,
                height=30,
            ))
            self.list_card.add_widget(Label(
                text="Tap above to add your SOCKS5 proxy server details",
                color=TEXT_MUTED,
                font_size="12sp",
                size_hint_y=None,
                height=24,
            ))
            return
        for prof in self.profiles:
            row = BoxLayout(size_hint_y=None, height=38, spacing=8)
            lbl = Label(
                text="{} ({}) - {}:{}".format(prof["name"], prof["proto"], prof["host"], prof["port"]),
                color=TEXT_LIGHT,
                font_size="12sp",
                halign="left",
            )
            lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
            use_btn = NeonButton(text="Use", size_hint=(None, None), size=(64, 34), active=True, radius=10, font_size="12sp")
            use_btn.bind(on_release=lambda _, p=prof: setattr(
                self.status_lbl, "text", self._apply_proxy(p["proto"], p["host"], p["port"])
            ))
            row.add_widget(lbl)
            row.add_widget(use_btn)
            self.list_card.add_widget(row)


class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", spacing=10, padding=[14, 14, 14, 10])
        layout.add_widget(Label(
            text="PROFILE",
            bold=True,
            font_size="20sp",
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=40,
            halign="left",
        ))
        card = NeonCard(orientation="vertical", padding=14, spacing=8, radius=18)
        self.info_lbl = Label(text="", color=TEXT_LIGHT, font_size="13sp", halign="left", valign="top")
        self.info_lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], val[1])))
        card.add_widget(self.info_lbl)
        layout.add_widget(card)
        self.add_widget(layout)

    def on_pre_enter(self, *_):
        self.info_lbl.text = (
            "Apex Creator Browser\nToday File: {}\nFolder: {}\nLine Format: email password".format(
                _today_email_filename(), _storage_dir()
            )
        )


class ApexCreatorApp(App):
    def build(self):
        Window.clearcolor = BG_DARK
        self.webview_ctrl = AndroidWebViewController()

        root = BoxLayout(orientation="vertical")
        self.sm = ScreenManager()
        self.home_screen = HomeScreen(self.webview_ctrl, self.switch_tab, name="home")
        self.download_screen = DownloadScreen(name="download")
        self.vpn_screen = VpnScreen(name="vpn")
        self.profile_screen = ProfileScreen(name="profile")

        self.sm.add_widget(self.home_screen)
        self.sm.add_widget(self.download_screen)
        self.sm.add_widget(self.vpn_screen)
        self.sm.add_widget(self.profile_screen)

        self.nav = BottomNavBar(on_select=self.switch_tab)
        root.add_widget(self.sm)
        root.add_widget(self.nav)
        return root

    def switch_tab(self, tab_name):
        self.sm.current = tab_name
        self.nav.set_current(tab_name)
        if tab_name != "home":
            self.webview_ctrl.hide()


if __name__ == "__main__":
    ApexCreatorApp().run()
