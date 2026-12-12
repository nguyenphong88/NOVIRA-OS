param([switch]$VirtualClock,[ValidateSet('whpx','tcg')][string]$Accelerator = 'whpx', [switch]$DisableHpet,
      [ValidateRange(1,4)][int]$Vcpus=4)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qemuPath = Join-Path $projectRoot 'artifacts/toolchain/qemu/qemu-system-x86_64.exe'
$vmPath = Join-Path $projectRoot 'artifacts/vm'
if ((Get-NetTCPConnection -LocalPort 58241 -ErrorAction SilentlyContinue) -or
    (Get-CimInstance Win32_Process -Filter "Name='qemu-system-x86_64.exe'" | Where-Object { $_.ExecutablePath -eq $qemuPath -and $_.CommandLine -match '-name\s+customos-builder(?:\s|$)' })) {
    throw 'Project builder already running; inspect its QMP port and disk before starting another builder.'
}
foreach ($media in @('build.qcow2','seed.iso')) {
    if (!(Test-Path -LiteralPath (Join-Path $vmPath $media))) { throw "Missing $media" }
}
$accelOption = if ($Accelerator -eq 'tcg') { 'tcg,thread=multi' } else { 'whpx' }
$machineOption = if ($DisableHpet) { 'q35,hpet=off' } else { 'q35' }
$qemuArgs = @('-name','customos-builder','-machine',$machineOption,'-accel',$accelOption,'-cpu','qemu64',
    '-m','8192','-smp',"$Vcpus",'-display','none','-monitor','none',
    '-serial','file:serial.log','-qmp','tcp:127.0.0.1:58241,server=on,wait=off',
    '-drive','file=build.qcow2,if=virtio,format=qcow2',
    '-drive','file=seed.iso,media=cdrom,readonly=on',
    '-netdev','user,id=net0,hostfwd=tcp:127.0.0.1:58222-:22',
    '-device','virtio-net-pci,netdev=net0')
if ($VirtualClock) {
    $index = [array]::IndexOf($qemuArgs, '-accel') + 1
    if ($qemuArgs[$index] -notlike 'tcg*') { throw 'VirtualClock requires TCG' }
    $qemuArgs[$index] = 'tcg,thread=single'
    $qemuArgs += @('-icount','shift=auto,sleep=on')
}
$vmProcess = Start-Process -FilePath $qemuPath -ArgumentList $qemuArgs -WorkingDirectory $vmPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $vmPath 'qemu-stderr.log') -RedirectStandardOutput (Join-Path $vmPath 'qemu-stdout.log')
$vmProcess.Id | Set-Content (Join-Path $vmPath 'qemu.pid')
@{virtualClock=[bool]$VirtualClock;pid=$vmProcess.Id;accelerator=$Accelerator;machine=$machineOption;vcpus=$Vcpus;disk='build.qcow2';qmpPort=58241;sshPort=58222} | ConvertTo-Json | Set-Content (Join-Path $vmPath 'build-vm-config.json')
Write-Output "Project build VM PID $($vmProcess.Id); SSH 127.0.0.1:58222; serial artifacts/vm/serial.log"
