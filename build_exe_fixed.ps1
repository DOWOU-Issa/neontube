# Script de génération corrigée de l'EXE Windows pour NeonTube
# Corrige l'erreur d'import QSoundEffect

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  NeonTube - Régénération de l'EXE (Corrigé)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Correction appliquée:" -ForegroundColor Yellow
Write-Host "- Suppression de l'import QSoundEffect (n'existe pas dans PyQt5)" -ForegroundColor Yellow
Write-Host "- Activation temporaire de la console pour voir les erreurs" -ForegroundColor Yellow
Write-Host ""

# Supprimer le dossier dist précédent
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
    Write-Host "✓ Dossier dist précédent supprimé" -ForegroundColor Green
}

# Supprimer le dossier build précédent
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
    Write-Host "✓ Dossier build précédent supprimé" -ForegroundColor Green
}

Write-Host ""
Write-Host "Génération de l'EXE..." -ForegroundColor Yellow
Write-Host "Cela peut prendre plusieurs minutes..." -ForegroundColor Yellow
Write-Host ""

# Générer l'EXE avec le fichier spec corrigé
python -m PyInstaller neontube.spec

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  ✓ Build réussi !" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "L'EXE se trouve dans: dist/NeonTube.exe" -ForegroundColor Cyan
    Write-Host ""
    
    # Afficher la taille du fichier
    if (Test-Path "dist/NeonTube.exe") {
        $size = (Get-Item "dist/NeonTube.exe").Length / 1MB
        Write-Host "Taille de l'EXE: $([math]::Round($size, 2)) MB" -ForegroundColor Cyan
    }
    
    Write-Host ""
    Write-Host "NOTE: La console est activée temporairement pour voir les erreurs" -ForegroundColor Yellow
    Write-Host "Une fois testé, vous pouvez la désactiver dans youtube_app.spec" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Vous pouvez maintenant tester l'EXE !" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  ✗ Build échoué" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Vérifiez les erreurs ci-dessus." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Appuyez sur Entrée pour quitter..."
Read-Host
