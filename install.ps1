<#
.SYNOPSIS
    Installer otomatis JokiBos Master Skill (academic-writing) untuk Windows.
    Mendukung: Antigravity (#1), Claude (#2), DeepSeek (#3), Muse (#4), & Platform Lain.

.EXAMPLE
    .\install.ps1
    .\install.ps1 -Target antigravity
    .\install.ps1 -Target antigravity -CampusPreset undip-skripsi -Faculty "Fakultas Hukum" -Program "S1 Hukum"
    .\install.ps1 -Target all -CampusPreset ugm-skripsi
#>
[CmdletBinding()]
param(
    [ValidateSet("ask", "antigravity", "claude", "deepseek", "muse", "other", "all")]
    [string]$Target = "ask",
    [ValidateSet("", "undip-skripsi", "ui-skripsi", "itb-ta", "ugm-skripsi", "its-skripsi", "unpad-skripsi", "ub-skripsi", "unair-skripsi", "ipb-ppki", "telkom-ta", "skripsi-4433", "standard")]
    [string]$CampusPreset = "",
    [string]$Institution = "",
    [string]$Faculty = "",
    [string]$Program = "",
    [string]$Logo = "",
    [switch]$SkipCampusSetup,
    [switch]$SkipDeps,
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillSrc = Join-Path $RepoRoot "skills\academic-writing"
$ProfilePath = if ($env:ACADEMIC_PROFILE_PATH) { $env:ACADEMIC_PROFILE_PATH } else { Join-Path $HOME ".academic-writing-profile.json" }

$CampusCatalog = @(
    @{ key="1";  preset="undip-skripsi";  style="undip";   inst="Universitas Diponegoro";              note="(logo UNDIP bawaan tersedia)" },
    @{ key="2";  preset="ui-skripsi";     style="default"; inst="Universitas Indonesia";               note="" },
    @{ key="3";  preset="itb-ta";         style="default"; inst="Institut Teknologi Bandung";          note="" },
    @{ key="4";  preset="ugm-skripsi";    style="default"; inst="Universitas Gadjah Mada";             note="" },
    @{ key="5";  preset="its-skripsi";    style="default"; inst="Institut Teknologi Sepuluh Nopember"; note="" },
    @{ key="6";  preset="unpad-skripsi";  style="default"; inst="Universitas Padjadjaran";             note="" },
    @{ key="7";  preset="ub-skripsi";     style="default"; inst="Universitas Brawijaya";               note="" },
    @{ key="8";  preset="unair-skripsi";  style="default"; inst="Universitas Airlangga";               note="" },
    @{ key="9";  preset="ipb-ppki";       style="default"; inst="IPB University";                      note="" },
    @{ key="10"; preset="telkom-ta";      style="default"; inst="Telkom University";                   note="" },
    @{ key="11"; preset="skripsi-4433";   style="default"; inst="";                                    note="(Kampus lain / standar 4-4-3-3)" }
)

function Write-Header($msg) {
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "  $msg" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
}

function Copy-SkillClean($SourceDir, $DestDir) {
    if (Test-Path $DestDir) {
        Remove-Item -Path $DestDir -Recurse -Force
    }
    New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
    Get-ChildItem -Path $SourceDir -Recurse -Force | ForEach-Object {
        if ($_.FullName -match '\\__pycache__(\\|$)' -or $_.Extension -in @('.pyc', '.pyo')) {
            return
        }
        $rel = $_.FullName.Substring($SourceDir.Length).TrimStart('\')
        $targetPath = Join-Path $DestDir $rel
        if ($_.PSIsContainer) {
            New-Item -ItemType Directory -Path $targetPath -Force | Out-Null
        } else {
            New-Item -ItemType Directory -Path (Split-Path -Parent $targetPath) -Force | Out-Null
            Copy-Item -Path $_.FullName -Destination $targetPath -Force
        }
    }
}

function Install-Antigravity {
    $pluginDst = Join-Path $HOME ".gemini\config\plugins\jokibos-master-skill"
    if (Test-Path $pluginDst) {
        Remove-Item -Path $pluginDst -Recurse -Force
    }
    New-Item -ItemType Directory -Path (Join-Path $pluginDst "skills") -Force | Out-Null
    Copy-Item -Path (Join-Path $RepoRoot ".antigravity-plugin\plugin.json") -Destination (Join-Path $pluginDst "plugin.json") -Force
    if (Test-Path (Join-Path $RepoRoot "assets")) {
        Copy-Item -Path (Join-Path $RepoRoot "assets") -Destination (Join-Path $pluginDst "assets") -Recurse -Force
    }
    if (Test-Path (Join-Path $RepoRoot "README.md")) {
        Copy-Item -Path (Join-Path $RepoRoot "README.md") -Destination (Join-Path $pluginDst "README.md") -Force
    }
    Copy-SkillClean $SkillSrc (Join-Path $pluginDst "skills\academic-writing")
    Write-Host "[OK] Antigravity Plugin terpasang di: $pluginDst" -ForegroundColor Green

    $legacySkill = Join-Path $HOME ".gemini\config\skills\academic-writing"
    if (Test-Path $legacySkill) {
        Write-Host "[Info] Terdeteksi skill lama di $legacySkill (biarkan jika ingin tetap memakai versi lokal, atau hapus agar plugin baru menjadi sumber utama)." -ForegroundColor Yellow
    }
}

function Install-Claude {
    $dst = Join-Path $HOME ".claude\skills\academic-writing"
    Copy-SkillClean $SkillSrc $dst
    Write-Host "[OK] Claude Code Skill terpasang di: $dst" -ForegroundColor Green
    Write-Host "     -> Untuk Claude.ai / Claude Desktop, jalankan: py scripts\build_web_bundles.py" -ForegroundColor DarkGray
}

function Install-DeepSeek {
    $dst = Join-Path $HOME ".agents\skills\academic-writing"
    Copy-SkillClean $SkillSrc $dst
    Write-Host "[OK] DeepSeek / Open Agent Skill terpasang di: $dst" -ForegroundColor Green
    Write-Host "     -> Untuk DeepSeek Chat (Web/App/API), salin prompt dari: $(Join-Path $RepoRoot 'platforms\deepseek\SYSTEM_PROMPT.md')" -ForegroundColor DarkGray
}

function Install-Muse {
    $dstMuse = Join-Path $HOME ".config\muse\skills\academic-writing"
    $dstAgents = Join-Path $HOME ".agents\skills\academic-writing"
    Copy-SkillClean $SkillSrc $dstMuse
    Copy-SkillClean $SkillSrc $dstAgents
    Write-Host "[OK] Muse Code Skill terpasang di: $dstMuse" -ForegroundColor Green
}

function Install-OtherPlatforms {
    $targets = @(
        (Join-Path $HOME ".agents\skills\academic-writing"),
        (Join-Path $HOME ".cursor\skills\academic-writing"),
        (Join-Path $HOME ".codex\skills\academic-writing")
    )
    foreach ($t in $targets) {
        Copy-SkillClean $SkillSrc $t
    }
    Write-Host "[OK] Platform Lain (Cursor / Codex / Universal Agents) terpasang." -ForegroundColor Green
    Write-Host "     -> Untuk ChatGPT / Gemini Gems / Qwen / Web AI, salin prompt dari: $(Join-Path $RepoRoot 'platforms\universal\SYSTEM_PROMPT.md')" -ForegroundColor DarkGray
}

function Find-PythonCmd {
    $candidates = @(
        @{ cmd = "py"; args = @("-3") },
        @{ cmd = "python"; args = @() },
        @{ cmd = "python3"; args = @() }
    )
    foreach ($c in $candidates) {
        $found = Get-Command $c.cmd -ErrorAction SilentlyContinue
        if (-not $found) { continue }
        try {
            $verOut = & $c.cmd @($c.args + @("--version")) 2>&1
            if ($LASTEXITCODE -eq 0 -and ($verOut -match "Python 3\.")) {
                return $c
            }
        } catch {}
    }
    return $null
}

function Save-CampusProfile($PresetId, $CoverStyle, $InstName, $FacName, $ProgName, $LogoFile) {
    $parentDir = Split-Path -Parent $ProfilePath
    if ($parentDir -and -not (Test-Path $parentDir)) {
        New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
    }
    $profileObj = [ordered]@{
        campus_preset = $PresetId
        cover_style   = $CoverStyle
        institution   = $InstName.Trim()
        faculty       = $FacName.Trim()
        program       = $ProgName.Trim()
        logo          = $LogoFile.Trim()
    }
    $jsonText = $profileObj | ConvertTo-Json -Depth 3
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($ProfilePath, $jsonText + "`n", $utf8NoBom)
    Write-Host "[OK] Profil kampus ($PresetId) disimpan secara lokal di: $ProfilePath" -ForegroundColor Green
    Write-Host "     (Aman: file ini berada di folder HOME kamu, tidak pernah ikut masuk GitHub.)" -ForegroundColor DarkGray
}

function Run-CampusOnboarding {
    # Mode non-interaktif (dipanggil otomatis oleh AI agent lewat -CampusPreset)
    if (-not [string]::IsNullOrWhiteSpace($CampusPreset)) {
        $matched = $CampusCatalog | Where-Object { $_.preset -eq $CampusPreset } | Select-Object -First 1
        $effStyle = if ($CampusPreset -eq "undip-skripsi") { "undip" } else { "default" }
        $effInst = if (-not [string]::IsNullOrWhiteSpace($Institution)) { $Institution } elseif ($matched) { $matched.inst } else { "" }
        Save-CampusProfile $CampusPreset $effStyle $effInst $Faculty $Program $Logo
        return
    }

    Write-Header "Setup Awal Kampus (Tersimpan Lokal di Komputer Ini Saja)"
    Write-Host "Kamu kuliah di kampus mana? Pilih nomor preset format margin & sampul:" -ForegroundColor White
    foreach ($c in $CampusCatalog) {
        $label = if ($c.inst) { $c.inst } else { "Kampus Lain" }
        Write-Host ("  [{0,2}] {1} {2}" -f $c.key, $label, $c.note)
    }

    $choice = Read-Host "Pilih nomor (1-11, tekan Enter untuk lewati)"
    if ([string]::IsNullOrWhiteSpace($choice)) {
        Write-Host "[Info] Setup kampus dilewati (AI akan menanyakannya saat kamu mulai chat pertama kali)." -ForegroundColor Yellow
        return
    }

    $selected = $CampusCatalog | Where-Object { $_.key -eq $choice.Trim() } | Select-Object -First 1
    if (-not $selected) {
        Write-Host "[Info] Pilihan tidak dikenal, menggunakan standar skripsi-4433." -ForegroundColor Yellow
        $selected = $CampusCatalog[-1]
    }

    $instName = $selected.inst
    if (-not $instName) {
        $instName = Read-Host "Ketik nama kampusmu (opsional, Enter untuk kosong)"
    }
    $facInput = Read-Host "Nama Fakultas (opsional, Enter untuk lewati)"
    $progInput = Read-Host "Nama Program Studi (opsional, Enter untuk lewati)"
    $logoInput = ""
    if ($selected.preset -ne "undip-skripsi") {
        $logoInput = Read-Host "Path file logo kampus .png jika ada (opsional, Enter untuk lewati)"
    }

    Save-CampusProfile $selected.preset $selected.style $instName $facInput $progInput $logoInput
}

# ==============================================================================
# MAIN
# ==============================================================================
Write-Header "JokiBos Master Skill — Multi-Platform Auto Installer"

if (-not (Test-Path (Join-Path $SkillSrc "SKILL.md"))) {
    throw "Folder skills\academic-writing\SKILL.md tidak ditemukan. Jalankan script ini dari root repo jokibos-master-skill."
}

if ($Target -eq "ask") {
    Write-Host "Pilih platform AI yang ingin dipasangi skill:" -ForegroundColor White
    Write-Host "  [1] Antigravity               (Prioritas #1 - Rekomendasi)"
    Write-Host "  [2] Claude Code               (Prioritas #2)"
    Write-Host "  [3] DeepSeek / Agen Universal (Prioritas #3)"
    Write-Host "  [4] Muse Code                 (Prioritas #4)"
    Write-Host "  [5] Platform Lain             (Cursor, Codex, Windsurf, Universal)"
    Write-Host "  [6] SEMUA PLATFORM SEKALIGUS  (Antigravity + Claude + DeepSeek + Muse + Lainnya)"
    $pick = Read-Host "Pilih nomor (1-6, default = 1)"
    switch ($pick.Trim()) {
        ""  { $Target = "antigravity" }
        "1" { $Target = "antigravity" }
        "2" { $Target = "claude" }
        "3" { $Target = "deepseek" }
        "4" { $Target = "muse" }
        "5" { $Target = "other" }
        "6" { $Target = "all" }
        default { $Target = "antigravity" }
    }
}

Write-Header "Langkah 1/3 — Memasang Skill ($Target)"
switch ($Target) {
    "antigravity" { Install-Antigravity }
    "claude"      { Install-Claude }
    "deepseek"    { Install-DeepSeek }
    "muse"        { Install-Muse }
    "other"       { Install-OtherPlatforms }
    "all" {
        Install-Antigravity
        Install-Claude
        Install-DeepSeek
        Install-Muse
        Install-OtherPlatforms
    }
}

if (-not $SkipCampusSetup) {
    Run-CampusOnboarding
}

Write-Header "Langkah 2/3 — Dependensi Python & Microsoft Word / LibreOffice"
$pyInfo = Find-PythonCmd
if (-not $pyInfo) {
    Write-Host "[Warning] Python 3 belum terpasang di komputer ini." -ForegroundColor Yellow
    Write-Host "          Install Python 3.10+ dari https://www.python.org/downloads/ (centang 'Add Python to PATH')," -ForegroundColor Yellow
    Write-Host "          lalu jalankan: pip install -r requirements.txt" -ForegroundColor Yellow
} else {
    Write-Host "[OK] Python ditemukan: $($pyInfo.cmd) $($pyInfo.args -join ' ')" -ForegroundColor Green
    if (-not $SkipDeps) {
        $reqFile = Join-Path $RepoRoot "requirements.txt"
        Write-Host "Menginstal paket Python dari requirements.txt..." -ForegroundColor Cyan
        & $pyInfo.cmd @($pyInfo.args + @("-m", "pip", "install", "--upgrade", "-r", $reqFile))
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] Semua library Python berhasil terpasang." -ForegroundColor Green
        } else {
            Write-Host "[Warning] Sebagian instalasi pip gagal. Coba jalankan manual: $($pyInfo.cmd) -m pip install -r requirements.txt" -ForegroundColor Yellow
        }
    }

    if (-not $SkipTests) {
        Write-Header "Langkah 3/3 — Verifikasi Otomatis Skrip Skill"
        $scriptsDir = Join-Path $SkillSrc "scripts"
        $checks = @(
            @{ file = "periksa.py";     flag = "--tes" },
            @{ file = "openalex.py";    flag = "--tes" },
            @{ file = "bedah_tugas.py"; flag = "--tes" },
            @{ file = "metrik.py";      flag = "--help" },
            @{ file = "export_docx.py"; flag = "--list-presets" }
        )
        foreach ($c in $checks) {
            Write-Host "Menguji $($c.file) $($c.flag) ..." -NoNewline
            $out = & $pyInfo.cmd @($pyInfo.args + @("-B", (Join-Path $scriptsDir $c.file), $c.flag)) 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Host " LULUS" -ForegroundColor Green
            } else {
                Write-Host " GAGAL" -ForegroundColor Red
                Write-Host ($out | Out-String) -ForegroundColor DarkGray
            }
        }
    }
}

Write-Header "Selesai! JokiBos Master Skill Siap Dipakai"
Write-Host "Cara pakai:" -ForegroundColor White
Write-Host "  - Di Antigravity / Claude Code : langsung ketik /academic-writing di chat baru (tanpa perlu restart)."
Write-Host "  - Di DeepSeek Web / ChatGPT    : salin isi platforms\deepseek\SYSTEM_PROMPT.md atau platforms\universal\SYSTEM_PROMPT.md."
Write-Host "  - Untuk update di masa depan   : jalankan 'git pull' di folder ini lalu jalankan '.\install.ps1' lagi."
