param([ValidateRange(1,14)][int]$Run=1,[switch]$VirtualClock,[switch]$Whpx)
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
    if ($Whpx -and ($VirtualClock -or !(Get-CimInstance Win32_ComputerSystem).HypervisorPresent)){throw 'WHPX unavailable or incompatible clock'}
    $base='../vm/build.qcow2'
    if ($Run -ge 3) {
        $base='dev29-builder2.qcow2'
        $prior=& "$tool/qemu-img.exe" info --output=json $base | ConvertFrom-Json
        if ($LASTEXITCODE -or $prior.format -ne 'qcow2' -or $prior.'backing-filename' -ne '../vm/build.qcow2' -or ((Get-Item $base).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected R2 image'}
    }
    if ($Run -eq 6) {
        $base='dev29-builder5.qcow2'
        $prior=& "$tool/qemu-img.exe" info --output=json $base | ConvertFrom-Json
        if ($LASTEXITCODE -or $prior.format -ne 'qcow2' -or $prior.'backing-filename' -ne 'dev29-builder2.qcow2' -or ((Get-Item $base).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Unexpected R3 image'}
    }
    # Both R4 and R5 branch directly from the R3B chain. Never reuse builder9.
    # Run 10 hit an early IO-APIC panic under WHPX. Keep that overlay for diagnosis.
    if ($Run -ge 9) {
        $base='dev29-builder6.qcow2'
        foreach ($n in 6,5) {
            $path="dev29-builder$n.qcow2"
            $expected=if ($n -eq 6) {'dev29-builder5.qcow2'} else {'dev29-builder2.qcow2'}
            $prior=& "$tool/qemu-img.exe" info --output=json $path | ConvertFrom-Json
            if ($LASTEXITCODE -or $prior.format -ne 'qcow2' -or $prior.'dirty-flag' -or $prior.'backing-filename' -ne $expected -or ((Get-Item $path).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Unexpected R3B chain'}
        }
    }
    if ($Run -ge 13) {
        # Preserve the prepared R5 inputs on the cleanly powered-off Linux guest.
        $base='dev29-builder12.qcow2'
        if ((Get-Item $base).Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Unexpected link'}
        $prior=& "$tool/qemu-img.exe" info --output=json $base | ConvertFrom-Json
        if ($LASTEXITCODE -or $prior.format -ne 'qcow2' -or $prior.'dirty-flag' -or $prior.'virtual-size' -ne 164GB -or $prior.'backing-filename' -ne 'dev29-builder6.qcow2') {throw 'Unexpected R5 parent'}
        & "$tool/qemu-img.exe" check -q -f qcow2 $base
        if ($LASTEXITCODE) {throw 'R5 image check failed'}
    }
    & "$tool/qemu-img.exe" create -f qcow2 -F qcow2 -b $base "$prefix.qcow2"
    if ($LASTEXITCODE){throw 'Overlay creation failed'}
    if ($Run -ge 3 -and $Run -lt 13) {
        & "$tool/qemu-img.exe" resize -f qcow2 "$prefix.qcow2" +28G
        if ($LASTEXITCODE){throw 'Failed to allocate R3 workspace'}
    }
    $vm=@('-name',$prefix,'-machine','q35,hpet=off','-cpu','qemu64','-smp','2','-m','8192',
        '-display','none','-monitor','none','-serial',"file:$prefix.log",'-qmp','tcp:127.0.0.1:58241,server=on,wait=off',
        '-drive',"file=$prefix.qcow2,format=qcow2,if=none,id=build",'-device','virtio-blk-pci,drive=build,serial=NVR29BUILD,bootindex=1',
        '-drive','file=../vm/seed.iso,format=raw,media=cdrom,readonly=on',
        '-netdev','user,id=net0,restrict=on,hostfwd=tcp:127.0.0.1:58222-:22','-device','virtio-net-pci,netdev=net0')
    # TCG with the host clock also lost timer interrupts in run 11.
    if ($Run -ge 12) { $vm[3]='q35' }
    if ($Whpx) {$vm+=@('-accel','whpx,kernel-irqchip=off')}
    elseif ($VirtualClock) {$vm+=@('-accel','tcg,thread=single','-icount','shift=auto,sleep=on')}
    else {$vm+=@('-accel','tcg,thread=multi')}
    $process=Start-Process -FilePath "$tool/qemu-system-x86_64.exe" -ArgumentList $vm -WorkingDirectory $qa -PassThru -WindowStyle Hidden -RedirectStandardError "$prefix-stderr.log"
    @{pid=$process.Id;disk="$prefix.qcow2";virtualClock=[bool]$VirtualClock;qmpPort=58241;sshPort=58222}|ConvertTo-Json|Set-Content "$prefix.json"
    Write-Output "$prefix PID $($process.Id)"
} finally {Pop-Location}
