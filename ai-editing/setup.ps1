# Cài Remotion + Whisper + FFmpeg vào dự án AI Editing (Windows 10/11).
#   powershell -ExecutionPolicy Bypass -File setup.ps1 [-Target "D:\AI Editing"]
# Mọi thứ nằm trong <Target>\video-tools, không sửa file sẵn có của dự án.
param([string]$Target)
$ErrorActionPreference = 'Stop'

function Update-Path {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Assert-Exit([string]$What) {
    if ($LASTEXITCODE -ne 0) { throw "$What thất bại (mã $LASTEXITCODE)" }
}
function Install-App([string]$Name, [string]$Id, [scriptblock]$Test) {
    if (& $Test) { Write-Host "[có sẵn] $Name"; return }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "Thiếu $Name và máy không có winget. Hãy cài 'App Installer' từ Microsoft Store rồi chạy lại."
    }
    Write-Host "[cài]    $Name"
    winget install --id $Id -e --source winget --accept-source-agreements --accept-package-agreements
    Update-Path
    if (-not (& $Test)) { throw "Đã cài $Name nhưng chưa nhận ra. Hãy mở cửa sổ PowerShell mới rồi chạy lại." }
}

# 1. Tìm thư mục dự án
if (-not $Target) {
    $found = @(Get-ChildItem 'D:\' -Directory -Depth 2 -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^AI[ _-]?Editing$' })
    if ($found.Count -ne 1) {
        $found | ForEach-Object { Write-Host "  $($_.FullName)" }
        throw "Tìm thấy $($found.Count) thư mục 'AI Editing' trên ổ D. Hãy chỉ rõ bằng -Target `"D:\...`""
    }
    $Target = $found[0].FullName
}
if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Không có thư mục: $Target" }
$dest = Join-Path (Resolve-Path -LiteralPath $Target).ProviderPath 'video-tools'
Write-Host "Cài vào: $dest"

# 2. Phần mềm nền
Install-App 'Node.js (>= 18)' 'OpenJS.NodeJS.LTS' {
    (Get-Command node -ErrorAction SilentlyContinue) -and [int]((node -v) -replace '^v(\d+).*', '$1') -ge 18
}
Install-App 'Python 3.12' 'Python.Python.3.12' {
    (Get-Command py -ErrorAction SilentlyContinue) -and ((py --list | Out-String) -match '3\.12')
}
Install-App 'FFmpeg' 'Gyan.FFmpeg' {
    (Get-Command ffmpeg -ErrorAction SilentlyContinue) -and (Get-Command ffprobe -ErrorAction SilentlyContinue)
}
Install-App 'Visual C++ Runtime' 'Microsoft.VCRedist.2015+.x64' {
    Test-Path (Join-Path $env:SystemRoot 'System32\vcruntime140_1.dll')
}

# 3. Chép bộ công cụ
if ($PSScriptRoot -ne $dest) {
    if ((Test-Path -LiteralPath $dest) -and (Get-ChildItem -LiteralPath $dest -Force)) {
        throw "$dest đã có nội dung. Để cài lại, chạy setup.ps1 nằm trong chính thư mục đó."
    }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Get-ChildItem -LiteralPath $PSScriptRoot -Force |
        Where-Object { $_.Name -notin 'node_modules', '.venv', 'models', 'out' } |
        Copy-Item -Destination $dest -Recurse
}

# 4. Thư viện của dự án
Push-Location -LiteralPath $dest
try {
    npm.cmd ci; Assert-Exit 'npm ci'
    if (-not (Test-Path '.venv\Scripts\python.exe')) { py -3.12 -m venv .venv; Assert-Exit 'Tạo .venv' }
    & '.venv\Scripts\python.exe' -m pip install -r requirements.txt; Assert-Exit 'Cài Whisper'
    npx.cmd remotion browser ensure; Assert-Exit 'Tải Chrome cho Remotion'
    # 5. Kiểm tra toàn tuyến
    npm.cmd run verify; Assert-Exit 'Kiểm tra'
} finally {
    Pop-Location
}
Write-Host "`nXong. Xem cách dùng trong $dest\README.md" -ForegroundColor Green
