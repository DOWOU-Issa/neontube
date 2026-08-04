# 🚀 Guide de Démarrage Rapide - NeonTube Android

## 📋 Étapes pour Ouvrir et Compiler

### 1️⃣ Ouvrir Android Studio

Lancez Android Studio sur votre ordinateur.

### 2️⃣ Ouvrir le Projet

```
File > Open
Naviguez vers: C:\Users\hp\Downloads\cours cdp\personnel\Portfolio\Github\YoutubeDownload\android_build
Cliquez sur "OK"
```

### 3️⃣ Configurer le SDK Android

Si c'est la première fois ou si `local.properties` n'existe pas:

1. Android Studio vous demandera de configurer le SDK
2. Cliquez sur "Cancel" si une boîte de dialogue apparaît
3. Dans la barre de menu: `File > Settings > Appearance & Behavior > System Settings > Android SDK`
4. Copiez le chemin sous "Android SDK Location"
5. Créez un fichier `local.properties` dans le dossier `android_build` avec:
   ```
   sdk.dir=C:\\VOTRE_CHEMIN_SDK
   ```
   (Remplacez les \ par \\)

### 4️⃣ Synchroniser Gradle

Android Studio synchronisera automatiquement les fichiers Gradle.
- Attendez que la barre de progression en bas soit terminée
- Si des erreurs apparaissent, cliquez sur "Try Again"

### 5️⃣ Compiler l'APK Debug

```
Menu: Build > Build Bundle(s) / APK(s) > Build APK(s)
```

Attendez que la compilation soit terminée (peut prendre 5-10 minutes la première fois).

### 6️⃣ Localiser l'APK

Une fois compilé:
```
Menu: Build > Build Bundle(s) / APK(s) > Build APK(s) > Locate
```

Ou manuellement:
```
android_build/app/build/outputs/apk/debug/app-debug.apk
```

### 7️⃣ Installer sur un Appareil

**Via USB:**
1. Activez le "Mode développeur" sur votre téléphone
2. Activez le "Débogage USB"
3. Connectez le téléphone via USB
4. Dans Android Studio: `Run > Run 'app'`
5. Sélectionnez votre appareil

**Via APK:**
1. Transférez `app-debug.apk` sur votre téléphone
2. Activez "Installation d'applications inconnues"
3. Ouvrez l'APK et installez

## ⚠️ Erreurs Courantes

### "SDK location not found"
- Créez le fichier `local.properties` avec le chemin de votre SDK

### "Gradle sync failed"
- Vérifiez votre connexion internet (nécessaire pour télécharger les dépendances)
- Cliquez sur "Try Again" plusieurs fois
- Si persiste: `File > Invalidate Caches / Restart`

### "Python module not found"
- Vérifiez que Chaquopy est correctement configuré dans `app/build.gradle`
- Nettoyez le projet: `Build > Clean Project`
- Rebuild: `Build > Rebuild Project`

### "APK too large"
- C'est normal (~50-100MB) à cause de Python et yt-dlp
- Pour réduire: modifiez `ndk.abiFilters` dans `app/build.gradle`

## 🎯 Test Rapide

Une fois installé sur votre téléphone:

1. Ouvrez l'app NeonTube
2. Collez une URL YouTube ou partagez depuis l'app YouTube
3. Sélectionnez la qualité et les sous-titres
4. Cliquez sur "Télécharger"
5. La vidéo sera sauvegardée dans `/Downloads/NeonTube/`

## 📝 Notes Importantes

- **Premier lancement**: Peut être lent (initialisation Python)
- **Taille APK**: Environ 50-100MB
- **Compatibilité**: Android 7.0+ (API 24+)
- **Permissions**: L'app demandera les permissions de stockage
- **Téléchargements**: Se font dans le dossier Downloads/NeonTube

## 🔧 Compiler une Version Release

Pour une version signée (publiable sur Play Store):

```
Build > Generate Signed Bundle / APK
Sélectionnez "APK"
Créez ou utilisez une clé de signature existante
Choisissez "release"
```

## 📞 Support

Si vous rencontrez des problèmes:
1. Vérifiez le README_ANDROID.md pour plus de détails
2. Consultez les logs dans Android Studio: `Logcat`
3. Vérifiez que votre SDK Android est à jour

## ✅ Checklist Avant le Build

- [ ] Android Studio installé
- [ ] SDK Android configuré
- [ ] local.properties créé
- [ ] Gradle synchronisé avec succès
- [ ] Aucune erreur dans la vue "Problems"
- [ ] Appareil Android connecté ou émulateur prêt

Bon build ! 🎉
