# WeeekOne laptop publisher setup. Run in PowerShell:
#   irm https://raw.githubusercontent.com/NarutoMonkey3508/WeeekOne/media-tmp/publisher/setup.ps1 | iex
$ErrorActionPreference = 'Stop'
$dir = 'C:\WeeekOne\publisher'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Set-Location $dir
Write-Host "1/5 Checking Node.js..." -ForegroundColor Cyan
$node = (Get-Command node -ErrorAction SilentlyContinue).Source
if (-not $node) {
  winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
  $node = (Get-Command node).Source
}
Write-Host "2/5 Checking Google Chrome..." -ForegroundColor Cyan
if (-not (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") -and -not (Test-Path "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe") -and -not (Test-Path "$env:LocalAppData\Google\Chrome\Application\chrome.exe")) {
  winget install -e --id Google.Chrome --accept-source-agreements --accept-package-agreements
}
Write-Host "3/5 Downloading the publisher and installing Playwright..." -ForegroundColor Cyan
Invoke-WebRequest 'https://raw.githubusercontent.com/NarutoMonkey3508/WeeekOne/media-tmp/publisher/post.js' -OutFile "$dir\post.js"
if (-not (Test-Path "$dir\package.json")) { & npm init -y | Out-Null }
& npm install playwright@1 --no-audit --no-fund
Write-Host "4/5 Sign in: a normal Chrome window opens. Sign in to YouTube (WeeekOne) and Instagram (weeek.one) YOURSELF, close that Chrome window, then press Enter here." -ForegroundColor Yellow
& $node "$dir\post.js" --login
Write-Host "5/5 Scheduling daily runs at 17:05, 18:35, 19:20, 20:05..." -ForegroundColor Cyan
$action = New-ScheduledTaskAction -Execute $node -Argument "`"$dir\post.js`"" -WorkingDirectory $dir
$triggers = @('17:05','18:35','19:20','20:05') | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
$settings = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1)
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive
Register-ScheduledTask -TaskName 'WeeekOne publisher' -Action $action -Trigger $triggers -Settings $settings -Principal $principal -Force | Out-Null
Write-Host "Scheduled. Now posting YouTube video 4 with you watching (it asks before Publish)..." -ForegroundColor Green
& $node "$dir\post.js" --id yt-04 --confirm
Write-Host "All set. Log: $dir\log.txt  Screenshots: $dir\shots  To stop: Task Scheduler > 'WeeekOne publisher' > Disable." -ForegroundColor Green
