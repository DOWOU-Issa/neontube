import json
import hashlib
import hmac
import logging
import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from PyQt5.QtCore import QSettings, QThread, Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QPoint, QTimer, QMimeData
from PyQt5.QtGui import QColor, QFont, QIcon, QPixmap, QKeySequence
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QGraphicsOpacityEffect,
    QShortcut,
)


APP_NAME = "NeonTube"
APP_VERSION = "2.10.2"
ORG_NAME = "LocalApps"


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


ROOT_DIR = app_root()
DATA_DIR = ROOT_DIR / "app_data"
THUMB_DIR = DATA_DIR / "thumbnails"
ASSET_DIR = ROOT_DIR / "assets"
HISTORY_PATH = DATA_DIR / "videos.json"
PROFILE_PATH = DATA_DIR / "profile.json"
SECURITY_PATH = DATA_DIR / "security.json"
LEGACY_HISTORY_PATH = ROOT_DIR / "videos.json"
DEFAULT_DOWNLOAD_DIR = ROOT_DIR / "downloads"
LOGO_PNG_PATH = ASSET_DIR / "neontube_logo.png"
LOGO_ICO_PATH = ASSET_DIR / "neontube_logo.ico"
AUTH_ITERATIONS = 260_000


QUALITY_PRESETS = {
    "Ultra HD 4K": "bv*[height>=2160]+ba/bestvideo[height>=2160]+bestaudio/best",
    "Full HD 1080p": "bv*[height=1080]+ba/bestvideo[height=1080]+bestaudio/best[height=1080]/best",
    "HD 720p": "bv*[height=720]+ba/bestvideo[height=720]+bestaudio/best[height=720]/best",
    "HD 480p": "bv*[height=480]+ba/bestvideo[height=480]+bestaudio/best[height=480]/best",
    "Mobile 360p": "bv*[height<=360]+ba/best[height<=360]/best",
    "Audio MP3 Haute": "bestaudio/best",
}

SUBTITLE_LANGUAGES = {
    "Français": "fr",
    "Anglais": "en",
    "Espagnol": "es",
    "Allemand": "de",
    "Italien": "it",
    "Portugais": "pt",
    "Japonais": "ja",
    "Coréen": "ko",
    "Chinois": "zh",
    "Russe": "ru",
    "Arabe": "ar",
    "Aucun": None
}

OUTPUT_FORMATS = {
    "MP4 (Original)": "mp4",
    "AVI": "avi",
    "MKV": "mkv",
    "WebM": "webm",
    "MOV": "mov",
    "WMV": "wmv"
}

NO_FFMPEG_QUALITY_PRESETS = {
    "Ultra HD 4K": "best[height>=2160][ext=mp4][vcodec!=none][acodec!=none]/best[height>=2160][vcodec!=none][acodec!=none]/best",
    "Full HD 1080p": "best[height=1080][ext=mp4][vcodec!=none][acodec!=none]/best[height=1080][vcodec!=none][acodec!=none]/best",
    "HD 720p": "best[height=720][ext=mp4][vcodec!=none][acodec!=none]/best[height=720][vcodec!=none][acodec!=none]/best",
    "HD 480p": "best[height=480][ext=mp4][vcodec!=none][acodec!=none]/best[height=480][vcodec!=none][acodec!=none]/best",
    "Mobile 360p": "best[height<=360][ext=mp4][vcodec!=none][acodec!=none]/best[height<=360][vcodec!=none][acodec!=none]/best",
    "Audio MP3 Haute": "bestaudio/best",
}


def ensure_dirs() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    THUMB_DIR.mkdir(exist_ok=True)
    ASSET_DIR.mkdir(exist_ok=True)
    DEFAULT_DOWNLOAD_DIR.mkdir(exist_ok=True)

# Configuration du logging
def setup_logging():
    log_file = DATA_DIR / "neontube.log"
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# Système de sons pour micro-interactions
class SoundManager:
    """Gère les effets sonores de l'application"""
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        # Les sons seraient chargés depuis des fichiers dans une version complète
        
    def play_click(self):
        """Joue un son de clic"""
        if not self.enabled:
            return
        try:
            # Son de clic léger (beep système)
            import platform
            if platform.system() == "Windows":
                import winsound
                winsound.Beep(800, 50)  # Fréquence 800Hz, durée 50ms
        except Exception:
            pass
    
    def play_success(self):
        """Joue un son de succès"""
        if not self.enabled:
            return
        try:
            import platform
            if platform.system() == "Windows":
                import winsound
                winsound.Beep(1000, 100)  # Son plus aigu et plus long
        except Exception:
            pass
    
    def play_error(self):
        """Joue un son d'erreur"""
        if not self.enabled:
            return
        try:
            import platform
            if platform.system() == "Windows":
                import winsound
                winsound.Beep(400, 200)  # Son grave et long
        except Exception:
            pass
    
    def play_notification(self):
        """Joue un son de notification"""
        if not self.enabled:
            return
        try:
            import platform
            if platform.system() == "Windows":
                import winsound
                # Double beep pour notification
                winsound.Beep(900, 80)
                time.sleep(0.1)
                winsound.Beep(900, 80)
        except Exception:
            pass

sound_manager = SoundManager()

# Système de mises à jour automatiques
UPDATE_CHECK_URL = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
APP_UPDATE_URL = "https://api.github.com/repos/yourusername/YoutubeDownload/releases/latest"  # À personnaliser

def check_yt_dlp_update() -> dict:
    """Vérifie les mises à jour de yt-dlp"""
    try:
        logger.info("Vérification des mises à jour yt-dlp...")
        response = urllib.request.urlopen(UPDATE_CHECK_URL, timeout=10)
        data = json.loads(response.read().decode('utf-8'))
        latest_version = data.get('tag_name', '').replace('v', '')
        current_version = yt_dlp.version.__version__
        
        if latest_version > current_version:
            return {
                'update_available': True,
                'current_version': current_version,
                'latest_version': latest_version,
                'download_url': data.get('html_url', ''),
                'release_notes': data.get('body', '')[:500]
            }
        return {'update_available': False}
    except Exception as e:
        logger.warning(f"Impossible de vérifier les mises à jour yt-dlp: {e}")
        return {'update_available': False, 'error': str(e)}

class UpdateChecker(QThread):
    """Thread pour vérifier les mises à jour en arrière-plan"""
    update_available = pyqtSignal(dict)
    
    def run(self):
        result = check_yt_dlp_update()
        self.update_available.emit(result)


def read_json(path: Path, fallback):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback
    return fallback


def write_json(path: Path, payload) -> None:
    ensure_dirs()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def hash_password(password: str, salt_hex: str | None = None, iterations: int = AUTH_ITERATIONS) -> dict:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(32)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return {
        "algorithm": "pbkdf2_sha256",
        "iterations": iterations,
        "salt": salt.hex(),
        "hash": digest.hex(),
    }


def verify_password(password: str, security: dict) -> bool:
    try:
        expected = security["password_hash"]
        candidate = hash_password(password, expected["salt"], int(expected["iterations"]))
        return hmac.compare_digest(candidate["hash"], expected["hash"])
    except (KeyError, TypeError, ValueError):
        return False


def create_logo_assets() -> None:
    if LOGO_PNG_PATH.exists() and LOGO_ICO_PATH.exists():
        return

    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
    except Exception:
        return

    ensure_dirs()
    size = 512
    img = Image.new("RGBA", (size, size), (7, 9, 20, 0))
    draw = ImageDraw.Draw(img)

    for radius, alpha, color in (
        (230, 70, (0, 229, 255)),
        (190, 90, (124, 58, 237)),
        (150, 100, (255, 43, 214)),
    ):
        glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)
        glow_draw.ellipse(
            (size // 2 - radius, size // 2 - radius, size // 2 + radius, size // 2 + radius),
            fill=(*color, alpha),
        )
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))

    draw.rounded_rectangle((72, 72, 440, 440), radius=110, fill=(10, 15, 35, 245), outline=(0, 229, 255, 255), width=8)
    draw.polygon([(194, 160), (194, 352), (344, 256)], fill=(255, 255, 255, 255))
    draw.rounded_rectangle((112, 370, 400, 410), radius=20, fill=(255, 43, 214, 235))

    try:
        font = ImageFont.truetype("arialbd.ttf", 58)
    except Exception:
        font = ImageFont.load_default()
    text = "NT"
    bbox = draw.textbbox((0, 0), text, font=font)
    draw.text(((size - (bbox[2] - bbox[0])) / 2, 92), text, font=font, fill=(0, 229, 255, 255))

    img.save(LOGO_PNG_PATH)
    img.save(LOGO_ICO_PATH, sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])


