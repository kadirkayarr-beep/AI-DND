# Start the player path: Ollama check, FastAPI, experience UI.
# Starts only FastAPI and the experience UI. Does not run `ollama run`.
param(
    [int]$ApiPort = 8008,
    [int]$UiPort = 22785,
    [int]$WaitSeconds = 30,
    # Owner alone on this PC: fixed local player, no Clerk. See ai-dnd/api/local_play.py.
    [switch]$LocalPlay
)

$ErrorActionPreference = "Stop"
$requiredModel = if ($env:AI_DND_OLLAMA_MODEL) { $env:AI_DND_OLLAMA_MODEL } else { "gemma4-12b-dm" }
if ($requiredModel -cnotin @("qwen3:8b", "qwen3.5:4b-q4_K_M", "qwen3.5:9b-q4_K_M", "gemma4-fast", "gemma4-12b-dm")) {
    Write-Host "NOT READY: unsupported AI_DND_OLLAMA_MODEL. No services were started."
    exit 1
}
$root = $PSScriptRoot
Set-Location $root

function Test-HttpOk([string]$Url) {
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
        return ($r.StatusCode -ge 200 -and $r.StatusCode -lt 400)
    } catch {
        return $false
    }
}

function Test-SelectedGameApi([string]$Url) {
    try {
        $h = Invoke-RestMethod -Uri $Url -TimeoutSec 5
        return ($h.status -ceq "ok" -and $h.engine -ceq "AI-DND" -and $h.model -ceq $requiredModel)
    } catch {
        return $false
    }
}

function Test-ChainOn([string]$Url) {
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
        # A hosted API hides the chain and the instance header: unknown, so treat as on.
        if (-not $r.Headers["X-AI-DND-Instance"]) { return $true }
        return [bool]($r.Content | ConvertFrom-Json).model_chain
    } catch {
        return $false
    }
}

Write-Host "Checking Ollama http://127.0.0.1:11434/api/tags (do not use 'ollama run')"
if (-not (Test-HttpOk "http://127.0.0.1:11434/api/tags")) {
    Write-Host "NOT READY: Ollama is not answering /api/tags. Start the Ollama service, then retry."
    exit 1
}
try {
    $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
    $names = @($tags.models | ForEach-Object { if ($_.name) { $_.name } else { $_.model } })
    # Ollama lists an untagged model such as gemma4-fast as "gemma4-fast:latest".
    if (($names -cnotcontains $requiredModel) -and ($names -cnotcontains "${requiredModel}:latest")) {
        # The 12B falls back to gemma4-fast inside the API (ai-dnd/api/local_model_config.py, LOCAL_FALLBACK_MODELS).
        if (($requiredModel -ceq "gemma4-12b-dm") -and (($names -ccontains "gemma4-fast") -or ($names -ccontains "gemma4-fast:latest"))) {
            Write-Host "WARNING: gemma4-12b-dm is not in /api/tags; local turns will fall back to gemma4-fast."
        } else {
            Write-Host "NOT READY: selected model $requiredModel is not in /api/tags. No model will be downloaded."
            exit 1
        }
    }
} catch {
    Write-Host "NOT READY: could not parse /api/tags"
    exit 1
}
Write-Host "Ollama OK (selected model $requiredModel present)."

