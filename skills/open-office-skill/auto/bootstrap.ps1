<#
.SYNOPSIS
    open-office-skill 一键引导初始化（Windows）。

.DESCRIPTION
    面向「机器上没有 Python / 没装依赖」的 Windows 用户：
      1) 优先复用本机已有 Python >= 3.10（py 启动器 → python → 官方安装目录兜底）；
      2) 否则从国内镜像（npmmirror，失败回退 GitHub）下载便携 Python 3.12
         （python-build-standalone，免安装、解压即用、无需管理员权限）；
      3) 调用 auto/init.py 安装四件套依赖（内置离线 wheel 优先，缺失走国内 pip 镜像），
         并生成 office-python.cmd / office-run.cmd 启动器。

.PARAMETER PythonVersion
    希望使用的 Python 版本（主.次），默认 3.12（与内置离线 wheel 一致）。

.PARAMETER Root
    便携 Python 安装根目录，默认 %USERPROFILE%\.sandbox-agent\runtime\open-office-skill\python-standalone。

.PARAMETER Mirror
    便携 Python 镜像根地址，默认 npmmirror，失败自动回退 GitHub。

.PARAMETER Release
    指定 python-build-standalone 发布号（默认自动发现最新可用）。

.PARAMETER NoInit
    只准备便携 Python，不执行 auto/init.py。

.PARAMETER DryRun
    只打印将执行的步骤，不下载。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1 -- --check-only
#>
# 手工解析参数：不声明 param()，避免 PowerShell 把 `--check-only` 之类透传参数
# 按位置绑定到本脚本自己的参数上（Windows 下无法在本机验证绑定行为，显式解析最稳）。
$PythonVersion = '3.12'
$Root = ''
$Release = ''
$Mirror = 'https://registry.npmmirror.com/-/binary/python-build-standalone'
$GitHubFallback = 'https://github.com/astral-sh/python-build-standalone/releases/download'
$NoInit = $false
$DryRun = $false
$ForwardArgs = @()
$ShowHelp = $false
$VersionExplicit = $false

$argList = @($args | ForEach-Object { "$_" })
for ($i = 0; $i -lt $argList.Count; $i++) {
    $a = $argList[$i]
    $next = if ($i + 1 -lt $argList.Count) { $argList[$i + 1] } else { $null }
    switch -Regex ($a) {
        '^-[hH]$|^--help$' { $ShowHelp = $true; continue }
        '^--?[Dd]ry[-_]?[Rr]un$' { $DryRun = $true; continue }
        '^--?[Nn]o[-_]?[Ii]nit$' { $NoInit = $true; continue }
        '^--?(python|PythonVersion)$' {
            if ($next) { $PythonVersion = $next; $VersionExplicit = $true; $i++ }
            continue
        }
        '^-{1,2}[Pp]ython=' { $PythonVersion = ($a -split '=', 2)[1]; $VersionExplicit = $true; continue }
        '^--?(root|Root)$' {
            if ($next) { $Root = $next; $i++ }
            continue
        }
        '^--?(release|Release)$' {
            if ($next) { $Release = $next; $i++ }
            continue
        }
        '^--?(mirror|Mirror)$' {
            if ($next) { $Mirror = $next; $i++ }
            continue
        }
        '^--$' { continue }
        default { $ForwardArgs += $a }
    }
}

if ($ShowHelp) {
    Write-Host 'open-office-skill 引导初始化（Windows）'
    Write-Host ''
    Write-Host '用法: powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1 [选项] [-- init.py 参数]'
    Write-Host ''
    Write-Host '选项:'
    Write-Host '  -DryRun                 只打印将执行的步骤，不下载'
    Write-Host '  -NoInit                 只准备便携 Python，不执行 auto/init.py'
    Write-Host '  -PythonVersion 3.12    指定便携 Python 版本（默认 3.12）'
    Write-Host '  -Root <dir>             便携 Python 安装根目录'
    Write-Host '  -Release <YYYYMMDD>     指定 python-build-standalone 发布号'
    Write-Host '  -Mirror <url>           镜像根地址（默认 npmmirror，失败回退 GitHub）'
    Write-Host '  -h, -Help               显示本帮助'
    Write-Host ''
    Write-Host '其余参数（如 --check-only / --force-online）原样透传给 auto/init.py。'
    exit 0
}

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }
# Windows PowerShell 5.1 默认 TLS 1.0，访问 npmmirror / GitHub 会握手失败
try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
} catch { }
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillRoot = Split-Path -Parent $ScriptDir

