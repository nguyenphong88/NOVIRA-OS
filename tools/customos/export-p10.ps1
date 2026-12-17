# Export only the local dev29 candidate and its verification records.
param([Parameter(Mandatory=$true)][string]$Python)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Push-Location $root
try {
    $name='NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso'
    $dest="artifacts/customos/$name"
    $meta='artifacts/customos/novira-preview10-r2-meta'
    $sums='artifacts/customos/SHA256SUMS'
    if ((Test-Path $dest) -or (Test-Path "$dest.part") -or (Test-Path $meta) -or (Select-String -LiteralPath $sums -SimpleMatch $name)) { throw 'Existing candidate or partial export preserved' }
    $builder=Get-Content artifacts/qa/dev29-builder2.json -Raw | ConvertFrom-Json
    $port=Get-NetTCPConnection -LocalPort 58222 -State Listen -LocalAddress 127.0.0.1
    if ($port.OwningProcess -ne $builder.pid -or $builder.disk -ne 'dev29-builder2.qcow2') {throw 'Wrong builder'}
    $opts=@('-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile=artifacts/vm/known_hosts','-o','IdentitiesOnly=yes','-o','ServerAliveInterval=20','-i','artifacts/vm/build_ed25519','-P','58222')
    $vm='builder@127.0.0.1:'
    New-Item -ItemType Directory -Path $meta | Out-Null
    $sources=@("${vm}src/CustomOS/$name.sha256","${vm}src/CustomOS/build/customos/boot-records.txt","${vm}p10-check/meta/filesystem.manifest*","${vm}p10-check/*.log","${vm}p10-check/smoke.ready")
    & scp @opts @sources "$meta/"
    if ($LASTEXITCODE -or (Get-Content "$meta/media.log" -Tail 1) -ne 'MEDIA_CHECK_OK') {throw 'Media validation required'}
    $sum=(Get-Content "$meta/$name.sha256" -Raw).Trim()
    if ($sum -cnotmatch ('^[a-f0-9]{64}  '+[regex]::Escape($name)+'$')) {throw 'Unexpected SHA record'}
    & scp @opts "${vm}src/CustomOS/$name" "$dest.part"
    if ($LASTEXITCODE -or (Get-FileHash -LiteralPath "$dest.part" -Algorithm SHA256).Hash -ne $sum.Substring(0,64)) {throw 'ISO copy mismatch'}
    Move-Item -LiteralPath "$dest.part" -Destination $dest
    Add-Content -LiteralPath $sums -Value $sum -Encoding ascii
    & $Python -B tools/customos/verify-dev-iso.py --iso-name $name --expected-meta $meta
    if ($LASTEXITCODE) {throw 'Metadata verification failed. Do not distribute.'}
} finally {Pop-Location}
