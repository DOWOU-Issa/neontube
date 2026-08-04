import hashlib
import hmac
import json
import os
import secrets
import threading
from datetime import datetime
from pathlib import Path

import yt_dlp
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.lang import Builder
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.uix.screenmanager import Screen, ScreenManager


AUTH_ITERATIONS = 260_000


KV = """
ScreenManager:
    LoginScreen:
    MainScreen:

<NeonButton@Button>:
    background_normal: ""
    background_color: 0, 0.86, 1, 1
    color: 1, 1, 1, 1
    bold: True
    size_hint_y: None
    height: "48dp"

<GhostButton@Button>:
    background_normal: ""
    background_color: 0.07, 0.1, 0.2, 1
    color: 0.9, 0.96, 1, 1
    size_hint_y: None
    height: "44dp"

<LoginScreen>:
    name: "login"
    canvas.before:
        Color:
            rgba: 0.03, 0.04, 0.08, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        orientation: "vertical"
        padding: "28dp"
        spacing: "18dp"
        Label:
            text: "NeonTube"
            font_size: "34sp"
            bold: True
            size_hint_y: None
            height: "70dp"
        Label:
            text: root.message
            color: 0.58, 0.65, 0.78, 1
            halign: "center"
            text_size: self.width, None
            size_hint_y: None
            height: "58dp"
        TextInput:
            id: password
            hint_text: "Mot de passe"
            password: True
            multiline: False
            size_hint_y: None
            height: "52dp"
        TextInput:
            id: confirm
            hint_text: "Confirmer"
            password: True
            multiline: False
            opacity: 1 if root.setup_mode else 0
            disabled: not root.setup_mode
            size_hint_y: None
            height: "52dp" if root.setup_mode else 0
        NeonButton:
            text: "Creer l'acces" if root.setup_mode else "Se connecter"
            on_release: root.submit(password.text, confirm.text)
        Widget:

<MainScreen>:
    name: "main"
    canvas.before:
        Color:
            rgba: 0.03, 0.04, 0.08, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        orientation: "vertical"
        padding: "18dp"
        spacing: "14dp"
        BoxLayout:
            size_hint_y: None
            height: "54dp"
            Label:
                text: "NeonTube"
                bold: True
                font_size: "24sp"
                halign: "left"
                text_size: self.size
            GhostButton:
                text: "Lock"
                size_hint_x: None
                width: "82dp"
                on_release: root.lock()
        TextInput:
            id: url
            hint_text: "Lien YouTube"
            multiline: False
            size_hint_y: None
            height: "54dp"
        Spinner:
            id: quality
            text: "Meilleure qualite"
            values: ["Meilleure qualite", "HD 720p", "Mobile 480p"]
            size_hint_y: None
            height: "48dp"
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: "10dp"
            GhostButton:
                text: "Coller"
                on_release: url.text = Clipboard.paste()
            NeonButton:
                text: "Telecharger"
                on_release: root.download(url.text, quality.text)
        ProgressBar:
            max: 100
            value: root.progress
            size_hint_y: None
            height: "8dp"
        Label:
            text: root.status
            color: 0.58, 0.65, 0.78, 1
            size_hint_y: None
            height: "34dp"
        Label:
            text: "Galerie"
            bold: True
            font_size: "18sp"
            size_hint_y: None
            height: "36dp"
            halign: "left"
            text_size: self.size
        RecycleView:
            viewclass: "Label"
            data: root.gallery
            RecycleBoxLayout:
                default_size: None, dp(54)
                default_size_hint: 1, None
                size_hint_y: None
                height: self.minimum_height
                orientation: "vertical"
"""


def read_json(path: Path, fallback):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback
    return fallback


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def hash_password(password: str, salt_hex: str | None = None) -> dict:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(32)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, AUTH_ITERATIONS)
    return {"salt": salt.hex(), "hash": digest.hex(), "iterations": AUTH_ITERATIONS}


def verify_password(password: str, security: dict) -> bool:
    try:
        expected = security["password_hash"]
        candidate = hash_password(password, expected["salt"])
        return hmac.compare_digest(candidate["hash"], expected["hash"])
    except Exception:
        return False


class LoginScreen(Screen):
    message = StringProperty("")
    setup_mode = False

    def on_pre_enter(self):
        app = App.get_running_app()
        self.setup_mode = not app.security_path.exists()
        self.message = "Creez un mot de passe local." if self.setup_mode else "Connexion requise."

    def submit(self, password, confirm):
        app = App.get_running_app()
        if self.setup_mode:
            if len(password) < 6:
                self.message = "6 caracteres minimum."
                return
            if password != confirm:
                self.message = "Confirmation incorrecte."
                return
            write_json(app.security_path, {"password_hash": hash_password(password)})
            self.manager.current = "main"
            return
        if verify_password(password, read_json(app.security_path, {})):
            self.manager.current = "main"
        else:
            self.message = "Mot de passe incorrect."


class MainScreen(Screen):
    progress = NumericProperty(0)
    status = StringProperty("")
    gallery = ListProperty([])

    def on_pre_enter(self):
        self.load_gallery()

    def lock(self):
        self.manager.current = "login"

    def load_gallery(self):
        app = App.get_running_app()
        videos = read_json(app.history_path, [])
        self.gallery = [{"text": item.get("title", "Video"), "color": (0.92, 0.96, 1, 1)} for item in videos]

    def download(self, url, quality):
        if not url.strip():
            self.status = "Lien manquant."
            return
        self.progress = 0
        self.status = "Telechargement..."
        threading.Thread(target=self._download_worker, args=(url.strip(), quality), daemon=True).start()

    def _download_worker(self, url, quality):
        app = App.get_running_app()
        formats = {
            "Meilleure qualite": "best[ext=mp4][vcodec!=none][acodec!=none]/best",
            "HD 720p": "best[height<=720][ext=mp4][vcodec!=none][acodec!=none]/best[height<=720]/best",
            "Mobile 480p": "best[height<=480][ext=mp4][vcodec!=none][acodec!=none]/best[height<=480]/best",
        }

        def hook(data):
            if data.get("status") == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                if total:
                    value = int(data.get("downloaded_bytes", 0) * 100 / total)
                    Clock.schedule_once(lambda _dt: setattr(self, "progress", value))

        try:
            app.download_dir.mkdir(parents=True, exist_ok=True)
            opts = {
                "outtmpl": str(app.download_dir / "%(title).120B [%(id)s].%(ext)s"),
                "format": formats.get(quality, formats["Meilleure qualite"]),
                "progress_hooks": [hook],
                "quiet": True,
                "no_warnings": True,
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                path = Path(ydl.prepare_filename(info))
            videos = read_json(app.history_path, [])
            videos.append({"title": info.get("title", path.stem), "path": str(path), "date": datetime.now().isoformat()})
            write_json(app.history_path, videos)
            Clock.schedule_once(lambda _dt: self._finish())
        except Exception as exc:
            Clock.schedule_once(lambda _dt: setattr(self, "status", str(exc)[:120]))

    def _finish(self):
        self.progress = 100
        self.status = "Termine."
        self.load_gallery()


class NeonTubeMobile(App):
    def build(self):
        self.root_dir = Path(self.user_data_dir)
        self.security_path = self.root_dir / "security.json"
        self.history_path = self.root_dir / "videos.json"
        self.download_dir = self.root_dir / "downloads"
        return Builder.load_string(KV)


if __name__ == "__main__":
    NeonTubeMobile().run()
