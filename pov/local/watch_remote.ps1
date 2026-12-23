# Poll the remote probe chain and print a wake sentinel when a stage finishes or the chain stalls.
param([int]$Interval = 300)
$seen = @{}
$stallReported = $false
$first = $true
while ($true) {
    $out = ssh 10.0.6.21 "cd /hc550x10rz2-01/tmp/ds-can-pov && cat logs/chain2.log logs/chain3.log logs/chain4.log logs/chain5.log logs/chain6.log logs/chain7.log logs/chain8.log 2>/dev/null; echo PROCS=`$(pgrep -fc '[p]ov.local.probe')" 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $out) { Start-Sleep $Interval; continue }
    $procs = 0
    foreach ($line in $out) {
        if ($line -match '^PROCS=(\d+)') { $procs = [int]$Matches[1]; continue }
        if ($line -match 'exit=|chain done' -and -not $seen.ContainsKey($line)) {
            $seen[$line] = $true
            if ($first) { continue }
            Write-Output ("AGENT_LOOP_WAKE_dspov {""event"":""" + $line.Replace('"', "'") + """}")
        }
    }
    if ($procs -eq 0 -and -not $stallReported) {
        $stallReported = $true
        Write-Output 'AGENT_LOOP_WAKE_dspov {"event":"no probe process running"}'
    }
    if ($procs -gt 0) { $stallReported = $false }
    $first = $false
    Start-Sleep $Interval
}
