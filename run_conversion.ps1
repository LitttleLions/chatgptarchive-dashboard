$ErrorActionPreference = "Stop"

$baseDir = "e:\code\chatgpt-archiv"
$converterDir = "$baseDir\converter"
$inputDir = "$baseDir\archiv.2026 02 02"
$outputDir = "$baseDir\knowledge-base\_raw"

# Ensure output directory exists
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force
}

# Create config content
$config = @{
    user_name               = "User"
    assistant_name          = "ChatGPT"
    input_path              = $inputDir
    input_mode              = "directory"
    output_directory        = $outputDir
    organization_mode       = "hybrid"
    starred_folder          = "Starred"
    archived_folder         = "Archived"
    regular_folder          = "Regular"
    date_folder_format      = "YYYY/MM-Month"
    separate_assets_by_type = $true
    use_frontmatter         = $true
    use_obsidian_callouts   = $true
    date_format             = "%Y-%m-%d %H:%M:%S"
    file_name_format        = "{title}"
    include_date            = $true
    message_separator       = "`n`n"
    skip_empty_messages     = $true
}

# Write config.json
$configJson = $config | ConvertTo-Json -Depth 5
$configJson | Set-Content -Path "$converterDir\config.json"

# Activate venv
. "$baseDir\venv\Scripts\Activate.ps1"

# Run conversion
Write-Host "Starting conversion..."
Write-Host "Input: $inputDir"
Write-Host "Output: $outputDir"

# Need to change dir to converter because it might look for local resources
Push-Location $converterDir
python chatgpt_json_to_markdown.py
Pop-Location

Write-Host "Conversion complete."
