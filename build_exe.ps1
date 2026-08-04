# Script de génération de l'EXE Windows pour NeonTube
# Exécutez ce script pour créer l'EXE

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  NeonTube - Génération de l'EXE Windows" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier que PyInstaller est installé
Write-Host "Vérification de PyInstaller..." -ForegroundColor Yellow
try {
    $pyinstaller = python -m pyinstaller --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ PyInstaller est installé" -ForegroundColor Green
    } else {
        Write-Host "✗ PyInstaller n'est pas installé" -ForegroundColor Red
        Write-Host "Installation de PyInstaller..." -ForegroundColor Yellow
        pip install pyinstaller
    }
} catch {
    Write-Host "✗ Erreur lors de la vérification de PyInstaller" -ForegroundColor Red
    Write-Host "Installation de PyInstaller..." -ForegroundColor Yellow
    pip install pyinstaller
}

Write-Host ""
Write-Host "Installation des dépendances..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "Génération de l'EXE..." -ForegroundColor Yellow
Write-Host "Cela peut prendre plusieurs minutes..." -ForegroundColor Yellow
Write-Host ""

# Supprimer le dossier de build précédent
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
    Write-Host "✓ Dossier build précédent supprimé" -ForegroundColor Green
}

if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
    Write-Host "✓ Dossier dist précédent supprimé" -ForegroundColor Green
}

# Générer l'EXE
$specFile = "neontube.spec"
if (Test-Path $specFile) {
    Write-Host "Utilisation du fichier spec: $specFile" -ForegroundColor Cyan
    python -m PyInstaller $specFile
} else {
    Write-Host "Fichier spec non trouvé, utilisation des paramètres par défaut" -ForegroundColor Yellow
    python -m PyInstaller `
        --onefile `
        --windowed `
        --name "NeonTube" `
        --add-data "assets;assets" `
        --hidden-import PyQt5.QtCore `
        --hidden-import PyQt5.QtGui `
        --hidden-import PyQt5.QtWidgets `
        --hidden-import yt_dlp `
        --hidden-import PIL `
        youtube.py
}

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
