# NeonTube Android Build

Structure du projet Android pour construire l'APK avec Chaquopy (intégration Python).

## 📁 Structure du Projet

```
android_build/
├── app/
│   ├── build.gradle              # Configuration Gradle de l'app
│   ├── proguard-rules.pro        # Règles ProGuard
│   └── src/
│       └── main/
│           ├── AndroidManifest.xml
│           ├── java/com/neontube/
│           │   └── MainActivity.java
│           ├── python/
│           │   └── neontube_downloader.py
│           ├── res/
│           │   ├── drawable/
│           │   ├── layout/
│           │   │   └── activity_main.xml
│           │   └── values/
│           │       ├── arrays.xml
│           │       ├── colors.xml
│           │       ├── strings.xml
│           │       └── themes.xml
│           └── assets/
├── build.gradle                  # Configuration Gradle racine
├── settings.gradle              # Configuration des modules
└── gradle.properties            # Propriétés Gradle
```

## 🛠️ Prérequis

- Android Studio (dernière version)
- JDK 8 ou 11
- Android SDK API 24+
- Gradle 8.0+

## 📦 Configuration Chaquopy

Le projet utilise Chaquopy pour intégrer Python dans Android.

### Dépendances Python installées automatiquement :
- `yt-dlp` - Téléchargement YouTube
- `requests` - Requêtes HTTP
- `certifi` - Certificats SSL

## 🚀 Compiler l'APK

### 1. Ouvrir dans Android Studio

```bash
# Ouvrir Android Studio
File > Open > Sélectionner le dossier android_build
```

### 2. Synchroniser Gradle

Android Studio synchronisera automatiquement les fichiers Gradle.

### 3. Compiler l'APK

**Version Debug:**
```
Build > Build Bundle(s) / APK(s) > Build APK(s)
```

**Version Release:**
```
Build > Generate Signed Bundle / APK
```

### 4. Localiser l'APK

```
app/build/outputs/apk/debug/app-debug.apk
```

## ⚙️ Configuration

### Modifier les permissions

Modifier `app/src/main/AndroidManifest.xml` pour ajuster les permissions.

### Modifier les dépendances Python

Modifier `app/build.gradle` dans la section `python.pip`:

```gradle
python {
    pip {
        install "yt-dlp"
        install "requests"
        install "certifi"
        // Ajouter d'autres packages ici
    }
}
```

### Modifier l'architecture CPU

Dans `app/build.gradle`:

```gradle
ndk {
    abiFilters "armeabi-v7a", "arm64-v8a"  // Android seulement
    // ou
    abiFilters "armeabi-v7a", "arm64-v8a", "x86", "x86_64"  // Inclus émulateurs
}
```

## 🎨 Personnalisation

### Thème Néon

Le thème est configuré dans `res/values/colors.xml`:
- `neon_blue` - Couleur principale cyan
- `background_dark` - Fond sombre
- `background_card` - Fond des cartes

### Interface

Modifier `res/layout/activity_main.xml` pour changer l'interface.

## 🔧 Dépannage

### Erreur: "Python not started"
- Vérifier que Chaquopy est correctement configuré dans `build.gradle`
- Nettoyer le projet: `Build > Clean Project`

### Erreur: "Module not found"
- Vérifier que le fichier Python est dans `src/main/python/`
- Nettoyer et reconstruire le projet

### APK trop volumineux
- Réduire les architectures ABI dans `ndk.abiFilters`
- N'inclure que les packages Python nécessaires

### Permissions refusées
- Vérifier `AndroidManifest.xml`
- Accorder les permissions manuellement sur l'appareil

## 📱 Fonctionnalités

- ✅ Téléchargement YouTube
- ✅ Sélection de qualité
- ✅ Sous-titres multilingues
- ✅ Conversion de formats
- ✅ Intégration partage YouTube
- ✅ Interface Material Design avec thème néon

## 🔄 Intention Future

Pour améliorer l'application Android:

1. **Service d'arrière-plan** - Téléchargements même quand l'app est fermée
2. **Galerie locale** - Afficher les vidéos téléchargées
3. **File d'attente** - Téléchargements multiples
4. **Extraction audio** - Conversion MP3
5. **Notification** - Alertes de téléchargement
6. **Paramètres** - Configuration de l'utilisateur

## 📝 Notes

- L'APK sera volumineux (~50-100MB) à cause de Python et yt-dlp
- Le premier lancement peut être lent (initialisation Python)
- Les téléchargements se font dans `/Downloads/NeonTube/`
- Compatible Android 7.0+ (API 24+)

## 🤝 Contribution

Ce dossier est connecté au projet principal NeonTube. Le code Python est partagé et adapté pour Android.
