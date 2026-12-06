import os
import random
import socket
import string
from datetime import datetime
from faker import Faker
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

try:
    from jnius import autoclass, cast
    HAS_JNIUS = True
except Exception:
    HAS_JNIUS = False


BG_DARK = get_color_from_hex("#0D0915")
CARD_DARK = get_color_from_hex("#171026")
INPUT_DARK = get_color_from_hex("#201636")
NEON_PURPLE = get_color_from_hex("#9B30FF")
NEON_GLOW = get_color_from_hex("#B84DFF")
TEXT_WHITE = get_color_from_hex("#F7F3FF")
TEXT_MUTED = get_color_from_hex("#A99CC4")


DEVICE_MODELS = [
    "OnePlus 12R",
    "Google Pixel 8",
    "Samsung Galaxy S23",
    "Xiaomi 14",
    "Nothing Phone (2)",
    "iQOO 12",
]


def style_card(widget, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=16, line_width=1.5):
    def _redraw(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(*bg_color)
            RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
            Color(*border_color)
            Line(
                rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, dp(radius)),
                width=dp(line_width),
            )

    widget.bind(pos=_redraw, size=_redraw)
    _redraw()


class NeonButton(Button):
    def __init__(self, active=False, **kwargs):
        super().__init__(**kwargs)
        self.active = active
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = TEXT_WHITE
        self.bold = True
        self.font_size = "14sp"
        self.bind(pos=self._draw, size=self._draw, active=self._draw, state=self._draw)
        self._draw()

    def _draw(self, *_):
        self.canvas.before.clear()
        fill = NEON_PURPLE if self.active else INPUT_DARK
        if self.state == "down":
            fill = NEON_GLOW
        border = NEON_GLOW if self.active else NEON_PURPLE
        with self.canvas.before:
            Color(*fill)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])
            Color(*border)
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(14)),
                width=dp(1.4),
            )


class NeonInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_active = ""
        self.background_color = (0, 0, 0, 0)
        self.foreground_color = TEXT_WHITE
        self.hint_text_color = TEXT_MUTED
        self.cursor_color = NEON_GLOW
        self.multiline = False
        self.padding = [dp(12), dp(10)]
        self.font_size = "14sp"
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*INPUT_DARK)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
            Color(*NEON_PURPLE)
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(12)),
                width=dp(1.2),
            )