if ([string]::IsNullOrWhiteSpace($Root)) {
    $Root = Join-Path $env:USERPROFILE '.sandbox-agent\runtime\open-office-skill\python-standalone'
}
if (-not $VersionExplicit -and $env:OPEN_OFFICE_PY_VERSION) {
    $PythonVersion = $env:OPEN_OFFICE_PY_VERSION
}

# 选定的 Python：@{ Kind = 'py' | 'exe'; Args = @(); Path = '' }
$script:SelectedPython = $null

function Write-Log([string]$msg) { Write-Host $msg }
function Write-Err([string]$msg) { Write-Host $msg -ForegroundColor Red }

# --------------------------------------------------------------------------- #
# 平台检测：Windows x64 → x86_64-pc-windows-msvc；ARM64 → aarch64-pc-windows-msvc
# --------------------------------------------------------------------------- #
function Get-Triple {
    $arch = $env:PROCESSOR_ARCHITECTURE
    if ([string]::IsNullOrWhiteSpace($arch)) { $arch = 'AMD64' }
    switch ($arch.ToUpperInvariant()) {
        'AMD64' { return 'x86_64-pc-windows-msvc' }
        'ARM64' { return 'aarch64-pc-windows-msvc' }
        default { throw "当前架构不受支持: $arch（需要 x64 或 ARM64）" }
    }
}

function Get-PythonVersionString([string]$exe, [string[]]$preArgs) {
    try {
        $all = @()
        if ($preArgs) { $all += $preArgs }
        $all += @('-c', "import sys;print('%d.%d' % sys.version_info[:2])")
        $out = & $exe @all 2>$null
        if ($LASTEXITCODE -ne 0) { return $null }
        return "$out".Trim()
    } catch { return $null }
}

function Test-PythonOk([string]$ver) {
    if (-not $ver) { return $false }
    $ver = "$ver".Trim()
    $parts = $ver.Split('.')
    if ($parts.Count -lt 2) { return $false }
    $maj = 0; $min = 0
    if (-not [int]::TryParse($parts[0], [ref]$maj)) { return $false }
    if (-not [int]::TryParse($parts[1], [ref]$min)) { return $false }
    return ($maj -eq 3 -and $min -ge 10)
}

# --------------------------------------------------------------------------- #
# 查找本机可用 Python（>= 3.10），3.12 优先
# --------------------------------------------------------------------------- #
function Find-ExistingPython {
    # 1) py 启动器：精确指定 -3.x 优先
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        foreach ($minor in 12..10) {
            $ver = Get-PythonVersionString $pyLauncher.Source @("-3.$minor")
            if (Test-PythonOk $ver) {
                return @{ Kind = 'py'; Args = @("-3.$minor"); Path = $pyLauncher.Source; Label = "py -3.$minor (Python $ver)" }
            }
        }
    }

    # 2) PATH 上的 python3.x / python
    $names = @()
    foreach ($minor in 12..10) { $names += @("python3.$minor", "python$minor") }
    $names += @('python3', 'python')
    foreach ($name in ($names | Select-Object -Unique)) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if (-not $cmd) { continue }
        $ver = Get-PythonVersionString $cmd.Source @()
        if (Test-PythonOk $ver) {
            return @{ Kind = 'exe'; Args = @(); Path = $cmd.Source; Label = "$($cmd.Source) (Python $ver)" }
        }
    }

    # 3) 官方安装器 / 常见位置兜底（PATH 未必包含）
    $patterns = @()
    if ($env:LOCALAPPDATA) { $patterns += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python3*\python.exe') }
    if ($env:ProgramFiles) { $patterns += (Join-Path $env:ProgramFiles 'Python3*\python.exe') }
    $patterns += 'C:\Python3*\python.exe'
    $hits = @()
    foreach ($pat in $patterns) {
        $hits += @(Get-ChildItem -Path $pat -ErrorAction SilentlyContinue)
    }
    foreach ($hit in ($hits | Sort-Object FullName -Descending)) {
        $ver = Get-PythonVersionString $hit.FullName @()
        if (Test-PythonOk $ver) {
            return @{ Kind = 'exe'; Args = @(); Path = $hit.FullName; Label = "$($hit.FullName) (Python $ver)" }
        }
    }
    return $null
}

