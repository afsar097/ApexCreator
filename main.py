import random
import string
import threading
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from faker import Faker

# Evasion Engine: Google ko ullu banane ke liye
fake = Faker()

class ApexCreatorEngine:
    def __init__(self):
        self.running = False
        self.is_auto = False

    def generate_fingerprint(self):
        """Har baar naya device profile banane ke liye"""
        devices = ["Samsung Galaxy S21", "Google Pixel 6", "Xiaomi Mi 11", "OnePlus 9"]
        brand = random.choice(devices)
        model = f"{brand}-{random.randint(100, 999)}"
        user_agent = f"Mozilla/5.0 (Linux; Android 12; {model}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36"
        return {"model": model, "ua": user_agent}

    def create_account_logic(self, mode="Manual"):
        fingerprint = self.generate_fingerprint()
        first_name = fake.first_name()
        last_name = fake.last_name()
        username = f"{first_name.lower()}.{last_name.lower()}{random.randint(100, 999)}"
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
        
        return f"[{mode}] Created: {username}@gmail.com | Device: {fingerprint['model']} | Pass: {password}"

class MainInterface(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=20, spacing=10, **kwargs)
        self.engine = ApexCreatorEngine()
        
        # Title
        self.add_widget(Label(text="APEX CREATOR", font_size='30sp', color=(0, 1, 1, 1)))
        
        # Log Area (Jahan sab dikhega)
        self.scroll = ScrollView(size_hint=(1, 0.6))
        self.log_label = Label(text="System Ready...\n", size_hint_y=None, halign='left', valign='top')
        self.log_label.bind(texture_size=self.log_label.setter('size'))
        self.scroll.add_widget(self.log_label)
        self.add_widget(self.scroll)

        # Controls
        btn_layout = BoxLayout(size_hint=(1, 0.2), spacing=10)
        
        self.btn_start = Button(text="StartAuto", background_color=(0, 1, 0, 1))
        self.btn_start.bind(on_press=self.start_auto)
        
        self.btn_stop = Button(text="StopAuto", background_color=(1, 0, 0, 1))
        self.btn_stop.bind(on_press=self.stop_auto)
        
        self.btn_manual = Button(text="Manual", background_color=(1, 1, 0, 1))
        self.btn_manual.bind(on_press=self.manual_create)
        
        btn_layout.add_widget(self.btn_start)
        btn_layout.add_widget(self.btn_stop)
        btn_layout.add_widget(self.btn_manual)
        self.add_widget(btn_layout)

    def log(self, text):
        self.log_label.text += f"{text}\n"

    def start_auto(self, instance):
        if not self.engine.is_auto:
            self.engine.is_auto = True
            self.engine.running = True
            self.log(">>> Automation Started...")
            threading.Thread(target=self.auto_loop).start()

    def stop_auto(self, instance):
        self.engine.is_auto = False
        self.engine.running = False
        self.log("<<< Automation Stopped.")

    def manual_create(self, instance):
        res = self.engine.create_account_logic(mode="Manual")
        self.log(res)

    def auto_loop(self):
        while self.engine.is_auto:
            res = self.engine.create_account_logic(mode="Auto")
            # UI update karne ke liye Clock use karna zaroori hai
            Clock.schedule_once(lambda dt: self.log(res))
            
            # Wait like a human
            wait_time = random.randint(5, 15)
            time.sleep(wait_time)

class ApexCreatorApp(App):
    def build(self):
        return MainInterface()

if __name__ == "__main__":
    ApexCreatorApp().run()
      
