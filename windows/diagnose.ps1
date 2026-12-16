# UIM/SID 0.7.0 - read-only diagnostics / diagnostico somente leitura
param([switch]$NetworkSnapshot)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$checks = @()
foreach ($channel in @('Security','System')) {
    try {
        $null = Get-WinEvent -ListLog $channel -ErrorAction Stop
        try { $null = Get-WinEvent -LogName $channel -MaxEvents 1 -ErrorAction Stop }
        catch { if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') { throw } }
        $checks += @{channel=$channel;readable=$true}
    } catch { $checks += @{channel=$channel;readable=$false} }
}
$files = @('core/uim.py','windows/sensor.ps1','windows/diagnose.ps1','policy/default.json')
$hashes = @()
foreach ($file in $files) {
    try { $hashes += @{file=$file;sha256=(Get-FileHash -LiteralPath (Join-Path $root $file) -Algorithm SHA256).Hash.ToLowerInvariant()} }
    catch { $hashes += @{file=$file;sha256=$null} }
}
$gitState = 'unavailable'
if (Get-Command git -ErrorAction SilentlyContinue) {
    $inside = & git -C $root rev-parse --is-inside-work-tree 2>$null
    if ($LASTEXITCODE -eq 0 -and $inside -eq 'true') {
        $changes = @(& git -C $root status --porcelain -- core windows policy 2>$null)
        if ($LASTEXITCODE -eq 0) { $gitState = if ($changes.Count) {'modified'} else {'clean'} }
    }
}
$network = $null
if ($NetworkSnapshot) {
    try {
        $count = (Get-NetTCPConnection -State Established -ErrorAction Stop | Measure-Object).Count
        $network = @{status='observed';established_tcp=$count}
    } catch { $network = @{status='unavailable_or_empty';established_tcp=$null} }
}
$p = Get-Process -Id $PID
[ordered]@{
    schema='uim.diagnostic.v1';version='0.7.0';mode='observe';action='none'
    channels=$checks;sha256_fingerprints=$hashes;git_worktree=$gitState
    diagnostic_process=@{working_set_bytes=$p.WorkingSet64;cpu_seconds=$p.CPU;scope='powershell_host_only'}
    network_snapshot=$network
    message=@{en='Read-only diagnostics; fingerprints are not signature verification.';'pt-BR'='Diagnostico somente leitura; hashes nao verificam assinatura.'}
} | ConvertTo-Json -Depth 6