class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.security = read_json(SECURITY_PATH, {})
        self.is_setup = not bool(self.security.get("password_hash"))
        self.setWindowTitle("Connexion securisee")
        self.setModal(True)
        self.setFixedWidth(430)
        if LOGO_ICO_PATH.exists():
            self.setWindowIcon(QIcon(str(LOGO_ICO_PATH)))
        self.setStyleSheet(
            """
            QDialog { background: #070914; color: #edf7ff; }
            QLabel { color: #edf7ff; font-family: Segoe UI; }
            QLabel#muted { color: #93a4c8; }
            QLineEdit {
                background: #090d1e;
                border: 1px solid #2c4476;
                border-radius: 12px;
                color: #f5fbff;
                padding: 10px 12px;
            }
            QLineEdit:focus { border: 1px solid #00e5ff; }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00e5ff, stop:0.5 #7c3aed, stop:1 #ff2bd6);
                border: 0;
                border-radius: 12px;
                color: #ffffff;
                padding: 11px 14px;
                font-weight: 800;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)
        if LOGO_PNG_PATH.exists():
            logo.setPixmap(QPixmap(str(LOGO_PNG_PATH)).scaled(84, 84, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo.setText("NT")
            logo.setFont(QFont("Segoe UI", 28, QFont.Bold))

        title = QLabel("Creer votre acces NeonTube" if self.is_setup else "Connexion NeonTube")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        hint = QLabel(
            "Definissez un mot de passe local. Il sera hache et ne quittera pas votre PC."
            if self.is_setup
            else "Entrez votre mot de passe local pour ouvrir l'application."
        )
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        hint.setAlignment(Qt.AlignCenter)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Mot de passe")
        self.password_input.returnPressed.connect(self.submit)

        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Confirmer le mot de passe")
        self.confirm_input.returnPressed.connect(self.submit)
        self.confirm_input.setVisible(self.is_setup)

        self.message = QLabel("")
        self.message.setObjectName("muted")
        self.message.setWordWrap(True)

        submit_btn = QPushButton("Creer l'acces" if self.is_setup else "Se connecter")
        submit_btn.clicked.connect(self.submit)

        layout.addWidget(logo)
        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addWidget(self.password_input)
        layout.addWidget(self.confirm_input)
        layout.addWidget(self.message)
        layout.addWidget(submit_btn)

    def submit(self):
        password = self.password_input.text()
        if self.is_setup:
            if len(password) < 6:
                self.message.setText("Utilisez au moins 6 caracteres.")
                return
            if password != self.confirm_input.text():
                self.message.setText("Les deux mots de passe ne correspondent pas.")
                return
            payload = {
                "password_hash": hash_password(password),
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "last_login": datetime.now().isoformat(timespec="seconds"),
            }
            write_json(SECURITY_PATH, payload)
            self.accept()
            return

        if verify_password(password, self.security):
            self.security["last_login"] = datetime.now().isoformat(timespec="seconds")
            write_json(SECURITY_PATH, self.security)
            self.accept()
        else:
            self.message.setText("Mot de passe incorrect.")
            self.password_input.selectAll()


class ChangePasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Changer le mot de passe")
        self.setFixedWidth(420)
        self.setStyleSheet(parent.styleSheet() if parent else "")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        title = QLabel("Securite du compte")
        title.setObjectName("sectionTitle")
        hint = QLabel("Le nouveau mot de passe sera stocke sous forme de hash PBKDF2 avec sel unique.")
        hint.setObjectName("muted")
        hint.setWordWrap(True)

        self.current_input = QLineEdit()
        self.current_input.setEchoMode(QLineEdit.Password)
        self.current_input.setPlaceholderText("Mot de passe actuel")
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.new_input.setPlaceholderText("Nouveau mot de passe")
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Confirmer le nouveau mot de passe")
        self.message = QLabel("")
        self.message.setObjectName("muted")

        save_btn = QPushButton("Mettre a jour")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self.submit)

        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addWidget(self.current_input)
        layout.addWidget(self.new_input)
        layout.addWidget(self.confirm_input)
        layout.addWidget(self.message)
        layout.addWidget(save_btn)

    def submit(self):
        security = read_json(SECURITY_PATH, {})
        if not verify_password(self.current_input.text(), security):
            self.message.setText("Mot de passe actuel incorrect.")
            return
        if len(self.new_input.text()) < 6:
            self.message.setText("Le nouveau mot de passe doit contenir au moins 6 caracteres.")
            return
        if self.new_input.text() != self.confirm_input.text():
            self.message.setText("La confirmation ne correspond pas.")
            return
        security["password_hash"] = hash_password(self.new_input.text())
        security["updated_at"] = datetime.now().isoformat(timespec="seconds")
        write_json(SECURITY_PATH, security)
        self.accept()


def human_size(size: int) -> str:
    if not size:
        return "Taille inconnue"
    units = ["o", "Ko", "Mo", "Go"]
    value = float(size)
    unit = 0
    while value >= 1024 and unit < len(units) - 1:
        value /= 1024
        unit += 1
    return f"{value:.1f} {units[unit]}"


def human_duration(seconds: int) -> str:
    if not seconds:
        return "Duree inconnue"
    minutes, sec = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{sec:02d}"
    return f"{minutes}:{sec:02d}"


def is_supported_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False
    host = parsed.netloc.lower()
    return any(name in host for name in ("youtube.com", "youtu.be", "music.youtube.com"))


def safe_datetime(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return datetime.fromtimestamp(0)


class DownloadThread(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, url: str, quality_label: str, download_dir: str, subtitle_lang: str = None, output_format: str = "mp4", playlist_enabled: bool = False, playlist_range: str = "Toute la playlist"):
        super().__init__()
        self.url = url
        self.quality_label = quality_label
        self.download_dir = Path(download_dir)
        self.subtitle_lang = subtitle_lang
        self.output_format = output_format
        self.playlist_enabled = playlist_enabled
        self.playlist_range = playlist_range

    def run(self):
        try:
            logger.info(f"Début du téléchargement: {self.url} - Qualité: {self.quality_label}")
            self.download_dir.mkdir(parents=True, exist_ok=True)
            ffmpeg_available = has_ffmpeg()
            
            # Validation des prérequis
            if self.quality_label == "Audio MP3 Haute" and not ffmpeg_available:
                error_msg = "FFmpeg est nécessaire pour convertir en MP3. Installez FFmpeg ou choisissez une qualité vidéo."
                logger.error(error_msg)
                raise RuntimeError(error_msg)
            
            # Validation de l'URL
            if not is_supported_url(self.url):
                error_msg = f"URL non supportée: {self.url}. Utilisez un lien YouTube valide (youtube.com, youtu.be, music.youtube.com)."
                logger.error(error_msg)
                raise ValueError(error_msg)

            format_map = QUALITY_PRESETS if ffmpeg_available else NO_FFMPEG_QUALITY_PRESETS
            ydl_opts = {
                "outtmpl": str(self.download_dir / "%(title).160B [%(id)s].%(ext)s"),
                "format": format_map.get(self.quality_label, format_map["Full HD 1080p"]),
                "noplaylist": not self.playlist_enabled,  # Désactiver si mode playlist
                "continuedl": True,
                "retries": 15,
                "fragment_retries": 15,
                "socket_timeout": 60,
                "nocheckcertificate": True,
                "progress_hooks": [self.progress_hook],
                "quiet": True,
                "no_warnings": True,
                # Options pour contourner la protection YouTube
                "extractor_args": {
                    "youtube": {
                        "player_client": ["android", "web"],
                        "player_skip": ["configs", "webpage", "js"],
                    }
                },
                # User-Agent pour éviter la détection de bot
                "http_headers": {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                },
                # Gestion améliorée des erreurs
                "ignoreerrors": True,
                "extract_flat": False,
            }
            
            # Configuration de la playlist
            if self.playlist_enabled:
                playlist_items = self.get_playlist_items_count(self.playlist_range)
                if playlist_items is not None:
                    ydl_opts["playlistend"] = playlist_items
                    logger.info(f"Mode playlist activé avec limite: {playlist_items} vidéos")
                else:
                    logger.info("Mode playlist activé pour toute la playlist")
            else:
                logger.info("Mode vidéo simple activé")
            
            # Ajouter les options de sous-titres si une langue est sélectionnée
            if self.subtitle_lang:
                ydl_opts["writesubtitles"] = True
                ydl_opts["subtitleslangs"] = [self.subtitle_lang]
                ydl_opts["subtitlesformat"] = "srt"
                ydl_opts["subtitles"] = [self.subtitle_lang]
                logger.info(f"Sous-titres demandés en: {self.subtitle_lang}")
            
            # Configuration du format de sortie
            if self.output_format and self.output_format != "mp4":
                ydl_opts["merge_output_format"] = self.output_format
                logger.info(f"Format de sortie demandé: {self.output_format}")

            if self.quality_label == "Audio MP3 Haute":
                ydl_opts.pop("merge_output_format", None)
                ydl_opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "320",  # Qualité maximale
                    }
                ]
            elif ffmpeg_available:
                ydl_opts["merge_output_format"] = "mp4"
                # Options FFmpeg pour meilleure qualité vidéo
                ydl_opts["postprocessors"] = [
                    {
                        "key": "FFmpegVideoConvertor",
                        "preferedformat": "mp4",
                    },
                    {
                        "key": "FFmpegFixupM4a",
                    }
                ]
            else:
                self.status.emit("FFmpeg absent: sélection d'un format vidéo avec audio intégré.")
                logger.warning("FFmpeg non détecté, utilisation de format vidéo avec audio intégré")

            self.status.emit("Analyse du lien...")
            logger.info("Configuration yt-dlp prête, début de l'extraction")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                
                # Vérification que l'info contient des données
                if not info:
                    error_msg = "Impossible d'obtenir les informations de la vidéo. Le lien peut être invalide ou privé."
                    logger.error(error_msg)
                    raise RuntimeError(error_msg)
                
                records = self.make_records(info, ydl)

            if not records:
                error_msg = "Aucun fichier n'a été créé par le téléchargement. Vérifiez votre connexion et réessayez."
                logger.error(error_msg)
                raise RuntimeError(error_msg)

            logger.info(f"Téléchargement terminé avec succès: {len(records)} fichier(s)")
            self.progress.emit(100)
            self.finished.emit(records)
            
        except ValueError as ve:
            error_msg = f"Erreur de validation: {str(ve)}"
            logger.error(error_msg)
            self.error.emit(error_msg)
        except RuntimeError as re:
            error_msg = f"Erreur de téléchargement: {str(re)}"
            logger.error(error_msg)
            self.error.emit(error_msg)
        except Exception as exc:
            error_msg = f"Erreur inattendue: {str(exc)}"
            logger.error(error_msg)
            self.error.emit(error_msg)

    def progress_hook(self, data):
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes", 0)
            if total:
                self.progress.emit(max(0, min(99, int(downloaded * 100 / total))))
            speed = data.get("_speed_str", "").strip()
            eta = data.get("_eta_str", "").strip()
            detail = "Telechargement en cours"
            if speed:
                detail += f" - {speed}"
            if eta:
                detail += f" - reste {eta}"
            self.status.emit(detail)
        elif status == "finished":
            self.status.emit("Finalisation du fichier...")

    def make_records(self, info, ydl) -> list:
        if not info:
            return []
        entries = info.get("entries") if isinstance(info, dict) else None
        if entries:
            return [record for entry in entries if entry for record in [self.make_record(entry, ydl)] if record]
        record = self.make_record(info, ydl)
        return [record] if record else []

    def make_record(self, info: dict, ydl) -> dict:
        file_path = self.resolve_file_path(info, ydl)
        if not file_path or not file_path.exists():
            return {}

        thumbnail_path = self.download_thumbnail(info)
        stat = file_path.stat()
        return {
            "id": info.get("id") or file_path.stem,
            "title": info.get("title") or file_path.stem,
            "path": str(file_path),
            "thumbnail": str(thumbnail_path) if thumbnail_path else "",
            "duration": int(info.get("duration") or 0),
            "date": datetime.now().isoformat(timespec="seconds"),
            "quality": self.quality_label,
            "size": stat.st_size,
            "url": info.get("webpage_url") or self.url,
            "uploader": info.get("uploader") or info.get("channel") or "Createur inconnu",
            "extension": file_path.suffix.lstrip(".").upper() or "FICHIER",
        }

    def resolve_file_path(self, info: dict, ydl) -> Path | None:
        requested = info.get("requested_downloads") or []
        for item in requested:
            for key in ("filepath", "filename"):
                value = item.get(key)
                if value and Path(value).exists():
                    return Path(value)

        prepared = Path(ydl.prepare_filename(info))
        candidates = [prepared]
        if self.quality_label == "Audio MP3":
            candidates.append(prepared.with_suffix(".mp3"))
        if prepared.suffix.lower() not in {".mp4", ".mkv", ".webm"}:
            candidates.append(prepared.with_suffix(".mp4"))
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return None

    def get_playlist_items_count(self, range_text: str) -> int | None:
        """Détermine le nombre d'éléments de playlist à télécharger"""
        range_map = {
            "Toute la playlist": None,
            "Dernières 10": 10,
            "Dernières 20": 20,
            "Premières 10": 10,
            "Premières 20": 20
        }
        return range_map.get(range_text)

    def download_thumbnail(self, info: dict) -> Path | None:
        url = info.get("thumbnail")
        video_id = info.get("id")
        if not url or not video_id:
            return None
        target = THUMB_DIR / f"{video_id}.jpg"
        try:
            urllib.request.urlretrieve(url, target)
            return target
        except Exception:
            return None


class NeonTube(QMainWindow):
    def __init__(self):
        super().__init__()
        ensure_dirs()
        self.settings = QSettings(ORG_NAME, APP_NAME)
        self.videos = self.load_videos()
        self.profile = self.load_profile()
        self.download_thread = None
        self.update_checker = None
        self.download_queue = []  # File d'attente des téléchargements
        self.is_downloading = False

        self.setWindowTitle(f"{APP_NAME} - YouTube Video Downloader")
        if LOGO_ICO_PATH.exists():
            self.setWindowIcon(QIcon(str(LOGO_ICO_PATH)))
        else:
            # Créer une icône par défaut si le fichier n'existe pas
            from PyQt5.QtGui import QPixmap, QPainter, QColor
            pixmap = QPixmap(64, 64)
            pixmap.fill(QColor("#0a0e1a"))
            painter = QPainter(pixmap)
            painter.setPen(QColor("#00e5ff"))
            painter.drawRect(5, 5, 54, 54)
            painter.end()
            self.setWindowIcon(QIcon(pixmap))
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        self.apply_neon_theme()
        self.init_ui()
        self.update_profile_header()
        self.update_gallery()
        self.statusBar().showMessage("Pret. Collez un lien YouTube pour commencer.", 6000)
        
        # Add fade-in animation to main window
        self.add_fade_in_animation()
        
        # Add button animations
        self.add_button_animations()
        
        # Setup drag & drop
        self.setup_drag_drop()
        
        # Setup keyboard shortcuts
        self.setup_shortcuts()
        
        # Check for updates
        self.check_for_updates()

    def apply_neon_theme(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #050810, stop:0.5 #070914, stop:1 #050810);
                color: #edf7ff;
            }
            QWidget {
                background: transparent;
                color: #edf7ff;
                font-family: 'Segoe UI', 'Roboto', sans-serif;
            }
            QLabel {
                color: #edf7ff;
            }
            QLabel#muted, QLabel#cardMeta, QLabel#hint {
                color: #7a8ba8;
            }
            QLabel#appTitle {
                color: #ffffff;
                font-size: 26px;
                font-weight: 900;
                letter-spacing: 1px;
            }
            QLabel#sectionTitle {
                color: #ffffff;
                font-size: 24px;
                font-weight: 800;
            }
            QLabel#neonMark {
                background: qradialgradient(cx:0.35, cy:0.3, radius:0.8,
                    stop:0 #ffffff, stop:0.15 #00f5ff, stop:0.5 #8b5cf6, stop:0.85 #ff2bd6, stop:1 #070914);
                color: #070914;
                border-radius: 18px;
                padding: 10px;
                font-size: 24px;
                font-weight: 900;
                border: 2px solid rgba(0, 229, 255, 0.6);
            }
            QFrame#card, QFrame#header, QFrame#sidebar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(15, 22, 45, 240), stop:1 rgba(10, 15, 30, 245));
                border: 1px solid rgba(36, 54, 95, 180);
                border-radius: 20px;
            }
            QFrame#card:hover, QFrame#header:hover {
                border: 1px solid rgba(0, 229, 255, 100);
            }
            QFrame#glowCard {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(17, 26, 52, 220), stop:0.5 rgba(11, 16, 35, 235), stop:1 rgba(24, 16, 47, 220));
                border: 2px solid #00e5ff;
                border-radius: 24px;
            }
            QLineEdit, QComboBox, QTextEdit {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0c1225, stop:1 #090d1e);
                border: 1px solid #2c4476;
                border-radius: 14px;
                color: #f5fbff;
                padding: 12px 16px;
                selection-background-color: #00e5ff;
                selection-color: #07101f;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 2px solid #00e5ff;
            }
            QLineEdit:hover, QComboBox:hover {
                border: 1px solid #4a6a9e;
            }
            QComboBox::drop-down {
                border: 0;
                width: 32px;
                background: transparent;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #00e5ff;
                width: 0;
                height: 0;
            }
            QComboBox QAbstractItemView {
                background: #0c1225;
                border: 1px solid #2c4476;
                border-radius: 8px;
                selection-background-color: rgba(0, 229, 255, 80);
                selection-color: #ffffff;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #161f38, stop:1 #101931);
                border: 1px solid #315184;
                border-radius: 14px;
                color: #f2fbff;
                padding: 12px 18px;
                font-weight: 700;
            }
            QPushButton:hover {
                border: 1px solid #00e5ff;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a2a4a, stop:1 #142342);
                color: #ffffff;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0f1830, stop:1 #0a1428);
            }
            QPushButton:disabled {
                background: #111525;
                border-color: #26314e;
                color: #6f7d9f;
            }
            QPushButton#primary {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00e5ff, stop:0.3 #00c4e0, stop:0.5 #7c3aed, stop:0.7 #9d4edd, stop:1 #ff2bd6);
                border: 0;
                color: #ffffff;
                font-size: 15px;
                font-weight: 800;
                padding: 14px 24px;
                text-transform: uppercase;
                letter-spacing: 1px;
                border-radius: 16px;
            }
            QPushButton#primary:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00f5ff, stop:0.3 #00d4f0, stop:0.5 #8c4bfd, stop:0.7 #ad5eed, stop:1 #ff3be6);
            }
            QPushButton#danger {
                border-color: #ff4d6d;
                color: #ffd7df;
            }
            QPushButton#danger:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a1a20, stop:1 #1f1218);
                border-color: #ff6b8a;
            }
            QPushButton#iconButton {
                font-size: 20px;
                padding: 10px 12px;
                min-width: 48px;
                max-width: 52px;
                border-radius: 50%;
            }
            QMenu {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0f1628, stop:1 #0b1023);
                border: 1px solid #315184;
                border-radius: 12px;
                color: #edf7ff;
                padding: 8px;
            }
            QMenu::item {
                padding: 10px 30px 10px 16px;
                border-radius: 8px;
                min-height: 24px;
            }
            QMenu::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0,229,255,60), stop:1 rgba(255,43,214,40));
                color: #ffffff;
            }
            QListWidget {
                background: transparent;
                border: 0;
                outline: 0;
                color: #dce8ff;
            }
            QListWidget::item {
                padding: 14px 16px;
                margin: 6px 10px;
                border-radius: 14px;
                font-weight: 600;
            }
            QListWidget::item:hover {
                background: rgba(0, 229, 255, 20);
                border: 1px solid rgba(0, 229, 255, 60);
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0,229,255,120), stop:1 rgba(255,43,214,90));
                color: #ffffff;
                border: 1px solid #00e5ff;
            }
            QProgressBar {
                height: 22px;
                border: 1px solid #2c4476;
                border-radius: 11px;
                color: #ffffff;
                text-align: center;
                background: #0a1021;
                font-weight: 700;
            }
            QProgressBar::chunk {
                border-radius: 11px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00e5ff, stop:0.4 #00c4e0, stop:0.5 #7c3aed, stop:0.6 #9d4edd, stop:1 #ff2bd6);
            }
            QScrollArea {
                border: 0;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #0a1021;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2c4476, stop:1 #315184);
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00e5ff, stop:1 #7c3aed);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
            QCheckBox {
                color: #dce8ff;
                spacing: 10px;
            }
            QCheckBox::indicator {
                width: 22px;
                height: 22px;
                border: 2px solid #2c4476;
                border-radius: 6px;
                background: #0a1021;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #00e5ff;
            }
            QCheckBox::indicator:checked {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00e5ff, stop:1 #7c3aed);
                border: 2px solid #00e5ff;
            }
            QStatusBar {
                background: #050810;
                color: #7a8ba8;
                border-top: 1px solid #1a2540;
            }
            """
        )

    def init_ui(self):
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(22, 22, 22, 16)
        root_layout.setSpacing(18)

        root_layout.addWidget(self.create_header())

        body = QHBoxLayout()
        body.setSpacing(14)
        body.addWidget(self.create_sidebar())

        self.stack = QStackedWidget()
        self.home_page = self.create_home_page()
        self.gallery_page = self.create_gallery_page()
        self.guide_page = self.create_guide_page()
        self.profile_page = self.create_profile_page()
        self.settings_page = self.create_settings_page()

        for page in (
            self.home_page,
            self.gallery_page,
            self.guide_page,
            self.profile_page,
            self.settings_page,
        ):
            self.stack.addWidget(page)
        body.addWidget(self.stack, 1)

        root_layout.addLayout(body, 1)
        self.setCentralWidget(root)

    def create_header(self) -> QWidget:
        header = QFrame()
        header.setObjectName("header")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(22, 14, 22, 14)
        layout.setSpacing(16)

        mark = QLabel("NT")
        mark.setObjectName("neonMark")
        mark.setFixedSize(52, 52)
        mark.setAlignment(Qt.AlignCenter)
        if LOGO_PNG_PATH.exists():
            mark.setText("")
            mark.setPixmap(QPixmap(str(LOGO_PNG_PATH)).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        title = QLabel(APP_NAME)
        title.setObjectName("appTitle")
        title_box.addWidget(title)

        self.header_profile = QLabel()
        self.header_profile.setObjectName("muted")
        self.header_profile.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        folder_btn = QPushButton("📁")
        folder_btn.setObjectName("iconButton")
        folder_btn.setToolTip("Ouvrir le dossier de téléchargement")
        folder_btn.clicked.connect(self.open_download_folder)
        lock_btn = QPushButton("🔒")
        lock_btn.setObjectName("iconButton")
        lock_btn.setToolTip("Verrouiller l'application")
        lock_btn.clicked.connect(self.lock_app)
        settings_btn = QPushButton("⚙️")
        settings_btn.setObjectName("iconButton")
        settings_btn.setToolTip("Paramètres")
        settings_btn.clicked.connect(lambda: self.go_to_page(4))

        layout.addWidget(mark)
        layout.addLayout(title_box, 1)
        layout.addWidget(self.header_profile)
        layout.addWidget(folder_btn)
        layout.addWidget(lock_btn)
        layout.addWidget(settings_btn)
        return header

    def create_sidebar(self) -> QWidget:
        frame = QFrame()
        frame.setObjectName("sidebar")
        frame.setFixedWidth(200)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 16, 10, 16)
        layout.setSpacing(8)

        nav_title = QLabel("NAVIGATION")
        nav_title.setObjectName("muted")
        nav_title.setContentsMargins(12, 0, 0, 0)
        nav_title.setStyleSheet("font-size: 11px; letter-spacing: 2px; font-weight: 700;")

        self.sidebar = QListWidget()
        self.sidebar.addItems([
            "🏠 Accueil",
            "🎬 Galerie", 
            "📖 Guide",
            "👤 Profil",
            "⚙️ Paramètres"
        ])
        self.sidebar.setCurrentRow(0)
        self.sidebar.currentRowChanged.connect(self.go_to_page)

        version = QLabel(f"v{APP_VERSION}")
        version.setObjectName("muted")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("font-size: 11px; letter-spacing: 1px;")

        layout.addWidget(nav_title)
        layout.addWidget(self.sidebar, 1)
        layout.addWidget(version)
        return frame

    def add_fade_in_animation(self):
        """Add fade-in animation when app starts"""
        self.setWindowOpacity(0.0)
        self.fade_anim = QPropertyAnimation(self, b"windowOpacity")
        self.fade_anim.setDuration(800)
        self.fade_anim.setStartValue(0.0)
        self.fade_anim.setEndValue(1.0)
        self.fade_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.fade_anim.start()

    def add_button_animations(self):
        """Add hover animations to buttons for better UX"""
        # This will be called recursively on all widgets
        def animate_button(btn):
            if isinstance(btn, QPushButton):
                # Create opacity effect
                opacity = QGraphicsOpacityEffect(btn)
                btn.setGraphicsEffect(opacity)
                opacity.setOpacity(0.9)
                
                # Connect hover events
                btn.installEventFilter(self)
        
        # Recursively find all buttons
        def find_buttons(widget):
            for child in widget.findChildren(QPushButton):
                animate_button(child)
        
        find_buttons(self)

    def eventFilter(self, obj, event):
        """Event filter for button animations"""
        if isinstance(obj, QPushButton) and obj.graphicsEffect():
            if event.type() == event.Enter:
                # Animate opacity to 1.0 on hover
                if obj.graphicsEffect():
                    anim = QPropertyAnimation(obj.graphicsEffect(), b"opacity")
                    anim.setDuration(150)
                    anim.setStartValue(0.9)
                    anim.setEndValue(1.0)
                    anim.setEasingCurve(QEasingCurve.OutCubic)
                    anim.start()
            elif event.type() == event.Leave:
                # Animate opacity back to 0.9 when leaving
                if obj.graphicsEffect():
                    anim = QPropertyAnimation(obj.graphicsEffect(), b"opacity")
                    anim.setDuration(150)
                    anim.setStartValue(1.0)
                    anim.setEndValue(0.9)
                    anim.setEasingCurve(QEasingCurve.OutCubic)
                    anim.start()
        return super().eventFilter(obj, event)

    def check_for_updates(self):
        """Vérifie les mises à jour en arrière-plan"""
        if self.settings.value("check_updates", True, type=bool):
            self.update_checker = UpdateChecker()
            self.update_checker.update_available.connect(self.on_update_available)
            self.update_checker.start()

    def on_update_available(self, result):
        """Gère les résultats de la vérification des mises à jour"""
        if result.get('update_available'):
            current = result.get('current_version', 'inconnue')
            latest = result.get('latest_version', 'inconnue')
            notes = result.get('release_notes', '')
            
            msg = QMessageBox()
            msg.setWindowTitle("Mise à jour disponible")
            msg.setText(f"Nouvelle version yt-dlp disponible!")
            msg.setInformativeText(f"Version actuelle: {current}\nNouvelle version: {latest}\n\n{notes}")
            msg.setStandardButtons(QMessageBox.Ok)
            msg.setIcon(QMessageBox.Information)
            msg.exec_()
            
            logger.info(f"Mise à jour yt-dlp disponible: {current} -> {latest}")
        elif result.get('error'):
            logger.warning(f"Erreur lors de la vérification des mises à jour: {result['error']}")

    def setup_drag_drop(self):
        """Configure le drag & drop pour les liens YouTube"""
        self.setAcceptDrops(True)
        
    def dragEnterEvent(self, event):
        """Gère l'entrée d'un drag & drop"""
        if event.mimeData().hasText() or event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dragMoveEvent(self, event):
        """Gère le mouvement pendant le drag & drop"""
        if event.mimeData().hasText() or event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dropEvent(self, event):
        """Gère le drop de fichiers/texte"""
        mime_data = event.mimeData()
        
        # Extraire le texte ou les URLs
        if mime_data.hasUrls():
            urls = [url.toString() for url in mime_data.urls()]
            text = urls[0] if urls else ""
        elif mime_data.hasText():
            text = mime_data.text()
        else:
            return
        
        # Nettoyer le texte et extraire les URLs YouTube
        if text:
            import re
            youtube_urls = re.findall(r'(https?://(?:www\.)?(?:youtube\.com|youtu\.be|music\.youtube\.com)\S+)', text)
            if youtube_urls:
                self.url_input.setText(youtube_urls[0])
                self.statusBar().showMessage("Lien YouTube détecté via drag & drop", 3000)
                logger.info(f"Lien ajouté via drag & drop: {youtube_urls[0]}")
            else:
                self.url_input.setText(text.strip())
                self.statusBar.showMessage("Texte collé via drag & drop", 3000)
                logger.info(f"Texte ajouté via drag & drop: {text.strip()}")
        
        event.acceptProposedAction()

    def setup_shortcuts(self):
        """Configure les raccourcis clavier"""
        # Ctrl+V : Coller
        paste_shortcut = QShortcut(QKeySequence("Ctrl+V"), self)
        paste_shortcut.activated.connect(self.paste_link)
        
        # Ctrl+L : Focus sur le champ URL
        url_focus_shortcut = QShortcut(QKeySequence("Ctrl+L"), self)
        url_focus_shortcut.activated.connect(lambda: self.url_input.setFocus())
        
        # Ctrl+D : Télécharger
        download_shortcut = QShortcut(QKeySequence("Ctrl+D"), self)
        download_shortcut.activated.connect(self.start_download)
        
        # Ctrl+Q : Ajouter à la file
        queue_shortcut = QShortcut(QKeySequence("Ctrl+Q"), self)
        queue_shortcut.activated.connect(self.add_to_queue)
        
        # Ctrl+G : Aller à la galerie
        gallery_shortcut = QShortcut(QKeySequence("Ctrl+G"), self)
        gallery_shortcut.activated.connect(lambda: self.go_to_page(1))
        
        # Ctrl+S : Paramètres
        settings_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
        settings_shortcut.activated.connect(lambda: self.go_to_page(4))
        
        # Escape : Verrouiller
        lock_shortcut = QShortcut(QKeySequence("Escape"), self)
        lock_shortcut.activated.connect(self.lock_app)
        
        logger.info("Raccourcis clavier configurés")

    def create_home_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 20, 18, 20)
        layout.setSpacing(24)

        hero = QFrame()
        hero.setObjectName("glowCard")
        hero.setMaximumWidth(1200)
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(40, 40, 40, 40)
        hero_layout.setSpacing(24)

        title = QLabel("Coller un lien")
        title.setObjectName("sectionTitle")

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=...")
        self.url_input.setMinimumHeight(52)
        self.url_input.setDragEnabled(True)  # Activer le drag & drop
        self.url_input.setAcceptDrops(True)
        
        # Qualité
        quality_label = QLabel("Qualité:")
        quality_label.setStyleSheet("color: #7a8ba8; font-size: 14px; font-weight: 600;")
        quality_label.setFixedWidth(70)
        self.home_quality = QComboBox()
        self.home_quality.addItems(list(QUALITY_PRESETS.keys()))
        self.home_quality.setCurrentText(self.default_quality())
        self.home_quality.setMinimumHeight(45)
        self.home_quality.setMinimumWidth(180)
        
        # Sous-titres
        subtitle_label = QLabel("Sous-titres:")
        subtitle_label.setStyleSheet("color: #7a8ba8; font-size: 14px; font-weight: 600;")
        subtitle_label.setFixedWidth(80)
        self.subtitle_lang = QComboBox()
        self.subtitle_lang.addItems(list(SUBTITLE_LANGUAGES.keys()))
        self.subtitle_lang.setCurrentText("Français")
        self.subtitle_lang.setMinimumHeight(45)
        self.subtitle_lang.setMinimumWidth(150)
        
        # Format
        format_label = QLabel("Format:")
        format_label.setStyleSheet("color: #7a8ba8; font-size: 14px; font-weight: 600;")
        format_label.setFixedWidth(60)
        self.output_format = QComboBox()
        self.output_format.addItems(list(OUTPUT_FORMATS.keys()))
        self.output_format.setCurrentText("MP4 (Original)")
        self.output_format.setMinimumHeight(45)
        self.output_format.setMinimumWidth(140)
        
        # Playlist
        self.playlist_mode = QCheckBox("Mode Playlist")
        self.playlist_mode.setToolTip("Télécharger toute la playlist si le lien est une playlist")
        self.playlist_mode.setStyleSheet("color: #7a8ba8; font-size: 14px; font-weight: 600; spacing: 8px;")
        self.playlist_range = QComboBox()
        self.playlist_range.addItems(["Toute la playlist", "Dernières 10", "Dernières 20", "Premières 10", "Premières 20"])
        self.playlist_range.setEnabled(False)
        self.playlist_range.setMinimumHeight(45)
        self.playlist_range.setMinimumWidth(160)
        self.playlist_mode.stateChanged.connect(lambda state: self.playlist_range.setEnabled(state == Qt.Checked))

        paste_btn = QPushButton("📋 Coller")
        paste_btn.setMinimumHeight(45)
        paste_btn.setMinimumWidth(100)
        paste_btn.clicked.connect(self.paste_link)
        self.download_btn = QPushButton("⬇️ Télécharger")
        self.download_btn.setObjectName("primary")
        self.download_btn.setMinimumHeight(45)
        self.download_btn.setMinimumWidth(140)
        self.download_btn.clicked.connect(self.start_download)
        self.queue_btn = QPushButton("📥 File")
        self.queue_btn.setMinimumHeight(45)
        self.queue_btn.setMinimumWidth(90)
        self.queue_btn.clicked.connect(self.add_to_queue)
        self.queue_info = QLabel("File: 0")
        self.queue_info.setObjectName("muted")
        self.queue_info.setStyleSheet("background: rgba(0, 229, 255, 15); padding: 10px 18px; border-radius: 12px; border: 1px solid rgba(0, 229, 255, 30); color: #00e5ff; font-size: 14px; font-weight: 600;")

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)

        self.download_status = QLabel("")
        self.download_status.setObjectName("muted")

        hero_layout.addWidget(title)
        hero_layout.addWidget(self.url_input)
        
        # Première rangée de contrôles principaux
        main_controls = QHBoxLayout()
        main_controls.setSpacing(18)
        main_controls.addWidget(quality_label)
        main_controls.addWidget(self.home_quality)
        main_controls.addWidget(subtitle_label)
        main_controls.addWidget(self.subtitle_lang)
        main_controls.addWidget(format_label)
        main_controls.addWidget(self.output_format)
        main_controls.addStretch()
        
        # Deuxième rangée pour playlist et actions
        action_controls = QHBoxLayout()
        action_controls.setSpacing(18)
        action_controls.addWidget(self.playlist_mode)
        action_controls.addWidget(self.playlist_range)
        action_controls.addStretch()
        action_controls.addWidget(paste_btn)
        action_controls.addWidget(self.download_btn)
        action_controls.addWidget(self.queue_btn)
        action_controls.addWidget(self.queue_info)
        
        hero_layout.addLayout(main_controls)
        hero_layout.addLayout(action_controls)
        hero_layout.addWidget(self.progress_bar)
        hero_layout.addWidget(self.download_status)

        layout.addStretch(1)
        layout.addWidget(hero, alignment=Qt.AlignHCenter)
        layout.addStretch(2)
        return page

    def create_stat_card(self, label: str, value: str) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        title = QLabel(label)
        title.setObjectName("muted")
        content = QLabel(value)
        content.setWordWrap(True)
        content.setFont(QFont("Segoe UI", 11, QFont.Bold))
        layout.addWidget(title)
        layout.addWidget(content)
        return card

    def create_quick_guide(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        title = QLabel("Guide rapide")
        title.setObjectName("sectionTitle")
        title.setStyleSheet("font-size: 18px;")
        body = QLabel(
            "1. Copiez un lien YouTube.\n"
            "2. Collez-le dans le champ principal.\n"
            "3. Choisissez la qualite ou MP3.\n"
            "4. La video apparait dans la Galerie avec ses actions: lire, enregistrer sous, ouvrir le dossier, copier le chemin ou supprimer."
        )
        body.setObjectName("hint")
        body.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(body)
        return card

    def create_gallery_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        top = QFrame()
        top.setObjectName("card")
        top.setStyleSheet("""
            QFrame#card {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(15, 22, 45, 245), stop:1 rgba(10, 15, 30, 250));
                border: 1px solid rgba(36, 54, 95, 200);
                border-radius: 20px;
            }
        """)
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(20, 16, 20, 16)
        top_layout.setSpacing(16)
        
        title_box = QHBoxLayout()
        title_box.setSpacing(12)
        title_icon = QLabel("🎬")
        title_icon.setStyleSheet("font-size: 28px;")
        title = QLabel("Galerie")
        title.setObjectName("sectionTitle")
        title.setStyleSheet("font-size: 22px;")
        title_box.addWidget(title_icon)
        title_box.addWidget(title)
        
        self.gallery_count = QLabel()
        self.gallery_count.setObjectName("muted")
        self.gallery_count.setStyleSheet("font-size: 13px; background: rgba(0, 229, 255, 15); padding: 6px 12px; border-radius: 12px; border: 1px solid rgba(0, 229, 255, 30);")
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Rechercher...")
        self.search_input.textChanged.connect(self.update_gallery)
        self.search_input.setFixedWidth(200)
        
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["📅 Plus récents", "📅 Plus anciens", "🔤 Titre A-Z", "📏 Taille"])
        self.sort_combo.currentTextChanged.connect(self.update_gallery)
        self.sort_combo.setFixedWidth(160)
        
        top_layout.addLayout(title_box)
        top_layout.addWidget(self.gallery_count)
        top_layout.addStretch()
        top_layout.addWidget(self.search_input)
        top_layout.addWidget(self.sort_combo)

        self.gallery_scroll = QScrollArea()
        self.gallery_scroll.setWidgetResizable(True)
        self.gallery_container = QWidget()
        self.gallery_layout = QGridLayout(self.gallery_container)
        self.gallery_layout.setContentsMargins(0, 0, 0, 24)
        self.gallery_layout.setHorizontalSpacing(20)
        self.gallery_layout.setVerticalSpacing(20)
        self.gallery_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.gallery_scroll.setWidget(self.gallery_container)

        layout.addWidget(top)
        layout.addWidget(self.gallery_scroll, 1)
        return page

    def create_guide_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 26, 28, 26)
        card_layout.setSpacing(14)
        title = QLabel("Guide integre")
        title.setObjectName("sectionTitle")
        guide = QTextEdit()
        guide.setReadOnly(True)
        guide.setText(
            "Accueil\n"
            "Collez un lien, choisissez la qualite, telechargez.\n\n"
            "Galerie\n"
            "Lire, sauver sur le PC, ouvrir le dossier, copier le chemin ou supprimer.\n\n"
            "Securite\n"
            "Mot de passe local hache PBKDF2. Le bouton Lock verrouille l'application.\n\n"
            "FFmpeg\n"
            "Sans FFmpeg, la video utilise un format avec audio integre. Le MP3 demande FFmpeg."
        )
        card_layout.addWidget(title)
        card_layout.addWidget(guide, 1)
        layout.addWidget(card, 1)
        return page

    def create_profile_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(30, 28, 30, 28)
        card_layout.setSpacing(14)
        title = QLabel("Compte utilisateur")
        title.setObjectName("sectionTitle")

        avatar_row = QHBoxLayout()
        self.avatar_preview = QLabel()
        self.avatar_preview.setFixedSize(92, 92)
        self.avatar_preview.setAlignment(Qt.AlignCenter)
        self.avatar_preview.setStyleSheet(
            "border: 1px solid #00e5ff; border-radius: 46px; background: #0a1021; font-size: 28px; font-weight: 900;"
        )
        avatar_controls = QVBoxLayout()
        avatar_btn = QPushButton("Choisir un avatar")
        avatar_btn.clicked.connect(self.choose_avatar)
        self.avatar_path_label = QLabel()
        self.avatar_path_label.setObjectName("muted")
        self.avatar_path_label.setWordWrap(True)
        avatar_controls.addWidget(avatar_btn)
        avatar_controls.addStretch()
        avatar_row.addWidget(self.avatar_preview)
        avatar_row.addLayout(avatar_controls, 1)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nom")
        self.name_input.setText(self.profile.get("name", "Utilisateur Neon"))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.email_input.setText(self.profile.get("email", ""))
        save_btn = QPushButton("Enregistrer le profil")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self.save_profile_from_form)

        card_layout.addWidget(title)
        card_layout.addSpacing(10)
        card_layout.addLayout(avatar_row)
        card_layout.addWidget(QLabel("Nom"))
        card_layout.addWidget(self.name_input)
        card_layout.addWidget(QLabel("Email"))
        card_layout.addWidget(self.email_input)
        card_layout.addWidget(save_btn)
        card_layout.addStretch()

        layout.addWidget(card, 1)
        self.refresh_profile_form()
        return page

    def create_settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(30, 28, 30, 28)
        card_layout.setSpacing(14)
        title = QLabel("Parametres")
        title.setObjectName("sectionTitle")

        self.settings_quality = QComboBox()
        self.settings_quality.addItems(list(QUALITY_PRESETS.keys()))
        self.settings_quality.setCurrentText(self.default_quality())

        folder_row = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.folder_input.setText(self.download_dir())
        browse_btn = QPushButton("Parcourir")
        browse_btn.clicked.connect(self.choose_download_dir)
        folder_row.addWidget(self.folder_input, 1)
        folder_row.addWidget(browse_btn)

        self.auto_play_check = QCheckBox("Ouvrir apres telechargement")
        self.auto_play_check.setChecked(self.settings.value("auto_play", False, type=bool))
        self.notifications_check = QCheckBox("Notifications")
        self.notifications_check.setChecked(self.settings.value("notifications", True, type=bool))
        self.updates_check = QCheckBox("Verifier les mises a jour au demarrage")
        self.updates_check.setChecked(self.settings.value("check_updates", True, type=bool))

        save_btn = QPushButton("Enregistrer")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self.save_settings)
        password_btn = QPushButton("Mot de passe")
        password_btn.clicked.connect(self.change_password)
        clear_btn = QPushButton("Vider galerie")
        clear_btn.setObjectName("danger")
        clear_btn.clicked.connect(self.clear_history)

        card_layout.addWidget(title)
        card_layout.addWidget(QLabel("Qualite"))
        card_layout.addWidget(self.settings_quality)
        card_layout.addWidget(QLabel("Dossier"))
        card_layout.addLayout(folder_row)
        card_layout.addWidget(self.auto_play_check)
        card_layout.addWidget(self.notifications_check)
        card_layout.addWidget(self.updates_check)
        card_layout.addSpacing(10)
        card_layout.addWidget(save_btn)
        card_layout.addWidget(password_btn)
        card_layout.addWidget(clear_btn)
        card_layout.addStretch()
        layout.addWidget(card, 1)
        return page

    def go_to_page(self, index: int):
        self.stack.setCurrentIndex(index)
        if self.sidebar.currentRow() != index:
            self.sidebar.setCurrentRow(index)
        if index == 1:
            self.update_gallery()

    def lock_app(self):
        self.hide()
        dialog = LoginDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.show()
            self.statusBar().showMessage("Application deverrouillee.", 4000)
        else:
            self.close()

    def default_quality(self) -> str:
        value = self.settings.value("quality", "Meilleure qualite")
        return value if value in QUALITY_PRESETS else "Meilleure qualite"

    def download_dir(self) -> str:
        path = self.settings.value("download_dir", str(DEFAULT_DOWNLOAD_DIR))
        return str(Path(path))

    def load_profile(self) -> dict:
        profile = read_json(PROFILE_PATH, {})
        return {
            "name": profile.get("name", "Utilisateur Neon"),
            "email": profile.get("email", ""),
            "avatar": profile.get("avatar", ""),
        }

    def load_videos(self) -> list:
        videos = read_json(HISTORY_PATH, None)
        if videos is None:
            videos = read_json(LEGACY_HISTORY_PATH, [])
        normalized = []
        for item in videos if isinstance(videos, list) else []:
            if isinstance(item, dict) and item.get("path"):
                item.setdefault("size", Path(item["path"]).stat().st_size if Path(item["path"]).exists() else 0)
                item.setdefault("quality", "Importe")
                item.setdefault("uploader", "Createur inconnu")
                item.setdefault("extension", Path(item["path"]).suffix.lstrip(".").upper())
                item.setdefault("date", datetime.now().isoformat(timespec="seconds"))
                normalized.append(item)
        return normalized

    def save_videos(self):
        write_json(HISTORY_PATH, self.videos)

    def update_profile_header(self):
        name = self.profile.get("name", "Utilisateur")
        self.header_profile.setText(name)

    def refresh_profile_form(self):
        if not hasattr(self, "avatar_preview"):
            return
        avatar = self.profile.get("avatar", "")
        if avatar and Path(avatar).exists():
            pix = QPixmap(avatar).scaled(92, 92, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.avatar_preview.setPixmap(pix)
            self.avatar_path_label.setText(avatar)
        else:
            self.avatar_preview.setPixmap(QPixmap())
            initials = "".join(part[:1] for part in self.profile.get("name", "U").split()[:2]).upper() or "U"
            self.avatar_preview.setText(initials)
            self.avatar_path_label.setText("Aucun avatar choisi")

    def choose_avatar(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Choisir un avatar",
            str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)",
        )
        if path:
            self.profile["avatar"] = path
            self.refresh_profile_form()

    def save_profile_from_form(self):
        name = self.name_input.text().strip() or "Utilisateur Neon"
        self.profile = {
            "name": name,
            "email": self.email_input.text().strip(),
            "avatar": self.profile.get("avatar", ""),
        }
        write_json(PROFILE_PATH, self.profile)
        self.update_profile_header()
        self.refresh_profile_form()
        self.statusBar().showMessage("Profil enregistre.", 5000)

    def choose_download_dir(self):
        path = QFileDialog.getExistingDirectory(self, "Choisir le dossier de telechargement", self.folder_input.text())
        if path:
            self.folder_input.setText(path)

    def save_settings(self):
        target = Path(self.folder_input.text().strip() or DEFAULT_DOWNLOAD_DIR)
        try:
            target.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.warning(self, "Dossier invalide", f"Impossible d'utiliser ce dossier: {exc}")
            return
        self.settings.setValue("quality", self.settings_quality.currentText())
        self.settings.setValue("download_dir", str(target))
        self.settings.setValue("auto_play", self.auto_play_check.isChecked())
        self.settings.setValue("notifications", self.notifications_check.isChecked())
        self.settings.setValue("check_updates", self.updates_check.isChecked())
        self.home_quality.setCurrentText(self.settings_quality.currentText())
        sound_manager.play_success()
        self.statusBar().showMessage("Parametres enregistres.", 5000)

    def change_password(self):
        dialog = ChangePasswordDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.statusBar().showMessage("Mot de passe mis a jour.", 5000)

    def paste_link(self):
        text = QApplication.clipboard().text().strip()
        if text:
            self.url_input.setText(text)
            sound_manager.play_click()
            self.statusBar().showMessage("Lien collé depuis le presse-papiers.", 3000)

    def copy_link(self):
        QApplication.clipboard().setText(self.url_input.text().strip())
        sound_manager.play_click()
        self.statusBar().showMessage("Lien copie dans le presse-papiers.", 4000)

    def start_download(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Lien manquant", "Collez un lien YouTube avant de lancer le telechargement.")
            return
        if not is_supported_url(url):
            QMessageBox.warning(self, "Lien non reconnu", "Utilisez un lien YouTube valide en http ou https.")
            return

        quality = self.home_quality.currentText()
        subtitle_lang_name = self.subtitle_lang.currentText()
        subtitle_lang = SUBTITLE_LANGUAGES.get(subtitle_lang_name)
        output_format_name = self.output_format.currentText()
        output_format = OUTPUT_FORMATS.get(output_format_name)
        playlist_enabled = self.playlist_mode.isChecked()
        playlist_range = self.playlist_range.currentText()
        
        self.settings.setValue("quality", quality)
        self.settings.setValue("subtitle_lang", subtitle_lang_name)
        self.settings.setValue("output_format", output_format_name)
        self.settings.setValue("playlist_mode", playlist_enabled)
        self.settings.setValue("playlist_range", playlist_range)
        self.settings_quality.setCurrentText(quality)
        
        # Ajouter à la file et démarrer
        self.add_to_queue(url, quality, subtitle_lang, output_format, playlist_enabled, playlist_range)
        self.process_queue()

    def add_to_queue(self, url=None, quality=None, subtitle_lang=None, output_format=None, playlist_enabled=False, playlist_range="Toute la playlist"):
        """Ajoute un téléchargement à la file d'attente"""
        if url is None:
            url = self.url_input.text().strip()
            if not url:
                QMessageBox.warning(self, "Lien manquant", "Collez un lien YouTube avant d'ajouter à la file.")
                return
            if not is_supported_url(url):
                QMessageBox.warning(self, "Lien non reconnu", "Utilisez un lien YouTube valide.")
                return
            
            quality = self.home_quality.currentText()
            subtitle_lang_name = self.subtitle_lang.currentText()
            subtitle_lang = SUBTITLE_LANGUAGES.get(subtitle_lang_name)
            output_format_name = self.output_format.currentText()
            output_format = OUTPUT_FORMATS.get(output_format_name)
            playlist_enabled = self.playlist_mode.isChecked()
            playlist_range = self.playlist_range.currentText()
            self.url_input.clear()
        
        download_item = {
            'url': url,
            'quality': quality,
            'subtitle_lang': subtitle_lang,
            'output_format': output_format,
            'playlist_enabled': playlist_enabled,
            'playlist_range': playlist_range,
            'added_at': datetime.now().isoformat()
        }
        
        self.download_queue.append(download_item)
        self.update_queue_info()
        mode_text = "playlist" if playlist_enabled else "vidéo"
        self.statusBar().showMessage(f"Ajouté à la file: {len(self.download_queue)} {mode_text}(s) en attente.", 4000)
        logger.info(f"Ajouté à la file: {url} - {quality} - {output_format} - Playlist: {playlist_enabled}")

    def update_queue_info(self):
        """Met à jour l'affichage de la file d'attente"""
        self.queue_info.setText(f"File: {len(self.download_queue)}")

    def process_queue(self):
        """Traite la file d'attente des téléchargements"""
        if self.is_downloading or not self.download_queue:
            return
        
        self.is_downloading = True
        download_item = self.download_queue.pop(0)
        self.update_queue_info()
        
        self.set_download_state(True, f"Téléchargement {len(self.download_queue) + 1} restant(s)...")
        
        self.download_thread = DownloadThread(
            download_item['url'], 
            download_item['quality'], 
            self.download_dir(), 
            download_item['subtitle_lang'],
            download_item.get('output_format', 'mp4'),
            download_item.get('playlist_enabled', False),
            download_item.get('playlist_range', 'Toute la playlist')
        )
        self.download_thread.progress.connect(self.progress_bar.setValue)
        self.download_thread.status.connect(self.download_status.setText)
        self.download_thread.finished.connect(self.on_queue_download_finished)
        self.download_thread.error.connect(self.on_queue_download_error)
        self.download_thread.start()

    def on_queue_download_finished(self, records):
        """Gère la fin d'un téléchargement de la file"""
        self.download_finished(records)
        self.is_downloading = False
        
        if self.download_queue:
            # Continuer avec le téléchargement suivant
            QTimer.singleShot(1000, self.process_queue)
        else:
            self.statusBar().showMessage("File d'attente terminée.", 5000)

    def on_queue_download_error(self, error_msg):
        """Gère les erreurs de téléchargement de la file"""
        self.download_error(error_msg)
        self.is_downloading = False
        
        # Continuer avec le téléchargement suivant malgré l'erreur
        if self.download_queue:
            QTimer.singleShot(2000, self.process_queue)
        else:
            self.statusBar().showMessage("File d'attente terminée avec erreurs.", 5000)

    def set_download_state(self, active: bool, message: str):
        self.url_input.setEnabled(not active)
        self.home_quality.setEnabled(not active)
        self.subtitle_lang.setEnabled(not active)
        self.download_btn.setEnabled(not active)
        self.progress_bar.setVisible(active)
        if active:
            self.progress_bar.setValue(0)
        self.download_status.setText(message)

    def download_finished(self, records: list):
        self.set_download_state(False, f"{len(records)} fichier(s) ajoute(s) a la galerie.")
        if not self.download_queue:  # Ne vider que si pas d'autres téléchargements
            self.url_input.clear()
        known_paths = {item.get("path") for item in self.videos}
        for record in records:
            if record.get("path") not in known_paths:
                self.videos.append(record)
        self.save_videos()
        self.update_gallery()
        self.statusBar().showMessage("Telechargement termine avec succes.", 8000)
        sound_manager.play_success()

        if self.settings.value("auto_play", False, type=bool) and records:
            self.play_video(records[0]["path"])
        elif self.settings.value("notifications", True, type=bool) and not self.download_queue:
            QMessageBox.information(self, "Termine", "Telechargement termine. La video est disponible dans la galerie.")

    def download_error(self, message: str):
        self.set_download_state(False, "Echec du telechargement.")
        self.statusBar().showMessage("Telechargement impossible.", 8000)
        sound_manager.play_error()
        QMessageBox.critical(self, "Erreur", message)

    def filtered_videos(self) -> list:
        query = self.search_input.text().strip().lower() if hasattr(self, "search_input") else ""
        videos = [
            video
            for video in self.videos
            if not query
            or query in video.get("title", "").lower()
            or query in video.get("uploader", "").lower()
            or query in video.get("quality", "").lower()
        ]
        sort = self.sort_combo.currentText() if hasattr(self, "sort_combo") else "Plus recents"
        if sort == "Plus anciens":
            videos.sort(key=lambda item: safe_datetime(item.get("date")))
        elif sort == "Titre A-Z":
            videos.sort(key=lambda item: item.get("title", "").lower())
        elif sort == "Taille":
            videos.sort(key=lambda item: item.get("size", 0), reverse=True)
        else:
            videos.sort(key=lambda item: safe_datetime(item.get("date")), reverse=True)
        return videos

    def update_gallery(self):
        if not hasattr(self, "gallery_layout"):
            return
        while self.gallery_layout.count():
            item = self.gallery_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()

        videos = self.filtered_videos()
        total = len(self.videos)
        visible = len(videos)
        self.gallery_count.setText(f"{visible}/{total} video(s)")

        if not videos:
            self.gallery_layout.addWidget(self.empty_gallery_card(), 0, 0)
            return

        width = max(380, self.gallery_scroll.viewport().width() if hasattr(self, "gallery_scroll") else self.width() - 300)
        columns = max(1, min(3, width // 380))
        for index, video in enumerate(videos):
            row, col = divmod(index, columns)
            self.gallery_layout.addWidget(self.video_card(video), row, col)
        for col in range(columns):
            self.gallery_layout.setColumnStretch(col, 0)

    def empty_gallery_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet("""
            QFrame#card {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(15, 22, 45, 245), stop:1 rgba(10, 15, 30, 250));
                border: 1px solid rgba(36, 54, 95, 200);
                border-radius: 20px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(40, 60, 40, 60)
        
        icon = QLabel("🎬")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 64px;")
        
        title = QLabel("Galerie vide")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 28px; margin-top: 20px;")
        
        hint = QLabel("Vos vidéos apparaîtront ici après téléchargement.")
        hint.setObjectName("muted")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        hint.setStyleSheet("font-size: 14px; margin-top: 10px;")
        
        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(hint)
        return card

    def video_card(self, video: dict) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        card.setFixedSize(360, 380)
        card.setStyleSheet("""
            QFrame#card {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(15, 22, 45, 245), stop:1 rgba(10, 15, 30, 250));
                border: 1px solid rgba(36, 54, 95, 200);
                border-radius: 20px;
            }
            QFrame#card:hover {
                border: 1px solid rgba(0, 229, 255, 150);
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        thumb_container = QFrame()
        thumb_container.setFixedSize(324, 182)
        thumb_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a1021, stop:1 #080d1c);
                border: 2px solid rgba(36, 54, 95, 180);
                border-radius: 16px;
            }
        """)
        thumb_layout = QVBoxLayout(thumb_container)
        thumb_layout.setContentsMargins(0, 0, 0, 0)

        thumb = QLabel()
        thumb.setAlignment(Qt.AlignCenter)
        thumb_path = video.get("thumbnail", "")
        if thumb_path and Path(thumb_path).exists():
            pix = QPixmap(thumb_path).scaled(320, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            thumb.setPixmap(pix)
        else:
            thumb.setText(video.get("extension", "VIDEO"))
            thumb.setStyleSheet("font-size: 24px; font-weight: 900; color: #2c4476;")

        # Duration badge
        duration = human_duration(video.get("duration", 0))
        if duration != "Duree inconnue":
            duration_badge = QLabel(thumb_container)
            duration_badge.setText(duration)
            duration_badge.setStyleSheet("""
                QLabel {
                    background: rgba(0, 0, 0, 180);
                    color: #ffffff;
                    padding: 4px 8px;
                    border-radius: 6px;
                    font-size: 11px;
                    font-weight: 700;
                }
            """)
            duration_badge.move(8, 8)
            duration_badge.raise_()

        thumb_layout.addWidget(thumb)
        layout.addWidget(thumb_container)

        title = QLabel(video.get("title", "Video sans titre"))
        title.setWordWrap(True)
        title.setFixedHeight(52)
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")

        meta = QLabel(f"{video.get('quality', 'Qualite inconnue')} • {human_size(video.get('size', 0))}")
        meta.setObjectName("cardMeta")
        meta.setWordWrap(True)
        meta.setStyleSheet("color: #7a8ba8; font-size: 12px;")

        row1 = QHBoxLayout()
        row1.setSpacing(12)
        play_btn = QPushButton("▶️")
        play_btn.setObjectName("iconButton")
        play_btn.setToolTip("Lire la vidéo")
        play_btn.setFixedSize(48, 48)
        play_btn.clicked.connect(lambda _, path=video.get("path", ""): self.play_video(path))
        
        save_btn = QPushButton("💾")
        save_btn.setObjectName("iconButton")
        save_btn.setToolTip("Sauvegarder sous")
        save_btn.setFixedSize(48, 48)
        save_btn.clicked.connect(lambda _, item=video: self.save_video_as(item))
        
        audio_btn = QPushButton("🎵")
        audio_btn.setObjectName("iconButton")
        audio_btn.setToolTip("Extraire l'audio MP3")
        audio_btn.setFixedSize(48, 48)
        audio_btn.clicked.connect(lambda _, item=video: self.extract_audio(item))
        
        more_btn = QPushButton("⋯")
        more_btn.setObjectName("iconButton")
        more_btn.setToolTip("Plus d'options")
        more_btn.setFixedSize(48, 48)
        more_btn.clicked.connect(lambda _, btn=more_btn, item=video: self.show_video_menu(btn, item))
        
        row1.addWidget(play_btn)
        row1.addWidget(save_btn)
        row1.addWidget(audio_btn)
        row1.addStretch()
        row1.addWidget(more_btn)

        layout.addWidget(title)
        layout.addWidget(meta)
        layout.addLayout(row1)
        return card

    def show_video_menu(self, button: QPushButton, video: dict):
        menu = QMenu(self)
        open_action = menu.addAction("Ouvrir le dossier")
        copy_action = menu.addAction("Copier le chemin")
        menu.addSeparator()
        delete_action = menu.addAction("Supprimer")

        action = menu.exec_(button.mapToGlobal(button.rect().bottomLeft()))
        if action == open_action:
            self.reveal_file(video.get("path", ""))
        elif action == copy_action:
            self.copy_path(video.get("path", ""))
        elif action == delete_action:
            self.delete_video(video)

    def play_video(self, path: str):
        file_path = Path(path)
        if not file_path.exists():
            QMessageBox.warning(self, "Fichier introuvable", "Ce fichier n'existe plus a son emplacement.")
            return
        os.startfile(str(file_path))

    def reveal_file(self, path: str):
        file_path = Path(path)
        if not file_path.exists():
            QMessageBox.warning(self, "Fichier introuvable", "Ce fichier n'existe plus a son emplacement.")
            return
        subprocess.Popen(["explorer", f"/select,{file_path}"])

    def copy_path(self, path: str):
        QApplication.clipboard().setText(path)
        self.statusBar().showMessage("Chemin copie dans le presse-papiers.", 4000)

    def save_video_as(self, video: dict):
        source = Path(video.get("path", ""))
        if not source.exists():
            QMessageBox.warning(self, "Fichier introuvable", "Impossible de copier un fichier absent.")
            return
        target, _ = QFileDialog.getSaveFileName(self, "Enregistrer la video sur le PC", str(Path.home() / source.name))
        if target:
            try:
                shutil.copy2(source, target)
                self.statusBar().showMessage("Copie terminee.", 5000)
            except OSError as exc:
                QMessageBox.critical(self, "Erreur", f"Copie impossible: {exc}")

    def extract_audio(self, video: dict):
        """Extrait l'audio d'une vidéo existante au format MP3"""
        source = Path(video.get("path", ""))
        if not source.exists():
            QMessageBox.warning(self, "Fichier introuvable", "Impossible d'extraire l'audio d'un fichier absent.")
            return
        
        if not has_ffmpeg():
            QMessageBox.warning(self, "FFmpeg requis", "FFmpeg est nécessaire pour extraire l'audio. Installez FFmpeg et réessayez.")
            return
        
        # Nom du fichier de sortie
        output_name = source.stem + ".mp3"
        default_path = source.parent / output_name
        target, _ = QFileDialog.getSaveFileName(
            self, 
            "Enregistrer l'audio MP3", 
            str(default_path),
            "Fichiers MP3 (*.mp3)"
        )
        
        if not target:
            return
        
        try:
            self.statusBar().showMessage("Extraction audio en cours...", 0)
            logger.info(f"Extraction audio: {source} -> {target}")
            
            # Commande FFmpeg pour extraire l'audio
            cmd = [
                "ffmpeg",
                "-i", str(source),
                "-vn",  # Pas de vidéo
                "-acodec", "libmp3lame",
                "-ab", "320k",  # Qualité maximale
                "-y",  # Écraser si existe
                str(target)
            ]
            
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                self.statusBar().showMessage("Extraction audio terminée avec succès.", 5000)
                logger.info(f"Extraction audio réussie: {target}")
                sound_manager.play_success()
                QMessageBox.information(self, "Succès", f"Audio extrait avec succès:\n{target}")
            else:
                error_msg = stderr or "Erreur inconnue"
                self.statusBar().showMessage("Extraction audio échouée.", 5000)
                logger.error(f"Extraction audio échouée: {error_msg}")
                QMessageBox.critical(self, "Erreur", f"Extraction audio échouée:\n{error_msg}")
                
        except FileNotFoundError:
            QMessageBox.critical(self, "FFmpeg introuvable", "FFmpeg n'est pas installé ou n'est pas dans le PATH.")
            logger.error("FFmpeg introuvable pour extraction audio")
        except Exception as exc:
            self.statusBar().showMessage("Extraction audio échouée.", 5000)
            logger.error(f"Erreur lors de l'extraction audio: {exc}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'extraction audio:\n{exc}")

    def delete_video(self, video: dict):
        answer = QMessageBox.question(
            self,
            "Supprimer",
            f"Supprimer '{video.get('title', 'cette video')}' de la galerie et du disque ?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        for key in ("path", "thumbnail"):
            path = video.get(key)
            if path and Path(path).exists():
                try:
                    Path(path).unlink()
                except OSError:
                    pass
        self.videos = [item for item in self.videos if item is not video and item.get("path") != video.get("path")]
        self.save_videos()
        self.update_gallery()
        self.statusBar().showMessage("Video supprimee.", 5000)

    def open_download_folder(self):
        path = Path(self.download_dir())
        path.mkdir(parents=True, exist_ok=True)
        os.startfile(str(path))

    def clear_history(self):
        answer = QMessageBox.question(
            self,
            "Vider l'historique",
            "Vider la galerie sans supprimer les fichiers du disque ?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.videos = []
            self.save_videos()
            self.update_gallery()
            self.statusBar().showMessage("Historique vide.", 5000)

if __name__ == "__main__":
    ensure_dirs()
    create_logo_assets()
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setStyle("Fusion")
    if LOGO_ICO_PATH.exists():
        app.setWindowIcon(QIcon(str(LOGO_ICO_PATH)))

    palette = app.palette()
    palette.setColor(palette.Highlight, QColor("#00e5ff"))
    palette.setColor(palette.HighlightedText, QColor("#07101f"))
    app.setPalette(palette)

    login = LoginDialog()
    if login.exec_() != QDialog.Accepted:
        sys.exit(0)

    window = NeonTube()
    window.show()
    sys.exit(app.exec_())
