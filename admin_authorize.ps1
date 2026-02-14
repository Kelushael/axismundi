$Url = "https://axismundi.fun/authorize"
Write-Host "Open this URL to authorize:"; Write-Host "  $Url"; Write-Host ""
try { Start-Process $Url } catch {}
$Token = Read-Host "Paste the admin token here"
if (-not $Token) { Write-Host "No token provided. Aborting."; exit 1 }

$ConfigDir = Join-Path $HOME ".accessmundi"
$ConfigFile = Join-Path $ConfigDir "config.json"
New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null

$Cfg = @{
  server = "https://axismundi.fun";
  token = $null;
  thread_id = "main";
  chamber_dir = "./rejuvenation_chamber";
}

if (Test-Path $ConfigFile) {
  try {
    $Existing = Get-Content $ConfigFile -Raw | ConvertFrom-Json
    foreach ($p in $Existing.PSObject.Properties) { $Cfg[$p.Name] = $p.Value }
  } catch {}
}

$Cfg["token"] = $Token
$Cfg | ConvertTo-Json -Depth 5 | Set-Content $ConfigFile
$Token | Set-Content (Join-Path $HOME ".axis-mundi-token")

Write-Host "Saved token to $ConfigFile and ~/.axis-mundi-token"