if (-not $env:OLLAMA_HOST) {
    $env:OLLAMA_HOST = "http://127.0.0.1:11434"
}
# The API selects a model only through its Ollama adapter, which needs a token.
# On loopback the project's smokes use the placeholder "loopback"; Ollama ignores it.
if (-not $env:OLLAMA_PROXY_TOKEN -and $env:OLLAMA_HOST -match '^https?://(127\.0\.0\.1|localhost|\[::1\])(:|/|$)') {
    $env:OLLAMA_PROXY_TOKEN = "loopback"
}
$env:AI_DND_OLLAMA_MODEL = $requiredModel
$env:AI_DND_API_ORIGIN = "http://127.0.0.1:$ApiPort"
if ($LocalPlay) {
    $env:AI_DND_AUTH_MODE = "local"
    $env:VITE_AI_DND_LOCAL_PLAY = "1"
    $saveDir = Join-Path $env:LOCALAPPDATA "AI-DND"
    New-Item -ItemType Directory -Force -Path $saveDir | Out-Null
    if (-not $env:AI_DND_CAMPAIGN_DB) {
        $env:AI_DND_CAMPAIGN_DB = Join-Path $saveDir "local-play.sqlite3"
    }
    # The model's raw speech before each safety swap, one JSON line per turn, for reading after play.
    if (-not $env:AI_DND_SPEECH_DEBUG) {
        $env:AI_DND_SPEECH_DEBUG = Join-Path $saveDir "speech-debug.jsonl"
    }
    # Cloud models answer first for the owner's own play. The API reads the keys; this only looks for the files.
    $keyFiles = @(".aidnd-gemini-key", ".aidnd-anthropic-key") | ForEach-Object { Join-Path $env:USERPROFILE $_ }
    if (-not $env:AI_DND_MODEL_CHAIN -and @($keyFiles | Where-Object { Test-Path -LiteralPath $_ }).Count -gt 0) {
        $env:AI_DND_MODEL_CHAIN = "gemini,haiku,gemma"
    }
} else {
    Remove-Item Env:AI_DND_MODEL_CHAIN -ErrorAction SilentlyContinue
}

$health = "http://127.0.0.1:$ApiPort/api/game/health"
$existingApi = Test-HttpOk $health
if ($existingApi -and -not (Test-SelectedGameApi $health)) {
    Write-Host "NOT READY: the existing API does not report AI-DND with selected model $requiredModel. It was not restarted. Check the running instance before continuing."
    exit 1
}
if ($existingApi -and -not $LocalPlay -and (Test-ChainOn $health)) {
    Write-Host "NOT READY: the existing API still has cloud models on. Close it, or run with -LocalPlay. It was not restarted."
    exit 1
}
if (-not $existingApi) {
    Write-Host "Starting FastAPI on :$ApiPort"
    $apiArgs = if ($LocalPlay) {
        @("-m", "api.local_play", "--host", "127.0.0.1", "--port", "$ApiPort")
    } else {
        @(
            "-m", "uvicorn", "api.main:app",
            "--host", "127.0.0.1",
            "--port", "$ApiPort"
        )
    }
    Start-Process -FilePath "python" -ArgumentList $apiArgs -WorkingDirectory (Join-Path $root "ai-dnd") -WindowStyle Minimized
}

$uiUrl = "http://127.0.0.1:$UiPort/ai-dnd-experience/"
$uiHealth = "http://127.0.0.1:$UiPort/api/game/health"
$uiListening = Test-HttpOk $uiUrl
if (-not $uiListening) {
    Write-Host "Starting experience UI on :$UiPort"
    $env:PORT = "$UiPort"
    $env:BASE_PATH = "/ai-dnd-experience/"
    Start-Process -FilePath "node" -ArgumentList @(
        "node_modules/vite/bin/vite.js", "--config", "vite.config.ts"
    ) -WorkingDirectory (Join-Path $root "artifacts/ai-dnd-experience") -WindowStyle Minimized
}

$deadline = (Get-Date).AddSeconds($WaitSeconds)
$apiOk = $false
$uiOk = $false
while ((Get-Date) -lt $deadline) {
    $apiOk = Test-SelectedGameApi $health
    $uiOk = ((Test-HttpOk $uiUrl) -and (Test-SelectedGameApi $uiHealth))
    if ($apiOk -and $uiOk) { break }
    Start-Sleep -Seconds 2
}

Write-Host "FastAPI  $health  $(if ($apiOk) { 'READY' } else { 'NOT READY' })"
Write-Host "UI       $uiUrl  $(if ($uiOk) { 'READY' } else { 'NOT READY' })"
if ($apiOk -and $uiOk) {
    Write-Host "READY within $WaitSeconds s. Game API is FastAPI."
    exit 0
}
Write-Host "NOT READY within $WaitSeconds s."
exit 1
