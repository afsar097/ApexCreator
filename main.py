import datetime
import json
import os
import random
import string
from urllib.parse import quote

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

if platform != "android":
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
TEXT_MUTED = (0.76, 0.70, 0.90, 1)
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


def generate_account_data():
    first_pool = ["Aarav", "Rohan", "Kabir", "Dev", "Neha", "Ananya", "Priya", "Diya", "Liam", "Noah"]
    last_pool = ["Sharma", "Verma", "Patel", "Nair", "Mehta", "Kapoor", "Das", "Rao", "Miller", "Cole"]
    rng = random.Random()
    fn = rng.choice(first_pool)
    ln = rng.choice(last_pool)
    num = rng.randint(100, 9999)
    username = "{}{}{}".format(fn.lower(), ln.lower(), num)
    email = "{}@gmail.com".format(username)
    pw_chars = string.ascii_lowercase + string.digits
    password = "".join(rng.choice(pw_chars) for _ in range(9))
    return {
        "first_name": fn,
        "last_name": ln,
        "username": username,
        "email": email,
        "password": password,
    }


class NeonCard(BoxLayout):
    def __init__(self, fill_rgba=CARD_DARK, border_rgba=CARD_BORDER, radius=dp(18), **kwargs):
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
                width=dp(1.4),
            )
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._line.rounded_rectangle = (self.x, self.y, self.width, self.height, self._radius)


class NeonButton(ButtonBehavior, Label):
    def __init__(self, active=False, bg_rgba=None, accent_rgba=PURPLE_GLOW, dim_rgba=PURPLE_DIM, radius=dp(16), **kwargs):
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
                width=dp(1.3),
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