class ApexCreatorApp(App):
    def build(self):
        Window.clearcolor = BG_DARK
        self.fake = Faker()
        self.mode = "START"  # START | AUTO | OFF
        self.auto_event = None
        self.proxy_type = "SOCKS5"
        self.saved_proxies = []
        self.active_proxy = None
        self.vpn_connected = False
        self.records = []

        self.storage_dir = self._resolve_storage_dir()
        os.makedirs(self.storage_dir, exist_ok=True)
        self.credentials_file = os.path.join(self.storage_dir, "apex_credentials.txt")
        self._load_existing_records()

        root = BoxLayout(orientation="vertical")

        # Top Header Bar
        header = BoxLayout(size_hint_y=None, height=dp(56), padding=[dp(12), dp(8)], spacing=dp(10))
        style_card(header, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=0, line_width=1)

        self.menu_btn = NeonButton(text="=", size_hint=(None, None), size=(dp(40), dp(40)))
        self.menu_btn.bind(on_press=lambda *_: self._set_status("Menu: Test profile & export ready"))

        self.header_title = Label(
            text="APEX CREATOR BROWSER",
            color=TEXT_WHITE,
            bold=True,
            font_size="16sp",
            halign="center",
            valign="middle",
        )
        self.header_title.bind(size=self.header_title.setter("text_size"))

        top_logo = self._make_logo_widget(size=(dp(40), dp(40)))

        header.add_widget(self.menu_btn)
        header.add_widget(self.header_title)
        header.add_widget(top_logo)
        root.add_widget(header)

        # Main Screen Container
        self.screen_area = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        root.add_widget(self.screen_area)

        # Screens
        self.home_screen = self._build_home_screen()
        self.download_screen = self._build_download_screen()
        self.vpn_screen = self._build_vpn_screen()
        self.profile_screen = self._build_profile_screen()

        # Bottom Navigation Bar
        nav = GridLayout(cols=4, size_hint_y=None, height=dp(62), padding=[dp(6), dp(6)], spacing=dp(6))
        style_card(nav, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=0, line_width=1.2)

        self.nav_buttons = {}
        for tab_name in ("Home", "Download", "VPN", "Profile"):
            btn = NeonButton(text=tab_name, active=(tab_name == "Home"))
            btn.bind(on_press=lambda _, name=tab_name: self.switch_tab(name))
            self.nav_buttons[tab_name] = btn
            nav.add_widget(btn)

        root.add_widget(nav)
        self.switch_tab("Home")
        return root

    def _resolve_storage_dir(self):
        if HAS_JNIUS:
            try:
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Environment = autoclass("android.os.Environment")
                ctx = PythonActivity.mActivity
                downloads = ctx.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS)
                if downloads is not None:
                    return os.path.join(downloads.getAbsolutePath(), "ApexCreator")
            except Exception:
                pass
        base = self.user_data_dir if hasattr(self, "user_data_dir") and self.user_data_dir else os.getcwd()
        return os.path.join(base, "downloads")

    def _make_logo_widget(self, size=(dp(96), dp(96))):
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            return Image(source=logo_path, size_hint=(None, None), size=size, allow_stretch=True, keep_ratio=True)
        lbl = Label(text="AC", color=NEON_GLOW, bold=True, font_size="22sp", size_hint=(None, None), size=size)
        style_card(lbl, bg_color=INPUT_DARK, border_color=NEON_PURPLE, radius=20, line_width=1.5)
        return lbl

    def _load_existing_records(self):
        if os.path.exists(self.credentials_file):
            with open(self.credentials_file, "r", encoding="utf-8") as f:
                for line in f:
                    cleaned = line.strip()
                    if cleaned:
                        self.records.append(cleaned)

    def _append_credential_line(self, email, password):
        entry = f"{email}       {password}"
        self.records.append(entry)
        with open(self.credentials_file, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
        self._refresh_download_view()
        self._refresh_profile_view()

    def _generate_test_identity(self):
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        birth_year = random.randint(1990, 2003)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        gender = random.choice(["Female", "Male", "Rather not say"])

        handle_base = f"{first_name}.{last_name}".lower()
        handle_clean = "".join(ch for ch in handle_base if ch.isalnum() or ch == ".")
        suffix = random.randint(100, 9999)
        email = f"{handle_clean}{suffix}@gmail.com"

        pw_chars = string.ascii_letters + string.digits + "!@#$%"
        password = "".join(random.choice(pw_chars) for _ in range(12))
        device_label = f"{random.choice(DEVICE_MODELS)}-{random.randint(100, 999)}"

        return {
            "first_name": first_name,
            "last_name": last_name,
            "dob": f"{birth_month:02d}/{birth_day:02d}/{birth_year}",
            "gender": gender,
            "email": email,
            "password": password,
            "device": device_label,
        }

    def _open_url_in_browser(self, url):
        target = url.strip()
        if not target:
            target = "https://accounts.google.com"
        if not target.startswith(("http://", "https://")):
            target = "https://" + target

        if HAS_JNIUS:
            try:
                Intent = autoclass("android.content.Intent")
                Uri = autoclass("android.net.Uri")
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                intent = Intent(Intent.ACTION_VIEW, Uri.parse(target))
                current_activity = cast("android.app.Activity", PythonActivity.mActivity)
                current_activity.startActivity(intent)
                return f"Opened URL: {target}"
            except Exception as exc:
                return f"Browser intent note: {exc}"
        return f"Prepared URL: {target}"

    def _build_home_screen(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10))

        hero = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(155), padding=dp(10), spacing=dp(6))
        style_card(hero, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=18, line_width=1.6)

        logo_wrap = BoxLayout(size_hint_y=None, height=dp(84))
        logo_wrap.add_widget(Label())
        logo_wrap.add_widget(self._make_logo_widget(size=(dp(82), dp(82))))
        logo_wrap.add_widget(Label())

        title_lbl = Label(text="APEX CREATOR", color=TEXT_WHITE, bold=True, font_size="20sp", size_hint_y=None, height=dp(28))
        sub_lbl = Label(text="BROWSER", color=NEON_GLOW, bold=True, font_size="13sp", size_hint_y=None, height=dp(20))

        hero.add_widget(logo_wrap)
        hero.add_widget(title_lbl)
        hero.add_widget(sub_lbl)
        box.add_widget(hero)

        # URL / Search Bar + Open Browser Button
        url_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        self.url_input = NeonInput(hint_text="Search or enter URL", text="https://accounts.google.com")
        open_btn = NeonButton(text="Open", size_hint_x=None, width=dp(76))
        open_btn.bind(on_press=lambda *_: self._set_status(self._open_url_in_browser(self.url_input.text)))
        url_row.add_widget(self.url_input)
        url_row.add_widget(open_btn)
        box.add_widget(url_row)

        # START | AUTO | OFF Switch Bar
        mode_bar = GridLayout(cols=3, size_hint_y=None, height=dp(48), padding=dp(4), spacing=dp(6))
        style_card(mode_bar, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=16, line_width=1.5)

        self.mode_buttons = {}
        for m_name in ("START", "AUTO", "OFF"):
            btn = NeonButton(text=m_name, active=(m_name == self.mode))
            btn.bind(on_press=lambda _, mode_val=m_name: self.set_mode(mode_val))
            self.mode_buttons[m_name] = btn
            mode_bar.add_widget(btn)
        box.add_widget(mode_bar)

        # Generated Test Profile Card
        self.profile_card = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(4))
        style_card(self.profile_card, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=16, line_width=1.4)

        self.profile_detail_label = Label(
            text="Tap START or AUTO to generate a fresh test profile and device label.",
            color=TEXT_WHITE,
            font_size="13sp",
            halign="left",
            valign="top",
        )
        self.profile_detail_label.bind(size=self.profile_detail_label.setter("text_size"))
        self.profile_card.add_widget(self.profile_detail_label)
        box.add_widget(self.profile_card)

        self.home_status = Label(
            text=f"Saved file: {self.credentials_file}",
            color=TEXT_MUTED,
            font_size="11sp",
            size_hint_y=None,
            height=dp(24),
            halign="center",
        )
        self.home_status.bind(size=self.home_status.setter("text_size"))
        box.add_widget(self.home_status)

        return box

    def _build_download_screen(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10))

        top_card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(96), padding=dp(10), spacing=dp(6))
        style_card(top_card, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=16, line_width=1.5)

        self.download_path_label = Label(
            text=f"File Path:\n{self.credentials_file}",
            color=TEXT_WHITE,
            font_size="12sp",
            halign="left",
            valign="middle",
        )
        self.download_path_label.bind(size=self.download_path_label.setter("text_size"))

        btn_row = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(8))
        add_sample_btn = NeonButton(text="Add Test Entry", font_size="12sp")
        add_sample_btn.bind(on_press=lambda *_: self.run_single_cycle(open_browser=False))

        clear_btn = NeonButton(text="Clear File", font_size="12sp")
        clear_btn.bind(on_press=self._clear_credentials_file)

        btn_row.add_widget(add_sample_btn)
        btn_row.add_widget(clear_btn)

        top_card.add_widget(self.download_path_label)
        top_card.add_widget(btn_row)
        box.add_widget(top_card)

        list_card = BoxLayout(orientation="vertical", padding=dp(10))
        style_card(list_card, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=16, line_width=1.4)

        scroll = ScrollView()
        self.records_label = Label(
            text="No entries saved yet.",
            color=TEXT_WHITE,
            font_size="13sp",
            size_hint_y=None,
            halign="left",
            valign="top",
        )
        self.records_label.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val, None)),
            texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(12)),
        )
        scroll.add_widget(self.records_label)
        list_card.add_widget(scroll)
        box.add_widget(list_card)

        self._refresh_download_view()
        return box

    def _build_vpn_screen(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8))

        card = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        style_card(card, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=18, line_width=1.6)

        title = Label(
            text="+ Add New Proxy Profile",
            color=TEXT_WHITE,
            bold=True,
            font_size="15sp",
            size_hint_y=None,
            height=dp(26),
            halign="left",
        )
        title.bind(size=title.setter("text_size"))
        card.add_widget(title)

        proto_row = GridLayout(cols=2, size_hint_y=None, height=dp(42), spacing=dp(8))
        self.socks_btn = NeonButton(text="SOCKS5", active=True)
        self.http_btn = NeonButton(text="HTTP", active=False)
        self.socks_btn.bind(on_press=lambda *_: self._set_proxy_type("SOCKS5"))
        self.http_btn.bind(on_press=lambda *_: self._set_proxy_type("HTTP"))
        proto_row.add_widget(self.socks_btn)
        proto_row.add_widget(self.http_btn)
        card.add_widget(proto_row)

        self.proxy_name_input = NeonInput(hint_text="Profile Name", size_hint_y=None, height=dp(42))
        card.add_widget(self.proxy_name_input)

        host_port_row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        self.proxy_host_input = NeonInput(hint_text="Server Host / IP")
        self.proxy_port_input = NeonInput(hint_text="Port", text="1080", size_hint_x=None, width=dp(96))
        host_port_row.add_widget(self.proxy_host_input)
        host_port_row.add_widget(self.proxy_port_input)
        card.add_widget(host_port_row)

        self.proxy_user_input = NeonInput(hint_text="Username (Optional)", size_hint_y=None, height=dp(42))
        self.proxy_pass_input = NeonInput(hint_text="Password (Optional)", password=True, size_hint_y=None, height=dp(42))
        card.add_widget(self.proxy_user_input)
        card.add_widget(self.proxy_pass_input)

        action_row = GridLayout(cols=3, size_hint_y=None, height=dp(42), spacing=dp(8))
        ping_btn = NeonButton(text="Test Ping", font_size="13sp")
        save_btn = NeonButton(text="Save", active=True, font_size="13sp")
        self.connect_btn = NeonButton(text="Connect", font_size="13sp")

        ping_btn.bind(on_press=self._test_proxy_ping)
        save_btn.bind(on_press=self._save_proxy_profile)
        self.connect_btn.bind(on_press=self._toggle_vpn_connect)

        action_row.add_widget(ping_btn)
        action_row.add_widget(save_btn)
        action_row.add_widget(self.connect_btn)
        card.add_widget(action_row)

        self.vpn_status_label = Label(
            text="Status: Disconnected | No Server Profile Added",
            color=TEXT_MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(36),
            halign="center",
        )
        self.vpn_status_label.bind(size=self.vpn_status_label.setter("text_size"))
        card.add_widget(self.vpn_status_label)

        box.add_widget(card)
        return box

    def _build_profile_screen(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10))

        card = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        style_card(card, bg_color=CARD_DARK, border_color=NEON_PURPLE, radius=18, line_width=1.6)

        logo_row = BoxLayout(size_hint_y=None, height=dp(76))
        logo_row.add_widget(Label())
        logo_row.add_widget(self._make_logo_widget(size=(dp(72), dp(72))))
        logo_row.add_widget(Label())
        card.add_widget(logo_row)

        self.profile_summary_label = Label(
            text="Apex Creator Profile\nTotal Saved Entries: 0\nActive Proxy: None",
            color=TEXT_WHITE,
            font_size="14sp",
            halign="center",
            valign="middle",
        )
        self.profile_summary_label.bind(size=self.profile_summary_label.setter("text_size"))
        card.add_widget(self.profile_summary_label)

        box.add_widget(card)
        self._refresh_profile_view()
        return box

    def switch_tab(self, tab_name):
        self.screen_area.clear_widgets()
        screens = {
            "Home": self.home_screen,
            "Download": self.download_screen,
            "VPN": self.vpn_screen,
            "Profile": self.profile_screen,
        }
        self.screen_area.add_widget(screens[tab_name])
        for name, btn in self.nav_buttons.items():
            btn.active = (name == tab_name)

    def set_mode(self, mode_val):
        self.mode = mode_val
        for name, btn in self.mode_buttons.items():
            btn.active = (name == mode_val)

        if self.auto_event is not None:
            self.auto_event.cancel()
            self.auto_event = None

        if mode_val == "START":
            self.run_single_cycle(open_browser=True)
        elif mode_val == "AUTO":
            self.run_single_cycle(open_browser=False)
            self.auto_event = Clock.schedule_interval(lambda *_: self.run_single_cycle(open_browser=False), 5.0)
        else:
            self._set_status("Mode OFF: Stopped.")

    def run_single_cycle(self, open_browser=False):
        data = self._generate_test_identity()
        self.profile_detail_label.text = (
            f"New Device: {data['device']}\n"
            f"First Name: {data['first_name']} | Last Name: {data['last_name']}\n"
            f"DOB (1990-2003): {data['dob']} | Gender: {data['gender']}\n"
            f"Email: {data['email']}\n"
            f"Password: {data['password']}"
        )
        self._append_credential_line(data["email"], data["password"])
        status_msg = f"Generated new device ({data['device']}) & saved entry."
        if open_browser:
            status_msg = f"{status_msg} | {self._open_url_in_browser(self.url_input.text)}"
        self._set_status(status_msg)

    def _clear_credentials_file(self, *_):
        self.records = []
        with open(self.credentials_file, "w", encoding="utf-8") as f:
            f.write("")
        self._refresh_download_view()
        self._refresh_profile_view()
        self._set_status("Cleared saved credentials file.")

    def _refresh_download_view(self):
        if hasattr(self, "records_label"):
            self.records_label.text = "\n".join(self.records) if self.records else "No entries saved yet."
        if hasattr(self, "download_path_label"):
            self.download_path_label.text = f"File Path:\n{self.credentials_file}"

    def _refresh_profile_view(self):
        if hasattr(self, "profile_summary_label"):
            proxy_txt = (
                f"{self.active_proxy['type']} - {self.active_proxy['name']} ({self.active_proxy['host']}:{self.active_proxy['port']})"
                if self.active_proxy
                else "None"
            )
            conn_txt = "Connected" if self.vpn_connected else "Disconnected"
            self.profile_summary_label.text = (
                f"Apex Creator Profile\n"
                f"Updated: {datetime.now().strftime('%H:%M:%S')}\n"
                f"Saved Entries: {len(self.records)}\n"
                f"Active Proxy: {proxy_txt}\n"
                f"VPN State: {conn_txt}"
            )

    def _set_proxy_type(self, p_type):
        self.proxy_type = p_type
        self.socks_btn.active = (p_type == "SOCKS5")
        self.http_btn.active = (p_type == "HTTP")

    def _test_proxy_ping(self, *_):
        host = self.proxy_host_input.text.strip()
        port_txt = self.proxy_port_input.text.strip() or "1080"
        if not host:
            self.vpn_status_label.text = "Enter Server Host / IP first."
            return
        try:
            port = int(port_txt)
            with socket.create_connection((host, port), timeout=3):
                self.vpn_status_label.text = f"Reachable: {host}:{port} ({self.proxy_type})"
        except Exception as exc:
            self.vpn_status_label.text = f"Ping check failed: {exc}"

    def _save_proxy_profile(self, *_):
        host = self.proxy_host_input.text.strip()
        port = self.proxy_port_input.text.strip() or "1080"
        name = self.proxy_name_input.text.strip() or f"{self.proxy_type}-{host}"
        if not host:
            self.vpn_status_label.text = "Please enter Server Host / IP before saving."
            return

        profile = {
            "type": self.proxy_type,
            "name": name,
            "host": host,
            "port": port,
            "username": self.proxy_user_input.text.strip(),
            "password": self.proxy_pass_input.text.strip(),
        }
        self.saved_proxies.append(profile)
        self.active_proxy = profile
        self.vpn_status_label.text = f"Saved: {name} ({self.proxy_type} {host}:{port}). Ready to Connect."
        self._refresh_profile_view()

    def _toggle_vpn_connect(self, *_):
        if not self.active_proxy:
            self.vpn_status_label.text = "Save a proxy profile first, then tap Connect."
            return
        self.vpn_connected = not self.vpn_connected
        self.connect_btn.active = self.vpn_connected
        self.connect_btn.text = "Disconnect" if self.vpn_connected else "Connect"
        state_str = "Connected" if self.vpn_connected else "Disconnected"
        self.vpn_status_label.text = f"{state_str}: {self.active_proxy['name']} ({self.active_proxy['host']}:{self.active_proxy['port']})"
        self._refresh_profile_view()

    def _set_status(self, msg):
        if hasattr(self, "home_status"):
            self.home_status.text = msg


if __name__ == "__main__":
    ApexCreatorApp().run()
