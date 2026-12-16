# UIM/SID 0.6.5 - Windows event reader / Leitor de eventos Windows
# Read-only, no configuration changes / Somente leitura, sem alterar configuracoes.
param(
    [ValidateRange(2,60)][int]$PollSeconds = 5,
    [switch]$Once
)
$ErrorActionPreference = 'Stop'
$channels = @('Security','System')
$cursor = @{}
$failed = @{}
$lastHeartbeat = [datetime]::MinValue
function Emit([hashtable]$Event) {
    $Event.schema = 'uim.event.v1'
    $Event | ConvertTo-Json -Compress -Depth 4
}
function Status([string]$Channel,[string]$Status) {
    Emit @{type='sensor.status';channel=$Channel;status=$Status}
}
function Read-Events([string]$Channel,[string]$XPath,[int]$Limit,[switch]$Oldest) {
    try {
        if ($Oldest) {
            Get-WinEvent -LogName $Channel -FilterXPath $XPath -Oldest -MaxEvents $Limit -ErrorAction Stop
        } else {
            Get-WinEvent -LogName $Channel -FilterXPath $XPath -MaxEvents $Limit -ErrorAction Stop
        }
    } catch {
        if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') { throw }
    }
}
function Normalize($Record,[string]$Channel) {
    $id = [int]$Record.Id
    if ($Channel -eq 'Security' -and $Record.ProviderName -eq 'Microsoft-Windows-Security-Auditing') {
        if ($id -eq 4625) {
            $xml = [xml]$Record.ToXml()
            $ip = $null
            foreach ($field in $xml.Event.EventData.Data) {
                if ($field.Name -eq 'IpAddress') { $ip = [string]$field.'#text'; break }
            }
            Emit @{type='auth.failure';source=$ip;event_id=$id}
        } elseif ($id -in @(4946,4947,4948)) {
            Emit @{type='firewall.change';event_id=$id}
        }
    }
    if ($Channel -eq 'Security' -and $id -eq 1102 -and $Record.ProviderName -eq 'Microsoft-Windows-Eventlog') {
        Emit @{type='audit.clear';event_id=$id}
    }
    if ($Channel -eq 'System' -and $Record.ProviderName -eq 'Service Control Manager' -and $id -in @(7040,7045)) {
        Emit @{type='service.change';event_id=$id}
    }
}
do {
    foreach ($channel in $channels) {
        try {
            # Establish current range; do not replay history / Sem reprocessar historico.
            $last = @(Read-Events $channel '*' 1)
            $high = if ($last.Count) { [long]$last[0].RecordId } else { [long]0 }
            if (-not $cursor.ContainsKey($channel)) {
                $cursor[$channel] = $high
                Status $channel 'ready'
                if ($failed[$channel]) { Status $channel 'recovered'; Status $channel 'gap' }
                $failed[$channel] = $false
                continue
            }
            if ($failed[$channel]) {
                Status $channel 'recovered'
                Status $channel 'gap'
                $failed[$channel] = $false
            }
            $low = @(Read-Events $channel '*' 1 -Oldest)
            if ($high -lt $cursor[$channel]) {
                Status $channel 'gap'
                $cursor[$channel] = if ($low.Count) { [long]$low[0].RecordId - 1 } else { [long]0 }
            } elseif ($low.Count -and [long]$low[0].RecordId -gt ($cursor[$channel] + 1)) {
                Status $channel 'gap'
                $cursor[$channel] = [long]$low[0].RecordId - 1
            }
            if ($high -le $cursor[$channel]) { continue }
            $ids = if ($channel -eq 'Security') { 'EventID=4625 or EventID=4946 or EventID=4947 or EventID=4948 or EventID=1102' } else { 'EventID=7040 or EventID=7045' }
            $xpath = "*[System[(EventRecordID > $($cursor[$channel])) and (EventRecordID <= $high) and ($ids)]]"
            $batch = @(Read-Events $channel $xpath 128 -Oldest)
            foreach ($record in $batch) {
                try { Normalize $record $channel } catch { Status $channel 'gap' }
                $cursor[$channel] = [long]$record.RecordId
            }
            if ($batch.Count -lt 128) { $cursor[$channel] = $high }
        } catch {
            if (-not $failed[$channel]) { Status $channel 'unavailable' }
            $failed[$channel] = $true
        }
    }
    if (([datetime]::UtcNow - $lastHeartbeat).TotalSeconds -ge 60) {
        Emit @{type='sensor.heartbeat'}
        $lastHeartbeat = [datetime]::UtcNow
    }
    if (-not $Once) { Start-Sleep -Seconds $PollSeconds }
} while (-not $Once)
