# 🚀 Ouvrir et Synchroniser depuis VS Code

## Méthode 1: Via Terminal (Recommandé)

### 1. Ouvrir VS Code dans le dossier

```powershell
cd "C:\Users\hp\Downloads\cours cdp\personnel\Portfolio\Github\YoutubeDownload\android_build"
code .
```

### 2. Ouvrir Android Studio depuis VS Code

Dans le terminal de VS Code:

```powershell
# Ouvrir le projet dans Android Studio
start .\

# Ou spécifiquement:
explorer .

# Ou si Android Studio est dans le PATH:
studio .
```

### 3. Synchroniser Gradle depuis le terminal

```powershell
# Synchroniser Gradle
./gradlew build

# Ou nettoyer et synchroniser
./gradlew clean build
```

## Méthode 2: Via Extensions VS Code

### Extension: "Android iOS Emulator"

1. Installez l'extension
2. Cliquez sur l'icône Android dans la barre latérale
3. "Open Project in Android Studio"

### Extension: "Gradle for Java"

1. Installez l'extension
2. VS Code détectera automatiquement le projet Gradle
3. Synchronisation automatique des dépendances

### Extension: "Android Studio Integration"

1. Installez l'extension
2. Ouvrez le dossier `android_build`
3. Utilisez la commande: `Android: Open in Android Studio`

## Méthode 3: Via Command Palette

1. Ouvrez VS Code dans le dossier `android_build`
2. `Ctrl+Shift+P` (ou `Cmd+Shift+P` sur Mac)
3. Tapez: `Android: Open in Android Studio`
4. Si l'extension est installée, cela ouvrira Android Studio

## Méthode 4: Script PowerShell Automatique

Créez un script `open_android.ps1`:

```powershell
# Ouvrir le projet dans Android Studio
Write-Host "Ouverture du projet Android Studio..."
start .

# Synchroniser Gradle
Write-Host "Synchronisation Gradle..."
.\gradlew.bat build

Write-Host "Projet ouvert et synchronisé !"
```

Exécutez-le:
```powershell
.\open_android.ps1
```

## Méthode 5: Via Code Runner

1. Installez l'extension "Code Runner"
2. Sélectionnez le fichier `build.gradle`
3. Cliquez sur "Run" dans le menu contextuel
4. Cela exécutera Gradle

## 🎯 Commandes Gradle Utiles

Dans le terminal VS Code:

```powershell
# Nettoyer le projet
./gradlew clean

# Compiler le projet
./gradlew build

# Compiler uniquement le module app
./gradlew :app:build

# Générer l'APK debug
./gradlew :app:assembleDebug

# Générer l'APK release
./gradlew :app:assembleRelease

# Voir les tâches disponibles
./gradlew tasks

# Voir les dépendances
./gradlew :app:dependencies
```

## 📱 Configuration recommandée pour VS Code

Ajoutez ces extensions pour le développement Android:

1. **Android iOS Emulator** - Gestion des émulateurs
2. **Gradle for Java** - Support Gradle
3. **Android Studio Integration** - Intégration Android Studio
4. **Java Extension Pack** - Support Java complet
5. **Material Icon Theme** - Icônes Android

## 🔧 .vscode/settings.json

Créez ce fichier pour une meilleure expérience:

```json
{
    "java.configuration.updateBuildConfiguration": "automatic",
    "java.autobuild.enabled": true,
    "gradle.nestedProjects": true,
    "android.customSdkPath": "C:\\Users\\VotreNom\\AppData\\Local\\Android\\Sdk"
}
```

## ⚡ Workflow Rapide

1. Ouvrir le dossier dans VS Code:
   ```powershell
   cd android_build
   code .
   ```

2. Ouvrir Android Studio:
   ```powershell
   start .
   ```

3. Android Studio s'ouvrira et synchronisera automatiquement

4. Compiler depuis Android Studio ou VS Code terminal:
   ```powershell
   ./gradlew :app:assembleDebug
   ```

## 🐛 Dépannage

### "gradlew.bat not found"
- Le fichier sera créé lors de la première ouverture dans Android Studio
- Ou exécutez: `gradle wrapper` dans le terminal

### "SDK not found"
- Créez `local.properties` avec le chemin du SDK
- Voir `local.properties.template`

### "Permission denied" (Linux/Mac)
```bash
chmod +x gradlew
```

## ✅ Commande One-Liner

Pour ouvrir VS Code puis Android Studio en une commande:

```powershell
cd "C:\Users\hp\Downloads\cours cdp\personnel\Portfolio\Github\YoutubeDownload\android_build" && code . && start .
```

Cette commande:
1. Navigue vers le dossier
2. Ouvre VS Code
3. Ouvre Android Studio