function Invoke-SelectedPython([string[]]$Arguments) {
    $py = $script:SelectedPython
    if (-not $py) { throw '尚未选定 Python 解释器' }
    $all = @()
    if ($py.Kind -eq 'py') { $all += $py.Args }
    # 去掉 PowerShell 可能附带的单引号残留（cmd 风格字符串）
    foreach ($a in $Arguments) {
        if ($null -eq $a) { continue }
        $all += ("$a".Trim("'"))
    }
    & $py.Path @all
}

# --------------------------------------------------------------------------- #
# 便携 Python（python-build-standalone）下载 / 解压
# --------------------------------------------------------------------------- #
function Get-MirrorJson([string]$url) {
    try {
        $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 60
        return $resp.Content
    } catch {
        return $null
    }
}

function Get-Releases {
    $content = Get-MirrorJson "$Mirror/"
    if (-not $content) { return @() }
    $found = [regex]::Matches($content, '"name"\s*:\s*"(\d+)/"')
    $rels = @()
    foreach ($m in $found) { $rels += $m.Groups[1].Value }
    return @($rels | Sort-Object -Descending | Select-Object -First 12)
}

function Select-Asset([string]$rel, [string]$triple) {
    $content = Get-MirrorJson "$Mirror/$rel/"
    if (-not $content) { return $null }
    $names = [regex]::Matches($content, '"name"\s*:\s*"([^"]*)"') | ForEach-Object { $_.Groups[1].Value }
    $pattern = "^cpython-$([regex]::Escape($PythonVersion))\.\d+\+$([regex]::Escape($rel))-$([regex]::Escape($triple))-install_only\.tar\.gz$"
    $matched = $names | Where-Object { $_ -match $pattern } | Sort-Object -Descending | Select-Object -First 1
    return $matched
}

function Resolve-ReleaseAndAsset([string]$triple) {
    if (-not [string]::IsNullOrWhiteSpace($Release)) {
        $asset = Select-Asset $Release $triple
        if (-not $asset) { throw "在 $Mirror/$Release/ 未找到适配 $triple 的 Python $PythonVersion 便携包" }
        return @{ Release = $Release; Asset = $asset }
    }
    $rels = @(Get-Releases)
    if ($rels.Count -eq 0) { throw "无法从镜像读取发布列表: $Mirror/" }
    foreach ($rel in $rels) {
        $asset = Select-Asset $rel $triple
        if ($asset) { return @{ Release = $rel; Asset = $asset } }
    }
    throw "未能在最近发布中找到适配 $triple 的 Python $PythonVersion 便携包"
}

function Download-File([string]$url, [string]$out) {
    # WebClient 比 Invoke-WebRequest 快很多（后者会把整个响应读进内存再落盘）
    $client = New-Object System.Net.WebClient
    try {
        $client.Headers.Add('User-Agent', 'open-office-skill-bootstrap')
        $client.DownloadFile($url, $out)
    } finally {
        $client.Dispose()
    }
}

