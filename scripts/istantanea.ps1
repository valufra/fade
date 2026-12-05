# Istantanea dello stato del sistema per i test di regressione.
#
# Uso (dalla cartella del progetto):
#   powershell -ExecutionPolicy Bypass -File scripts\istantanea.ps1 00_baseline
#
# Salva in docs\regressione\<Nome>\: commit, versioni delle librerie, esiti dei test,
# coverage e metriche radon. Va eseguito sempre con questo script, cosi' ogni
# istantanea viene presa nello stesso modo ed e' confrontabile con le altre.
param([Parameter(Mandatory)][string]$Nome)        # es. 00_baseline, 01_dopo_CR1

$py  = '.venv\Scripts\python'
$out = "docs\regressione\$Nome"

# 1. Condizioni: nessun file tracciato modificato e nessun file estraneo nelle
#    cartelle lette dal codice e dai test (es. CSV di prova lasciati in results\).
$modificati = @(git status --porcelain --untracked-files=no)
$estranei   = @(git status --porcelain --untracked-files=all -- src tests data results |
                Where-Object { $_.StartsWith('??') })
if ($modificati.Count -or $estranei.Count) {
    $modificati + $estranei | ForEach-Object { Write-Host "  $_" }
    throw 'Cartella di lavoro non pulita: committa, sposta o elimina i file elencati.'
}
if (Test-Path $out) { throw "La cartella $out esiste gia': scegli un altro nome." }

# Il golden master non deve essere in modalita' "rigenera riferimento".
Remove-Item Env:FADE_AGGIORNA_GOLDEN -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $out | Out-Null

# 2. Contesto: commit del codice misurato e versioni delle librerie.
git rev-parse HEAD | Out-File -Encoding utf8 "$out\commit.txt"
& $py -m pip freeze | Out-File -Encoding utf8 "$out\requirements-lock.txt"

# 3. Test: esito di ogni test (xml), coverage (json) e output leggibile (txt).
& $py -m pytest --junitxml="$out\pytest.xml" --cov=src --cov-branch --cov-report=term `
    --cov-report=json:"$out\coverage.json" | Out-File -Encoding utf8 "$out\pytest.txt"
if ($LASTEXITCODE -ne 0) { Write-Warning "Alcuni test falliscono: controlla $out\pytest.txt" }

# 4. Metriche del codice: complessita' ciclomatica, manutenibilita', righe di codice.
& $py -m radon cc src -s -a | Out-File -Encoding utf8 "$out\radon_cc.txt"
& $py -m radon mi src -s    | Out-File -Encoding utf8 "$out\radon_mi.txt"
& $py -m radon raw src -s   | Out-File -Encoding utf8 "$out\radon_raw.txt"

# Riga di riepilogo di pytest.
Get-Content "$out\pytest.txt" -Tail 1
