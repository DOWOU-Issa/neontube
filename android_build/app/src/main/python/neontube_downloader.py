#!/usr/bin/env python3
"""
NeonTube Android - Module de téléchargement YouTube
Adapté pour Chaquopy/Android
"""

import sys
import os
import json
import logging
from datetime import datetime

# Configuration du logging pour Android
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NeonTubeDownloader:
    """Gestionnaire de téléchargement YouTube pour Android"""
    
    def __init__(self, download_dir):
        self.download_dir = download_dir
        logger.info(f"NeonTubeDownloader initialisé avec dir: {download_dir}")
    
    def download_video(self, url, quality="best", subtitle_lang=None, output_format="mp4"):
        """
        Télécharge une vidéo YouTube
        
        Args:
            url: URL YouTube
            quality: Qualité vidéo (best, 1080p, 720p, etc.)
            subtitle_lang: Langue des sous-titres (fr, en, etc.) ou None
            output_format: Format de sortie (mp4, mkv, webm, etc.)
        
        Returns:
            dict: Résultat du téléchargement avec statut et informations
        """
        try:
            import yt_dlp
            
            logger.info(f"Début téléchargement: {url} - Qualité: {quality}")
            
            # Configuration de base
            ydl_opts = {
                "outtmpl": os.path.join(self.download_dir, "%(title)s.%(ext)s"),
                "format": self._get_format_selector(quality),
                "noplaylist": True,
                "continuedl": True,
                "retries": 10,
                "fragment_retries": 10,
                "socket_timeout": 60,
                "nocheckcertificate": True,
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
                    "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
                },
                "ignoreerrors": True,
            }
            
            # Ajouter les sous-titres si demandés
            if subtitle_lang:
                ydl_opts["writesubtitles"] = True
                ydl_opts["subtitleslangs"] = [subtitle_lang]
                ydl_opts["subtitlesformat"] = "srt"
                ydl_opts["subtitles"] = [subtitle_lang]
                logger.info(f"Sous-titres demandés en: {subtitle_lang}")
            
            # Format de sortie
            if output_format and output_format != "mp4":
                ydl_opts["merge_output_format"] = output_format
                logger.info(f"Format de sortie: {output_format}")
            
            # Téléchargement
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                # Récupérer le fichier téléchargé
                filename = ydl.prepare_filename(info)
                
                # Vérifier si le fichier existe
                if os.path.exists(filename):
                    return {
                        "success": True,
                        "title": info.get("title", "Inconnu"),
                        "duration": info.get("duration", 0),
                        "thumbnail": info.get("thumbnail", ""),
                        "path": filename,
                        "size": os.path.getsize(filename),
                        "url": url
                    }
                else:
                    # Chercher avec d'autres extensions
                    base = os.path.splitext(filename)[0]
                    for ext in [".mp4", ".mkv", ".webm", ".m4a"]:
                        candidate = base + ext
                        if os.path.exists(candidate):
                            return {
                                "success": True,
                                "title": info.get("title", "Inconnu"),
                                "duration": info.get("duration", 0),
                                "thumbnail": info.get("thumbnail", ""),
                                "path": candidate,
                                "size": os.path.getsize(candidate),
                                "url": url
                            }
                    
                    return {
                        "success": False,
                        "error": "Fichier téléchargé introuvable"
                    }
                    
        except Exception as e:
            logger.error(f"Erreur de téléchargement: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_format_selector(self, quality):
        """Retourne le sélecteur de format yt-dlp selon la qualité"""
        quality_map = {
            "best": "bestvideo+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
            "720p": "bestvideo[height<=720]+bestaudio/best[height<=720]/best",
            "480p": "bestvideo[height<=480]+bestaudio/best[height<=480]/best",
            "360p": "bestvideo[height<=360]+bestaudio/best[height<=360]/best",
            "audio": "bestaudio/best"
        }
        return quality_map.get(quality, "best")
    
    def get_video_info(self, url):
        """
        Récupère les informations d'une vidéo sans la télécharger
        
        Args:
            url: URL YouTube
        
        Returns:
            dict: Informations de la vidéo
        """
        try:
            import yt_dlp
            
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    "success": True,
                    "title": info.get("title", "Inconnu"),
                    "duration": info.get("duration", 0),
                    "thumbnail": info.get("thumbnail", ""),
                    "uploader": info.get("uploader", "Inconnu"),
                    "view_count": info.get("view_count", 0),
                    "upload_date": info.get("upload_date", ""),
                    "description": info.get("description", "")[:500]
                }
                
        except Exception as e:
            logger.error(f"Erreur récupération info: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# Fonction pour l'appel depuis Java/Kotlin
def download_video_wrapper(url, download_dir, quality="best", subtitle_lang=None, output_format="mp4"):
    """Wrapper pour appel depuis Android Java/Kotlin"""
    downloader = NeonTubeDownloader(download_dir)
    result = downloader.download_video(url, quality, subtitle_lang, output_format)
    return json.dumps(result)

def get_video_info_wrapper(url):
    """Wrapper pour récupérer les infos vidéo depuis Android"""
    downloader = NeonTubeDownloader("")
    result = downloader.get_video_info(url)
    return json.dumps(result)

if __name__ == "__main__":
    # Test local
    print("NeonTube Android Downloader Module")
