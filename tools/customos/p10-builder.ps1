param([ValidateRange(1,9)][int]$Run=1,[switch]$VirtualClock)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qa=Join-Path $root 'artifacts/qa'
$tool=Join-Path $root 'artifacts/toolchain/qemu'
$prefix="dev29-builder$Run"
Push-Location $qa
try {
    if (Get-NetTCPConnection -LocalPort 58241,58222 -State Listen -ErrorAction SilentlyContinue){throw 'Builder busy'}
    if ((Test-Path "$prefix.qcow2") -or (Test-Path "$prefix.json")){throw 'Preserve existing QA run'}
    $info=& "$tool/qemu-img.exe" info --output=json ../vm/build.qcow2 | ConvertFrom-Json
    if ($LASTEXITCODE -or $info.format -ne 'qcow2' -or $info.'backing-filename' -ne (Resolve-Path ../vm/ubuntu-24.04-server-cloudimg-amd64.img).Path -or ((Get-Item ../vm/build.qcow2).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected build image'}
    & "$tool/qemu-img.exe" create -f qcow2 -F qcow2 -b ../vm/build.qcow2 "$prefix.qcow2"
    if ($LASTEXITCODE){throw 'Overlay creation failed'}
    $vm=@('-name',$prefix,'-machine','q35,hpet=off','-cpu','qemu64','-smp','2','-m','8192',
        '-display','none','-monitor','none','-serial',"file:$prefix.log",'-qmp','tcp:127.0.0.1:58241,server=on,wait=off',
        '-drive',"file=$prefix.qcow2,format=qcow2,if=none,id=build",'-device','virtio-blk-pci,drive=build,serial=NVR29BUILD,bootindex=1',
        '-drive','file=../vm/seed.iso,format=raw,media=cdrom,readonly=on',
        '-netdev','user,id=net0,restrict=on,hostfwd=tcp:127.0.0.1:58222-:22','-device','virtio-net-pci,netdev=net0')
    if ($VirtualClock) {$vm+=@('-accel','tcg,thread=single','-icount','shift=auto,sleep=on')}
    else {$vm+=@('-accel','tcg,thread=multi')}
    $process=Start-Process -FilePath "$tool/qemu-system-x86_64.exe" -ArgumentList $vm -WorkingDirectory $qa -PassThru -WindowStyle Hidden -RedirectStandardError "$prefix-stderr.log"
    @{pid=$process.Id;disk="$prefix.qcow2";virtualClock=[bool]$VirtualClock;qmpPort=58241;sshPort=58222}|ConvertTo-Json|Set-Content "$prefix.json"
    Write-Output "$prefix PID $($process.Id)"
} finally {Pop-Location}