class AndroidWebViewController:
    def __init__(self, on_visibility_change=None):
        self.webview = None
        self.top_bar = None
        self.url_label = None
        self.visible = False
        self.available = False
        self.on_visibility_change = on_visibility_change

        if platform == "android":
            try:
                from jnius import autoclass, PythonJavaClass, java_method

                self._autoclass = autoclass
                self.PythonActivity = autoclass("org.kivy.android.PythonActivity")
                self.WebView = autoclass("android.webkit.WebView")
                self.WebViewClient = autoclass("android.webkit.WebViewClient")
                self.Intent = autoclass("android.content.Intent")
                self.Uri = autoclass("android.net.Uri")
                self.Color = autoclass("android.graphics.Color")
                self.Gravity = autoclass("android.view.Gravity")
                self.LinearLayout = autoclass("android.widget.LinearLayout")
                self.Button = autoclass("android.widget.Button")
                self.TextView = autoclass("android.widget.TextView")
                self.FrameLayoutParams = autoclass("android.widget.FrameLayout$LayoutParams")
                self.LinearLayoutParams = autoclass("android.widget.LinearLayout$LayoutParams")
                self.View = autoclass("android.view.View")

                class SafeWebViewClient(PythonJavaClass):
                    __javainterfaces__ = ["android/webkit/WebViewClient"]
                    __javacontext__ = "app"

                    def __init__(self, activity, intent_cls, uri_cls, ctrl):
                        super().__init__()
                        self._activity = activity
                        self._Intent = intent_cls
                        self._Uri = uri_cls
                        self._ctrl = ctrl

                    @java_method("(Landroid/webkit/WebView;Ljava/lang/String;)V")
                    def onPageFinished(self, view, url):
                        if self._ctrl.url_label is not None and url:
                            self._ctrl.url_label.setText(url)

                    @java_method("(Landroid/webkit/WebView;Ljava/lang/String;)Z")
                    def shouldOverrideUrlLoading(self, view, url):
                        if not url:
                            return False
                        if url.startswith("http://") or url.startswith("https://"):
                            return False
                        if url.startswith("intent://"):
                            try:
                                intent = self._Intent.parseUri(url, self._Intent.URI_INTENT_SCHEME)
                                fallback = intent.getStringExtra("browser_fallback_url")
                                if fallback:
                                    view.loadUrl(fallback)
                                    return True
                                pkg = intent.getPackage()
                                if pkg:
                                    self._activity.startActivity(intent)
                                    return True
                            except Exception:
                                pass
                            return True
                        try:
                            ext = self._Intent(self._Intent.ACTION_VIEW, self._Uri.parse(url))
                            self._activity.startActivity(ext)
                            return True
                        except Exception:
                            return True

                class BackClickListener(PythonJavaClass):
                    __javainterfaces__ = ["android/view/View$OnClickListener"]
                    __javacontext__ = "app"

                    def __init__(self, ctrl):
                        super().__init__()
                        self._ctrl = ctrl

                    @java_method("(Landroid/view/View;)V")
                    def onClick(self, v):
                        self._ctrl.go_back_or_close()

                class CloseClickListener(PythonJavaClass):
                    __javainterfaces__ = ["android/view/View$OnClickListener"]
                    __javacontext__ = "app"

                    def __init__(self, ctrl):
                        super().__init__()
                        self._ctrl = ctrl

                    @java_method("(Landroid/view/View;)V")
                    def onClick(self, v):
                        self._ctrl.hide()

                self._SafeWebViewClient = SafeWebViewClient
                self._BackClickListener = BackClickListener
                self._CloseClickListener = CloseClickListener
                self.available = True
            except Exception:
                self.available = False

    def _set_visible_state(self, is_vis):
        self.visible = is_vis
        if callable(self.on_visibility_change):
            Clock.schedule_once(lambda *_: self.on_visibility_change(is_vis), 0)

    def ensure_mounted(self):
        if not self.available or self.webview is not None:
            return self.webview is not None
        try:
            activity = self.PythonActivity.mActivity
            ctrl = self
            bar_h = int(dp(48))

            def _create():
                bar = ctrl.LinearLayout(activity)
                bar.setOrientation(ctrl.LinearLayout.HORIZONTAL)
                bar.setGravity(ctrl.Gravity.CENTER_VERTICAL)
                bar.setBackgroundColor(ctrl.Color.parseColor("#140826"))
                bar.setPadding(int(dp(8)), int(dp(4)), int(dp(8)), int(dp(4)))

                back_btn = ctrl.Button(activity)
                back_btn.setText("< Back")
                back_btn.setTextColor(ctrl.Color.WHITE)
                back_btn.setBackgroundColor(ctrl.Color.parseColor("#6A24C8"))
                back_btn.setOnClickListener(ctrl._BackClickListener(ctrl))

                url_tv = ctrl.TextView(activity)
                url_tv.setText(DEFAULT_SIGNUP_URL)
                url_tv.setTextColor(ctrl.Color.parseColor("#E5DCFF"))
                url_tv.setSingleLine(True)
                url_tv.setPadding(int(dp(10)), 0, int(dp(10)), 0)

                close_btn = ctrl.Button(activity)
                close_btn.setText("X")
                close_btn.setTextColor(ctrl.Color.WHITE)
                close_btn.setBackgroundColor(ctrl.Color.parseColor("#9E1B32"))
                close_btn.setOnClickListener(ctrl._CloseClickListener(ctrl))

                bar.addView(back_btn, ctrl.LinearLayoutParams(ctrl.LinearLayoutParams.WRAP_CONTENT, ctrl.LinearLayoutParams.MATCH_PARENT))
                bar.addView(url_tv, ctrl.LinearLayoutParams(0, ctrl.LinearLayoutParams.MATCH_PARENT, 1.0))
                bar.addView(close_btn, ctrl.LinearLayoutParams(ctrl.LinearLayoutParams.WRAP_CONTENT, ctrl.LinearLayoutParams.MATCH_PARENT))

                bar_params = ctrl.FrameLayoutParams(ctrl.FrameLayoutParams.MATCH_PARENT, bar_h)
                bar_params.gravity = ctrl.Gravity.TOP

                wv = ctrl.WebView(activity)
                settings = wv.getSettings()
                settings.setJavaScriptEnabled(True)
                settings.setDomStorageEnabled(True)
                settings.setDatabaseEnabled(True)
                settings.setUseWideViewPort(True)
                settings.setLoadWithOverviewMode(True)
                wv.setWebViewClient(ctrl._SafeWebViewClient(activity, ctrl.Intent, ctrl.Uri, ctrl))

                wv_params = ctrl.FrameLayoutParams(
                    ctrl.FrameLayoutParams.MATCH_PARENT,
                    ctrl.FrameLayoutParams.MATCH_PARENT,
                )
                wv_params.topMargin = bar_h

                activity.addContentView(wv, wv_params)
                activity.addContentView(bar, bar_params)

                wv.setVisibility(ctrl.View.GONE)
                bar.setVisibility(ctrl.View.GONE)

                ctrl.webview = wv
                ctrl.top_bar = bar
                ctrl.url_label = url_tv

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

            ctrl = self

            def _load():
                if ctrl.webview is not None and ctrl.top_bar is not None:
                    ctrl.webview.setVisibility(ctrl.View.VISIBLE)
                    ctrl.top_bar.setVisibility(ctrl.View.VISIBLE)
                    if ctrl.url_label is not None:
                        ctrl.url_label.setText(target)
                    ctrl.webview.loadUrl(target)
                    ctrl._set_visible_state(True)

            run_on_ui_thread(_load)()
        except Exception:
            pass

    def go_back_or_close(self):
        if not self.available or self.webview is None or not self.visible:
            return False
        try:
            from android.runnable import run_on_ui_thread

            ctrl = self

            def _back():
                if ctrl.webview is not None and ctrl.webview.canGoBack():
                    ctrl.webview.goBack()
                else:
                    ctrl.hide()

            run_on_ui_thread(_back)()
            return True
        except Exception:
            return False

    def hide(self):
        if not self.available or self.webview is None:
            self._set_visible_state(False)
            return
        try:
            from android.runnable import run_on_ui_thread

            ctrl = self

            def _hide():
                if ctrl.webview is not None:
                    ctrl.webview.setVisibility(ctrl.View.GONE)
                if ctrl.top_bar is not None:
                    ctrl.top_bar.setVisibility(ctrl.View.GONE)
                ctrl._set_visible_state(False)

            run_on_ui_thread(_hide)()
        except Exception:
            pass

    def run_human_fill(self, data_dict, on_result=None):
        if not self.available or self.webview is None or not self.visible:
            if callable(on_result):
                Clock.schedule_once(lambda *_: on_result("WebView open nahi hai"), 0)
            return
        payload = json.dumps(data_dict)
        js_code = """
        (function() {
            const data = %s;
            function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
            function findField(selectors) {
                for (const s of selectors) {
                    const el = document.querySelector(s);
                    if (el && !el.disabled && el.offsetParent !== null) return el;
                }
                return null;
            }
            async function humanType(el, text) {
                if (!el || !text) return false;
                el.focus();
                el.click();
                el.value = '';
                el.dispatchEvent(new Event('input', { bubbles: true }));
                for (let i = 0; i < text.length; i++) {
                    const ch = text[i];
                    el.dispatchEvent(new KeyboardEvent('keydown', { key: ch, bubbles: true }));
                    el.value += ch;
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new KeyboardEvent('keyup', { key: ch, bubbles: true }));
                    await sleep(65 + Math.floor(Math.random() * 55));
                }
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.blur();
                return true;
            }
            (async function() {
                let filled = [];
                const fn = findField(['input[name="firstName"]', '#firstName', 'input[autocomplete="given-name"]']);
                if (fn) { await humanType(fn, data.first_name); filled.push('firstName'); }
                const ln = findField(['input[name="lastName"]', '#lastName', 'input[autocomplete="family-name"]']);
                if (ln) { await humanType(ln, data.last_name); filled.push('lastName'); }
                const usr = findField(['input[name="Username"]', 'input[type="email"]', '#username']);
                if (usr) { await humanType(usr, data.username); filled.push('username'); }
                const pw = findField(['input[name="Passwd"]', 'input[type="password"]', 'input[name="password"]']);
                if (pw) { await humanType(pw, data.password); filled.push('password'); }
                const pw2 = findField(['input[name="ConfirmPasswd"]', 'input[name="confirmPassword"]']);
                if (pw2) { await humanType(pw2, data.password); filled.push('confirmPassword'); }
                const nextBtn = Array.from(document.querySelectorAll('button, div[role="button"], input[type="submit"]'))
                    .find(b => /next|continue/i.test((b.innerText || b.value || '').trim()));
                if (nextBtn && filled.length > 0) {
                    await sleep(250);
                    nextBtn.click();
                    filled.push('next');
                }
                return filled.length ? ('Typed: ' + filled.join(', ')) : 'Form fields nahi mile';
            })();
        })();
        """ % payload
        try:
            from jnius import PythonJavaClass, java_method
            from android.runnable import run_on_ui_thread

            ctrl = self

            class JsCallback(PythonJavaClass):
                __javainterfaces__ = ["android/webkit/ValueCallback"]
                __javacontext__ = "app"

                def __init__(self, cb):
                    super().__init__()
                    self._cb = cb

                @java_method("(Ljava/lang/Object;)V")
                def onReceiveValue(self, value):
                    msg = str(value) if value is not None else "Done"
                    if callable(self._cb):
                        Clock.schedule_once(lambda *_: self._cb(msg), 0)

            def _eval():
                if ctrl.webview is not None:
                    ctrl.webview.evaluateJavascript(js_code, JsCallback(on_result))

            run_on_ui_thread(_eval)()
        except Exception as exc:
            if callable(on_result):
                Clock.schedule_once(lambda *_: on_result("JS error: {}".format(exc)), 0)


