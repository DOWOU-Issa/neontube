# NeonTube - Téléchargeur de Vidéos YouTube

Application de bureau moderne et élégante pour télécharger des vidéos YouTube avec une interface utilisateur professionnelle et des fonctionnalités avancées.

## 🌟 Caractéristiques Principales

### Interface Utilisateur
- **Design Néon Cyberpunk**: Thème sombre avec effets néon prononcés, gradients dynamiques et style futuriste
- **Navigation Intuitive**: Barre latérale avec icônes émojis et accès rapide à toutes les sections
- **Animations Fluides**: Transitions douces, effets de hover animés, animation de démarrage en fondu
- **Cartes Améliorées**: Effets holographiques sur les cartes vidéo, badges de durée, hover effects néon
- **Micro-interactions**: Feedback visuel immédiat sur tous les éléments interactifs
- **Interface Responsive**: S'adapte à différentes tailles d'écran

### Fonctionnalités de Téléchargement
- **Téléchargement de Vidéos**: Supporte les liens YouTube, youtu.be et YouTube Music
- **Qualités Haute Définition**: 
  - Ultra HD 4K (2160p)
  - Full HD 1080p (qualité forcée)
  - HD 720p
  - HD 480p
  - Mobile 360p
  - Audio MP3 Haute (320kbps)
- **Optimisation FFmpeg**: Conversion vidéo de haute qualité avec post-processeurs avancés
- **Progression en Temps Réel**: Barre de progression avec pourcentage et détails de vitesse
- **Téléchargements par Lot**: Supporte les playlists
- **Reprise Automatique**: Reprise des téléchargements interrompus avec 15 tentatives
- **Compatibilité**: client et user-agent configurés pour limiter les échecs de téléchargement

### Galerie de Vidéos
- **Affichage en Grille**: Cartes visuelles avec miniatures
- **Informations Détaillées**: Titre, durée, taille, date de téléchargement
- **Actions Rapides**: Lecture, suppression, copie du chemin, ouverture du dossier
- **Recherche et Filtrage**: Trouvez rapidement vos vidéos

### Sécurité
- **Authentification Locale**: Mot de passe haché avec PBKDF2-SHA256
- **Stockage Sécurisé**: Données stockées localement, pas de télémétrie
- **Protection des Données**: Configuration chiffrée

### Fiabilité & Diagnostics
- **Système de Logging**: Logs détaillés dans `app_data/neontube.log`
- **Gestion d'Erreurs Avancée**: Messages d'erreur spécifiques et aide au dépannage
- **Validation d'URL**: Vérification des liens avant téléchargement
- **Timeouts Augmentés**: 60 secondes pour les connexions lentes

### Paramètres Personnalisables
- **Emplacement de Téléchargement**: Choisissez votre dossier de sauvegarde
- **Qualité par Défaut**: Préférence de qualité persistante
- **Gestion du Mot de Passe**: Changement et mise à jour des identifiants

## 📥 Téléchargements (Releases)

### Versions Compilées Disponibles

Vous pouvez télécharger les versions précompilées de l'application depuis la section [Releases](https://github.com/DOWOU-Issa/neontube/releases) :