function Prepare-PortablePython([string]$triple) {
    $resolved = Resolve-ReleaseAndAsset $triple
    $rel = $resolved.Release
    $asset = $resolved.Asset
    $targetDir = Join-Path $Root "$rel-$triple"
    $pyBin = Join-Path (Join-Path $targetDir 'python') 'python.exe'
    $readyMark = Join-Path $targetDir '.ready'

    if ((Test-Path $pyBin) -and (Test-Path $readyMark)) {
        Write-Log "[OK] 复用已下载的便携 Python: $pyBin"
        return $pyBin
    }

    $url = "$Mirror/$rel/$asset"
    $cacheDir = Join-Path $Root '.cache'
    New-Item -ItemType Directory -Force -Path $cacheDir | Out-Null
    $tarball = Join-Path $cacheDir $asset

    Write-Log "[INFO] 将下载便携 Python: $asset"
    Write-Log "[INFO] 来源: $url"
    if ($DryRun) {
        Write-Log "[DRY-RUN] 跳过实际下载/解压/初始化"
        return $null
    }

    $downloaded = $false
    try {
        Download-File $url $tarball
        $downloaded = $true
    } catch {
        Write-Log "[WARN] 镜像下载失败，回退 GitHub"
    }
    if (-not $downloaded) {
        Download-File "$GitHubFallback/$rel/$asset" $tarball
    }

    # 校验 sha256（镜像提供 .sha256 时）
    try {
        $shaFile = "$tarball.sha256"
        Download-File "$url.sha256" $shaFile
        if (Test-Path $shaFile) {
            $expected = ((Get-Content $shaFile -TotalCount 1) -split '\s+')[0].Trim()
            $actual = (Get-FileHash -Algorithm SHA256 $tarball).Hash.ToLowerInvariant()
            if ($expected -and ($expected.ToLowerInvariant() -ne $actual)) {
                Remove-Item -Force $tarball -ErrorAction SilentlyContinue
                throw "sha256 校验失败: $tarball"
            }
            Write-Log '[OK] sha256 校验通过'
        }
    } catch {
        Write-Log "[WARN] sha256 校验跳过/失败：$($_.Exception.Message)"
    }

    New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
    # Windows 10 1803+ 自带 tar.exe，可直接解压 .tar.gz
    $tarExe = Get-Command tar.exe -ErrorAction SilentlyContinue
    if (-not $tarExe) {
        throw '未找到 tar.exe（需要 Windows 10 1803+ 或手动解压便携 Python）'
    }
    & $tarExe.Source -xzf $tarball -C $targetDir
    if ($LASTEXITCODE -ne 0) { throw "解压失败: $tarball" }
    Set-Content -Path $readyMark -Value 'ok' -Encoding ASCII
    Write-Log "[OK] 便携 Python 已解压: $pyBin"
    return $pyBin
}

# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
try {
    $triple = Get-Triple
    Write-Log "[INFO] 平台: windows / arch=$($env:PROCESSOR_ARCHITECTURE)（构建目标 $triple）"

    $py = Find-ExistingPython
    if ($py) {
        Write-Log "[OK] 检测到本机 Python: $($py.Label)"
        $script:SelectedPython = $py
    } else {
        Write-Log '[INFO] 本机未找到 Python 3.10+，准备下载便携 Python'
        $portable = Prepare-PortablePython $triple
        if ($DryRun) {
            Write-Log "[DRY-RUN] 将执行: `"$portable`" `"$ScriptDir\init.py`" $($ForwardArgs -join ' ')"
            exit 0
        }
        $script:SelectedPython = @{ Kind = 'exe'; Args = @(); Path = $portable; Label = $portable }
    }

    if ($NoInit) {
        Write-Log '[DONE] 仅准备便携 Python（--NoInit），未执行依赖安装。'
        exit 0
    }

    Write-Log '[INFO] 执行 auto/init.py 安装依赖并生成启动器...'
    $initArgs = @("$ScriptDir\init.py") + $ForwardArgs
    Invoke-SelectedPython $initArgs
    $code = $LASTEXITCODE

    Write-Log ''
    if ($code -eq 0) {
        Write-Log '[DONE] 初始化完成。启动器位于:'
        Write-Log "  $env:USERPROFILE\AppData\Local\open-office-skill\bin"
        Write-Log '用法（新开终端后）：'
        Write-Log '  set "PATH=%USERPROFILE%\AppData\Local\open-office-skill\bin;%PATH%"'
        Write-Log '  office-python scripts\common\smoke.py'
        Write-Log '  office-python scripts\cli\office_cli.py --tool quickstart --params "{}"'
    } else {
        Write-Err "[ERROR] init.py 退出码 $code；可重试: powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1 -- --force-online"
    }
    exit $code
} catch {
    Write-Err "[ERROR] $($_.Exception.Message)"
    exit 1
}
