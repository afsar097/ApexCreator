import os
import random
import string
from urllib.parse import quote

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.textinput import TextInput
from kivy.utils import platform

try:
    from faker import Faker as _FakerClass
except ImportError:
    _FakerClass = None


class _FallbackFaker:
    """Lightweight fallback when Faker is not bundled in the Android APK."""

    FIRST_NAMES = [
        "Aarav", "Rohan", "Kabir", "Vikram", "Neha", "Ananya", "Priya", "Simran",
        "Liam", "Noah", "Ethan", "Mason", "Chloe", "Sophia", "Maya", "Zoya",
    ]
    LAST_NAMES = [
        "Sharma", "Verma", "Patel", "Nair", "Kapoor", "Mehta", "Das", "Khan",
        "Smith", "Brown", "Miller", "Taylor", "Anderson", "Thomas", "Moore",
    ]
    DOMAINS = ["example.org", "mailtest.net", "demo-inbox.org", "sandboxmail.com"]
    STREETS = ["MG Road", "Park Avenue", "Lake View", "Station Road", "Oak Street"]
    CITIES = ["Mumbai", "Pune", "Bengaluru", "Delhi", "Austin", "Toronto", "London"]

    def __init__(self):
        self._rng = random.Random()

    def name(self) -> str:
        return f"{self._rng.choice(self.FIRST_NAMES)} {self._rng.choice(self.LAST_NAMES)}"

    def user_name(self) -> str:
        first = self._rng.choice(self.FIRST_NAMES).lower()
        last = self._rng.choice(self.LAST_NAMES).lower()
        num = self._rng.randint(10, 999)
        return f"{first}.{last}{num}"

    def email(self) -> str:
        return f"{self.user_name()}@{self._rng.choice(self.DOMAINS)}"

    def password(self, length: int = 12) -> str:
        chars = string.ascii_letters + string.digits + "!@#$%"
        return "".join(self._rng.choice(chars) for _ in range(max(8, length)))

    def phone_number(self) -> str:
        return f"+1-555-{self._rng.randint(100, 999)}-{self._rng.randint(1000, 9999)}"

    def address(self) -> str:
        num = self._rng.randint(10, 999)
        street = self._rng.choice(self.STREETS)
        city = self._rng.choice(self.CITIES)
        return f"{num} {street}, {city}"


fake = _FakerClass() if _FakerClass is not None else _FallbackFaker()


def _storage_path(filename: str) -> str:
    app = App.get_running_app()
    base_dir = app.user_data_dir if app and getattr(app, "user_data_dir", None) else os.getcwd()
    os.makedirs(base_dir, exist_ok=True)
    return os.path.join(base_dir, filename)


def open_external_url(url: str) -> str:
    target = (url or "").strip()
    if not target:
        return "Enter a valid URL first."
    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    if platform == "android":
        try:
            from android.content import Intent
            from android.net import Uri
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(target))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            PythonActivity.mActivity.startActivity(intent)
            return f"Opened in browser: {target}"
        except Exception as exc:
            return f"Android intent error: {exc}"

    import webbrowser
    webbrowser.open(target)
    return f"Opened in browser: {target}"


def _show_popup(title: str, message: str) -> None:
    content = BoxLayout(orientation="vertical", padding=12, spacing=10)
    content.add_widget(Label(text=message, text_size=(Window.width * 0.75, None), halign="left", valign="middle"))
    close_btn = Button(text="OK", size_hint_y=None, height=44)
    content.add_widget(close_btn)
    popup = Popup(title=title, content=content, size_hint=(0.85, 0.45))
    close_btn.bind(on_release=popup.dismiss)
    popup.open()


class BrowserHomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=12, spacing=10)

        root.add_widget(Label(text="Apex Creator Browser", font_size="22sp", size_hint_y=None, height=40))

        nav_bar = BoxLayout(size_hint_y=None, height=46, spacing=8)
        self.url_input = TextInput(
            text="https://example.org",
            hint_text="Enter URL or search query",
            multiline=False,
            size_hint_x=0.72,
        )
        go_btn = Button(text="Open", size_hint_x=0.28)
        go_btn.bind(on_release=self.on_open_url)
        nav_bar.add_widget(self.url_input)
        nav_bar.add_widget(go_btn)
        root.add_widget(nav_bar)

        self.status_label = Label(
            text="Ready",
            size_hint_y=None,
            height=36,
            halign="left",
            valign="middle",
        )
        self.status_label.bind(size=self._sync_status_text_size)
        root.add_widget(self.status_label)

        menu_row = BoxLayout(size_hint_y=None, height=48, spacing=8)
        id_btn = Button(text="Test Identity")
        id_btn.bind(on_release=lambda *_: setattr(self.manager, "current", "identity"))
        vpn_btn = Button(text="Proxy / VPN")
        vpn_btn.bind(on_release=lambda *_: setattr(self.manager, "current", "proxy"))
        menu_row.add_widget(id_btn)
        menu_row.add_widget(vpn_btn)
        root.add_widget(menu_row)

        root.add_widget(BoxLayout())
        self.add_widget(root)

    def _sync_status_text_size(self, instance, value):
        instance.text_size = (value[0], None)

    def on_open_url(self, *_):
        raw = (self.url_input.text or "").strip()
        if not raw:
            self.status_label.text = "Please enter a URL."
            return
        if " " in raw or "." not in raw:
            target = f"https://duckduckgo.com/?q={quote(raw)}"
        else:
            target = raw
        self.status_label.text = open_external_url(target)


class IdentityScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        root.add_widget(Label(text="Test Identity Generator", font_size="20sp", size_hint_y=None, height=38))

        self.output_box = TextInput(
            text="",
            readonly=True,
            size_hint_y=None,
            height=190,
        )
        root.add_widget(self.output_box)

        btn_row1 = BoxLayout(size_hint_y=None, height=46, spacing=8)
        gen_btn = Button(text="Generate")
        gen_btn.bind(on_release=self.generate_identity)
        save_btn = Button(text="Save Credentials")
        save_btn.bind(on_release=self.save_credentials)
        btn_row1.add_widget(gen_btn)
        btn_row1.add_widget(save_btn)
        root.add_widget(btn_row1)

        back_btn = Button(text="Back to Browser", size_hint_y=None, height=46)
        back_btn.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        root.add_widget(back_btn)

        root.add_widget(BoxLayout())
        self.add_widget(root)
        self.generate_identity()

    def generate_identity(self, *_):
        full_name = fake.name()
        username = fake.user_name()
        email = fake.email()
        password = fake.password(length=12)
        phone = fake.phone_number()
        address = fake.address().replace("\n", ", ")
        self.output_box.text = (
            f"Name: {full_name}\n"
            f"Username: {username}\n"
            f"Email: {email}\n"
            f"Password: {password}\n"
            f"Phone: {phone}\n"
            f"Address: {address}"
        )

    def save_credentials(self, *_):
        path = _storage_path("apex_credentials.txt")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(self.output_box.text + "\n" + ("-" * 32) + "\n")
        _show_popup("Saved", f"Saved to:\n{path}")


class ProxyConfigScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        root.add_widget(Label(text="Proxy / VPN Profile", font_size="20sp", size_hint_y=None, height=38))

        self.host_input = TextInput(hint_text="Proxy Host (e.g. 127.0.0.1)", multiline=False, size_hint_y=None, height=44)
        self.port_input = TextInput(hint_text="Proxy Port (e.g. 8080)", multiline=False, size_hint_y=None, height=44)
        self.proto_input = TextInput(text="HTTP", hint_text="Protocol (HTTP / SOCKS5)", multiline=False, size_hint_y=None, height=44)

        root.add_widget(self.host_input)
        root.add_widget(self.port_input)
        root.add_widget(self.proto_input)

        save_btn = Button(text="Save Profile", size_hint_y=None, height=46)
        save_btn.bind(on_release=self.save_profile)
        root.add_widget(save_btn)

        back_btn = Button(text="Back to Browser", size_hint_y=None, height=46)
        back_btn.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        root.add_widget(back_btn)

        root.add_widget(BoxLayout())
        self.add_widget(root)

    def save_profile(self, *_):
        host = (self.host_input.text or "").strip()
        port = (self.port_input.text or "").strip()
        proto = (self.proto_input.text or "HTTP").strip()
        path = _storage_path("apex_proxy_profile.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f"protocol={proto}\nhost={host}\nport={port}\n")
        _show_popup("Profile Saved", f"Saved proxy profile to:\n{path}")


class ApexCreatorBrowserApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(BrowserHomeScreen(name="home"))
        sm.add_widget(IdentityScreen(name="identity"))
        sm.add_widget(ProxyConfigScreen(name="proxy"))
        return sm


if __name__ == "__main__":
    ApexCreatorBrowserApp().run()