#### 🖥️ Windows (EXE)
- **[📥 Télécharger NeonTube.exe](https://github.com/DOWOU-Issa/neontube/releases/download/v2.10.2/NeonTube.exe)**
- **Taille**: ~80-120 MB
- **Installation**: 
  - Cliquez sur le lien ci-dessus pour télécharger
  - Exécutez simplement le fichier `.exe`
  - Aucune installation de Python requise
  - FFmpeg inclus (optionnel selon la version)
- **Compatibilité**: Windows 10/11

#### 📱 Android (APK)
- **[📥 Télécharger app-debug.apk](https://github.com/DOWOU-Issa/neontube/releases/download/v2.10.2/app-debug.apk)**
- **Taille**: ~25-40 MB
- **Installation**:
  - Cliquez sur le lien ci-dessus pour télécharger
  - Activez "Installation depuis sources inconnues" dans les paramètres Android
  - Installez le fichier APK
- **Compatibilité**: Android 7.0+ (API 24+)

### Compilation depuis le Code Source

Si vous préférez compiler l'application vous-même, suivez les instructions ci-dessous.

## 🚀 Installation depuis le Code Source

### Prérequis
- Python 3.8 ou supérieur
- FFmpeg (optionnel mais recommandé pour la conversion audio)

### Dépendances
```bash
pip install -r requirements.txt
```

Les dépendances requises sont :
- `yt-dlp` : Téléchargement de vidéos YouTube
- `PyQt5` : Interface utilisateur graphique
- `Pillow` : Traitement d'images pour les miniatures

### Lancement de l'Application
```bash
python youtube.py
```

## 📦 Construction de l'Exécutable

### Windows (EXE)
Pour créer un fichier .exe autonome avec PyInstaller :

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "NeonTube" --add-data "assets;assets" --hidden-import PyQt5.QtCore --hidden-import PyQt5.QtGui --hidden-import PyQt5.QtWidgets --hidden-import yt_dlp youtube.py
```

L'exécutable sera généré dans le dossier `dist/`.

### Android (APK)
Pour créer l'APK Android, utilisez Android Studio avec le projet dans `android_build/`.

## 🎨 Personnalisation

### Thème Néon Cyberpunk
L'application utilise un thème néon cyberpunk avancé avec :
- **Arrière-plan**: Gradients diagonaux (#050810 → #070914)
- **Accents Néon**: #00e5ff (cyan), #7c3aed (violet), #ff2bd6 (rose)
- **Effets de Glow**: Box-shadows néon, text-shadows sur les titres
- **Cartes**: Gradients avec hover effects néon et bordures animées
- **Barre de progression**: Gradient néon multi-couleurs
- **Boutons Principaux**: Gradients animés avec effets de brillance
- **Scrollbar**: Personnalisée avec hover effects néon

### Micro-interactions
- **Animations de démarrage**: Fondu en entrée de l'application
- **Hover Effects**: Opacité animée sur tous les boutons
- **Focus States**: Bordures néon brillantes sur les champs de saisie
- **Card Interactions**: Effets de glow au survol des cartes vidéo

### Assets
Les assets de l'application sont stockés dans le dossier `assets/` :
- `neontube_logo.png` : Logo principal
- `neontube_logo.ico` : Icône de l'application

## 📁 Structure du Projet

```
YoutubeDownload/
├── youtube.py              # Application principale
├── requirements.txt        # Dépendances Python
├── README.md              # Documentation (ce fichier)
├── .gitignore             # Configuration Git
├── assets/                # Images et icônes
│   ├── neontube_logo.png
│   └── neontube_logo.ico
├── app_data/              # Données de l'application
│   ├── videos.json        # Historique des téléchargements
│   ├── profile.json       # Paramètres utilisateur
│   ├── security.json      # Données de sécurité
│   └── thumbnails/        # Miniatures des vidéos
├── downloads/             # Vidéos téléchargées
├── android_build/         # Projet Android Studio
│   ├── app/               # Application Android
│   ├── build.gradle       # Configuration Gradle
│   └── gradlew            # Script Gradle
└── mobile_apk/            # Version mobile alternative
    └── main.py            # Script principal mobile
```

## 🔧 Configuration

### Fichiers de Configuration
- **profile.json**: Préférences utilisateur et paramètres
- **security.json**: Hash du mot de passe et informations de sécurité
- **videos.json**: Historique des téléchargements avec métadonnées

### FFmpeg
Pour la conversion audio MP3, FFmpeg est requis. Installez-le et assurez-vous qu'il est disponible dans le PATH du système.

## 🛠️ Développement

### Workflow de Développement
1. Clonez le repository
2. Installez les dépendances avec `pip install -r requirements.txt`
3. Lancez l'application avec `python youtube.py`
4. Pour les modifications, éditez `youtube.py`
5. Pour créer un exécutable, utilisez `pyinstaller youtube_app.spec`

### Tests
L'application a été testée avec :
- Différentes qualités de téléchargement
- Liens YouTube variés (vidéos simples, playlists)
- Scénarios d'erreur (réseau, fichiers invalides)
- Authentification et sécurité

## 📱 Version Mobile

Une version APK Android est disponible dans le dossier `android_build/` pour compilation avec Android Studio.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Signaler des bugs
- Proposer des améliorations
- Soumettre des pull requests

## 📄 Licence

Ce projet est fourni à des fins éducatives et personnelles. Respectez les conditions d'utilisation de YouTube lors du téléchargement de contenu.

## 🔐 Sécurité et Confidentialité

- Tous les mots de passe sont hachés localement avec PBKDF2-SHA256
- Aucune donnée n'est envoyée à des serveurs externes
- Les fichiers de configuration sont stockés localement
- Aucune télémétrie ou tracking

## 🎯 Version Actuelle

**Version**: 2.10.2 (Lecture Vidéo Android)  
**Nom**: NeonTube  

### Nouveautés de la v2.10.2
- ✅ **Lecture vidéo depuis la galerie** : Bouton de lecture intégré
- ✅ **Partage de vidéos** : Bouton de partage pour les vidéos téléchargées
- ✅ **Galerie fonctionnelle** : Affichage et gestion des vidéos
- ✅ **Paramètres complets** : Interface de configuration

### Nouveautés de la v2.10.1
- ✅ **Interface Windows optimisée** : Cadre élargi de 820px à 1200px
- ✅ **Disposition sur 2 rangées** : Meilleure organisation des contrôles
- ✅ **Contrôles redimensionnés** : Largeurs minimales définies pour tous les éléments
- ✅ **Espacement amélioré** : 18px entre éléments, marges à 40px
- ✅ **Style amélioré** : Labels en gras, police 14px
- ✅ **Logo Android ajouté** : Logo vectoriel néon visible dans l'interface
- ✅ **Icône de lancement améliorée** : Design cohérent avec l'interface

### Nouveautés de la v2.10.0
- ✅ **Interface améliorée** : Labels explicites pour tous les contrôles
- ✅ **Espacement optimisé** : Éléments bien séparés et lisibles
- ✅ **Fenêtre agrandie** : 1400x900 pour meilleur confort
- ✅ **Console invisible** : Plus de terminal visible en arrière-plan
- ✅ **Icône par défaut** : Générée automatiquement si le fichier n'existe pas
- ✅ **Hauteur contrôles** : ComboBox à 40px pour meilleure visibilité

### 📱 Version Android

Une version Android est disponible dans le dossier `android_build/` !
- Compatible Android 7.0+ (API 24+)
- **Interface corrigée** : ScrollView pour le défilement
- **Navigation ajoutée** : BottomNavigationView avec Galerie/Paramètres
- Supporte le téléchargement YouTube, sous-titres et conversion de formats
- Interface Material Design avec thème néon

Utilisez Android Studio pour compiler l'APK.

## 💡 Notes d'Utilisation

- Au premier lancement, vous devrez créer un mot de passe local
- Assurez-vous d'avoir une connexion internet stable pour les téléchargements
- L'application crée automatiquement les dossiers nécessaires
- Les miniatures sont téléchargées automatiquement depuis YouTube

## 🐛 Dépannage

### Problèmes Communs
- **FFmpeg manquant**: Installez FFmpeg pour la conversion audio
- **Erreur de téléchargement**: Vérifiez votre connexion et la validité du lien
- **Mot de passe oublié**: Supprimez `app_data/security.json` pour réinitialiser
- **Logs diagnostiques**: Consultez `app_data/neontube.log` pour les détails techniques
- **Qualité floue**: Choisissez "Full HD 1080p" ou "Ultra HD 4K" pour la meilleure qualité
- **Erreur bot YouTube**: mettez à jour yt-dlp (`pip install -U yt-dlp`) puis réessayez

---

**Développé avec ❤️ en utilisant Python, PyQt5 et yt-dlp**