class BottomNavBar(BoxLayout):
    def __init__(self, on_select, **kwargs):
        super().__init__(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(64),
            padding=[dp(8), dp(6)],
            spacing=dp(6),
            **kwargs,
        )
        with self.canvas.before:
            Color(*NAV_BG)
            self._bg = Rectangle(pos=self.pos, size=self.size)
            Color(*CARD_BORDER)
            self._top_line = Line(points=[self.x, self.top, self.right, self.top], width=dp(1.1))
        self.bind(pos=self._sync, size=self._sync)

        self.buttons = {}
        for key, label in [("home", "Home"), ("download", "Download"), ("vpn", "VPN"), ("profile", "Profile")]:
            btn = NeonButton(text=label, active=(key == "home"), radius=dp(12), font_size=sp(13))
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
        self._auto_event = None
        self.last_data = None

        root = FloatLayout(size_hint=(1, 1))

        with root.canvas.before:
            Color(*BG_DARK)
            self._bg_rect = Rectangle(pos=root.pos, size=root.size)
        root.bind(
            pos=lambda _, val: setattr(self._bg_rect, "pos", val),
            size=lambda _, val: setattr(self._bg_rect, "size", val),
        )

        bg_img_path = _asset_path("home_bg.jpg")
        if os.path.exists(bg_img_path):
            root.add_widget(Image(
                source=bg_img_path,
                allow_stretch=True,
                keep_ratio=False,
                size_hint=(1, 1),
                pos_hint={"x": 0, "y": 0},
            ))

        content = BoxLayout(
            orientation="vertical",
            padding=[dp(18), dp(24), dp(18), dp(16)],
            spacing=dp(12),
            size_hint=(1, 1),
        )

        # Space aligned cleanly with reference layout while keeping controls easy to tap
        content.add_widget(BoxLayout(size_hint_y=None, height=dp(260)))

        url_card = NeonCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            padding=[dp(14), dp(6)],
            spacing=dp(8),
            radius=dp(26),
        )
        self.url_input = TextInput(
            text=DEFAULT_SIGNUP_URL,
            hint_text="Search or enter URL",
            multiline=False,
            background_color=(0, 0, 0, 0),
            foreground_color=TEXT_LIGHT,
            cursor_color=PURPLE_GLOW,
            font_size=sp(13),
        )
        self.url_input.bind(on_text_validate=lambda *_: self.open_search_target())
        go_btn = NeonButton(
            text="GO",
            size_hint=(None, None),
            size=(dp(54), dp(38)),
            active=True,
            radius=dp(18),
            font_size=sp(12),
        )
        go_btn.bind(on_release=lambda *_: self.open_search_target())
        url_card.add_widget(self.url_input)
        url_card.add_widget(go_btn)
        content.add_widget(url_card)

        control_card = NeonCard(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(52),
            padding=dp(6),
            spacing=dp(6),
            radius=dp(26),
        )
        self.btn_start = NeonButton(text="START", active=False, radius=dp(20), font_size=sp(13))
        self.btn_auto = NeonButton(
            text="AUTO",
            active=False,
            bg_rgba=RED_OFF,
            radius=dp(20),
            font_size=sp(13),
            disabled=True,
        )
        self.btn_off = NeonButton(text="OFF", active=True, radius=dp(20), font_size=sp(13))

        self.btn_start.bind(on_release=lambda *_: self.trigger_start())
        self.btn_off.bind(on_release=lambda *_: self.trigger_off())

        control_card.add_widget(self.btn_start)
        control_card.add_widget(self.btn_auto)
        control_card.add_widget(self.btn_off)
        content.add_widget(control_card)

        self.status_lbl = Label(
            text="Status: OFF",
            color=TEXT_LIGHT,
            font_size=sp(12),
            bold=True,
            size_hint_y=None,
            height=dp(26),
        )
        content.add_widget(self.status_lbl)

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
        self.status_lbl.text = "Status: AUTO ACTIVE (Human typing...)"

        self.open_search_target()
        if self._auto_event is None:
            self._auto_event = Clock.schedule_interval(lambda *_: self._run_auto_step(), 6.0)
        Clock.schedule_once(lambda *_: self._run_auto_step(), 2.5)

    def trigger_off(self):
        self.running = False
        if self._auto_event is not None:
            self._auto_event.cancel()
            self._auto_event = None
        self.btn_start.set_active(False)
        self.btn_off.set_active(True)
        self.btn_auto.set_active(False, custom_bg=RED_OFF)
        self.status_lbl.text = "Status: OFF"
        self.webview_ctrl.hide()

    def _run_auto_step(self):
        if not self.running:
            return
        acc = generate_account_data()
        self.last_data = acc
        append_email_credential(acc["email"], acc["password"])
        self.status_lbl.text = "Saved: {} | Typing...".format(acc["email"])

        def _on_js(msg):
            if self.running:
                self.status_lbl.text = "{} | {}".format(acc["email"], msg)

        self.webview_ctrl.run_human_fill(acc, on_result=_on_js)


class DownloadScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", spacing=dp(10), padding=[dp(14), dp(14), dp(14), dp(10)])

        layout.add_widget(Label(
            text="DOWNLOADS",
            bold=True,
            font_size=sp(20),
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=dp(40),
            halign="left",
        ))

        card = NeonCard(orientation="vertical", padding=dp(12), spacing=dp(8), radius=dp(18))
        self.file_header = Label(
            text="",
            bold=True,
            color=TEXT_LIGHT,
            font_size=sp(13),
            size_hint_y=None,
            height=dp(44),
            halign="left",
        )
        self.file_header.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
        card.add_widget(self.file_header)

        self.file_box = TextInput(
            text="",
            hint_text="Aaj ki file abhi khali hai. START dabane par entries yahan aayengi.",
            readonly=False,
            background_color=(0.07, 0.04, 0.13, 1),
            foreground_color=TEXT_LIGHT,
            font_size=sp(13),
        )
        card.add_widget(self.file_box)

        btn_row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        refresh_btn = NeonButton(text="Refresh", active=True, radius=dp(12), font_size=sp(13))
        refresh_btn.bind(on_release=lambda *_: self.load_today_file())
        save_btn = NeonButton(text="Save File", active=False, radius=dp(12), font_size=sp(13))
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

        root = BoxLayout(orientation="vertical", spacing=dp(8), padding=[dp(14), dp(12), dp(14), dp(8)])
        root.add_widget(Label(
            text="Apex Creator VPN",
            bold=True,
            font_size=sp(19),
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=dp(38),
            halign="left",
        ))

        scroll = ScrollView(do_scroll_x=False)
        inner = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        inner.bind(minimum_height=inner.setter("height"))

        card = NeonCard(orientation="vertical", padding=dp(12), spacing=dp(8), radius=dp(20), size_hint_y=None)
        card.bind(minimum_height=card.setter("height"))
        card.add_widget(Label(
            text="+ Add New Proxy Profile",
            bold=True,
            font_size=sp(15),
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=dp(28),
            halign="left",
        ))

        proto_row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        self.btn_socks5 = NeonButton(text="SOCKS5", active=True, radius=dp(12), font_size=sp(13))
        self.btn_http = NeonButton(text="HTTP", active=False, radius=dp(12), font_size=sp(13))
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
                height=dp(38),
                background_color=(0.12, 0.06, 0.21, 1),
                foreground_color=TEXT_LIGHT,
                cursor_color=PURPLE_GLOW,
                font_size=sp(13),
            )

        self.inp_name = _inp("Profile Name")
        self.inp_host = _inp("Server Host / IP")
        self.inp_port = _inp("Port", default="1080")
        self.inp_user = _inp("Username (Optional)")
        self.inp_pass = _inp("Password (Optional)")

        hp_row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        self.inp_host.size_hint_x = 0.65
        self.inp_port.size_hint_x = 0.35
        hp_row.add_widget(self.inp_host)
        hp_row.add_widget(self.inp_port)

        card.add_widget(self.inp_name)
        card.add_widget(hp_row)
        card.add_widget(self.inp_user)
        card.add_widget(self.inp_pass)

        btn_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        ping_btn = NeonButton(text="Test Ping", active=False, radius=dp(12), font_size=sp(13))
        save_btn = NeonButton(text="Save", active=True, radius=dp(12), font_size=sp(13))
        ping_btn.bind(on_release=lambda *_: self.on_ping())
        save_btn.bind(on_release=lambda *_: self.on_save())
        btn_row.add_widget(ping_btn)
        btn_row.add_widget(save_btn)
        card.add_widget(btn_row)

        self.status_lbl = Label(
            text="No proxy active.",
            color=TEXT_MUTED,
            font_size=sp(12),
            size_hint_y=None,
            height=dp(28),
            halign="left",
        )
        self.status_lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
        card.add_widget(self.status_lbl)

        inner.add_widget(card)

        self.list_card = NeonCard(orientation="vertical", padding=dp(12), spacing=dp(6), radius=dp(18), size_hint_y=None)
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
                font_size=sp(14),
                size_hint_y=None,
                height=dp(30),
            ))
            self.list_card.add_widget(Label(
                text="Tap above to add your SOCKS5 proxy server details",
                color=TEXT_MUTED,
                font_size=sp(12),
                size_hint_y=None,
                height=dp(24),
            ))
            return
        for prof in self.profiles:
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
            lbl = Label(
                text="{} ({}) - {}:{}".format(prof["name"], prof["proto"], prof["host"], prof["port"]),
                color=TEXT_LIGHT,
                font_size=sp(12),
                halign="left",
            )
            lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
            use_btn = NeonButton(
                text="Use",
                size_hint=(None, None),
                size=(dp(64), dp(34)),
                active=True,
                radius=dp(10),
                font_size=sp(12),
            )
            use_btn.bind(on_release=lambda _, p=prof: setattr(
                self.status_lbl, "text", self._apply_proxy(p["proto"], p["host"], p["port"])
            ))
            row.add_widget(lbl)
            row.add_widget(use_btn)
            self.list_card.add_widget(row)


