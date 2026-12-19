import json, threading, webbrowser, urllib.request, urllib.parse
from kivy.app import App
from kivy.clock import mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

API = "https://api.modrinth.com/v2"
VERSIONS = ["1.21.4", "1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.18.2", "1.16.5"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "AkiraMobile/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

def search(query, mc_ver):
    facets = json.dumps([["project_type:mod"], ["categories:fabric"], [f"versions:{mc_ver}"]])
    q = urllib.parse.urlencode({"query": query, "facets": facets, "limit": 20})
    return get(f"{API}/search?{q}")["hits"]

class Root(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kw)
        self.add_widget(Label(text="AKIRA  /  Fabric Mod Arama", size_hint_y=None, height=40, bold=True))
        row = BoxLayout(size_hint_y=None, height=48, spacing=6)
        self.ver = Spinner(text="1.20.1", values=VERSIONS, size_hint_x=.35)
        self.q = TextInput(hint_text="Mod ara (örn. sodium)", multiline=False)
        self.q.bind(on_text_validate=lambda *_: self.run())
        go = Button(text="Ara", size_hint_x=.25, on_release=lambda *_: self.run())
        for w in (self.ver, self.q, go): row.add_widget(w)
        self.add_widget(row)
        self.status = Label(text="Sürümü seç, mod adını yaz.", size_hint_y=None, height=30)
        self.add_widget(self.status)
        self.list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        self.list.bind(minimum_height=self.list.setter("height"))
        sv = ScrollView(); sv.add_widget(self.list); self.add_widget(sv)

    def run(self):
        self.status.text = "Aranıyor…"
        threading.Thread(target=self._work, args=(self.q.text.strip(), self.ver.text), daemon=True).start()

    def _work(self, q, v):
        try: self.show(search(q, v), v, None)
        except Exception as e: self.show([], v, str(e))

    @mainthread
    def show(self, hits, v, err):
        self.list.clear_widgets()
        if err: self.status.text = "Hata: " + err; return
        self.status.text = f"{len(hits)} sonuç  •  Minecraft {v}"
        for h in hits:
            b = Button(text=f"{h['title']}\n{h['description'][:60]}", size_hint_y=None, height=80, halign="center")
            b.bind(on_release=lambda _b, s=h["slug"]: webbrowser.open(f"https://modrinth.com/mod/{s}"))
            self.list.add_widget(b)

class AkiraApp(App):
    title = "Akira"
    def build(self): return Root()

if __name__ == "__main__":
    AkiraApp().run()
