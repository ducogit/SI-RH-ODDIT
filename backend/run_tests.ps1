
Write-Host "`n===== SI-RH ODDIT : TESTS AUTOMATISES =====" -ForegroundColor Cyan

# 1. Tests pytest + rapport HTML + couverture
pytest app/tests `
    --cov=app `
    --cov-report=term-missing `
    --cov-report=html `
    --html=rapport_tests.html `
    --self-contained-html

# 2. Vérifier le résultat
if ($LASTEXITCODE -eq 0) {
    Write-Host "`nTous les tests sont réussis !" -ForegroundColor Green
} else {
    Write-Host "`nCertains tests ont échoué." -ForegroundColor Red
}

Write-Host "`nRapport HTML : rapport_tests.html"
Write-Host "Couverture HTML : htmlcov/index.html"
