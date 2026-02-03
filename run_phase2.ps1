$baseDir = "e:\code\chatgpt-archiv"
. "$baseDir\venv\Scripts\Activate.ps1"

Write-Host "Running Decision Extractor..."
python "$baseDir\scripts\extract_decisions.py"

Write-Host "Running Cross-Ref Finder..."
python "$baseDir\scripts\find_cross_refs.py"

Write-Host "Running Pattern Extractor..."
python "$baseDir\scripts\extract_patterns.py"

Write-Host "Phase 2 Complete!"
