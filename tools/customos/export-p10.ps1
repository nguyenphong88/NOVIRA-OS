# Export only the local dev29 candidate and its verification records.
param([Parameter(Mandatory=$true)][string]$Python,[ValidateSet('r2','r3','r3b','r4','r5')][string]$Revision='r2',[ValidateRange(2,14)][int]$Run=2)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Push-Location $root
try {
    $Revision=$Revision.ToLowerInvariant()
    $name="NOVIRA-0.1-preview10-$Revision-cinnamon-amd64.iso"
    $stage=if ($Revision -ne 'r2') {"p10-$Revision-check"} else {'p10-check'}
    $dest="artifacts/customos/$name"
    $meta="artifacts/customos/novira-preview10-$Revision-meta"
    $sums='artifacts/customos/SHA256SUMS'
    if ((Test-Path $dest) -or (Test-Path "$dest.part") -or (Test-Path $meta) -or (Select-String -LiteralPath $sums -SimpleMatch $name)) { throw 'Existing candidate or partial export preserved' }
    $expected = @{2='r2';6='r3b';9='r4';10='r5';11='r5';12='r5';13='r5';14='r5'}
    if (!$expected.ContainsKey($Run)) { $expected[$Run]='r3' }
    if ($Revision -ne $expected[$Run]) {throw 'Revision and builder mismatch'}
    $builder=Get-Content "artifacts/qa/dev29-builder$Run.json" -Raw | ConvertFrom-Json
    $port=Get-NetTCPConnection -LocalPort 58222 -State Listen -LocalAddress 127.0.0.1
    if ($port.OwningProcess -ne $builder.pid -or $builder.disk -ne "dev29-builder$Run.qcow2") {throw 'Wrong builder'}
    $opts=@('-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile=artifacts/vm/known_hosts','-o','IdentitiesOnly=yes','-o','ServerAliveInterval=20','-i','artifacts/vm/build_ed25519','-P','58222')
    $vm='builder@127.0.0.1:'
    New-Item -ItemType Directory -Path $meta | Out-Null
    $sources=@("${vm}src/CustomOS/$name.sha256","${vm}src/CustomOS/build/customos/boot-records.txt","${vm}$stage/meta/filesystem.manifest*","${vm}$stage/*.log","${vm}$stage/smoke.ready")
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
