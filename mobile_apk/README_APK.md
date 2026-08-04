# NeonTube APK

Ce dossier contient la version mobile Kivy avec authentification locale.

## Build APK

Buildozer doit tourner sous Linux ou WSL.

```bash
cd mobile_apk
buildozer android debug
```

L'APK sera genere dans:

```text
mobile_apk/bin/
```

## Securite

- Mot de passe local au premier lancement.
- Hash PBKDF2 avec sel unique.
- Aucune connexion utilisateur a un serveur.

## Note

Cette machine Windows n'a pas de distribution WSL installee et `buildozer` est absent, donc l'APK ne peut pas etre compile directement ici.