class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", spacing=dp(10), padding=[dp(14), dp(14), dp(14), dp(10)])
        layout.add_widget(Label(
            text="PROFILE",
            bold=True,
            font_size=sp(20),
            color=TEXT_LIGHT,
            size_hint_y=None,
            height=dp(40),
            halign="left",
        ))
        card = NeonCard(orientation="vertical", padding=dp(14), spacing=dp(8), radius=dp(18))
        self.info_lbl = Label(text="", color=TEXT_LIGHT, font_size=sp(13), halign="left", valign="top")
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
        Window.bind(on_keyboard=self._on_keyboard)
        self.webview_ctrl = AndroidWebViewController(on_visibility_change=self._on_webview_vis)

        root = BoxLayout(orientation="vertical", size_hint=(1, 1))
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

    def _on_keyboard(self, _window, key, *_args):
        if key == 27:  # Android Back button / gesture
            if self.webview_ctrl.visible:
                self.webview_ctrl.go_back_or_close()
                return True
            if self.sm.current != "home":
                self.switch_tab("home")
                return True
        return False

    def _on_webview_vis(self, is_vis):
        if not is_vis and self.home_screen.running:
            self.home_screen.trigger_off()

    def switch_tab(self, tab_name):
        self.sm.current = tab_name
        self.nav.set_current(tab_name)
        if tab_name != "home":
            self.webview_ctrl.hide()


if __name__ == "__main__":
    ApexCreatorApp().run()
