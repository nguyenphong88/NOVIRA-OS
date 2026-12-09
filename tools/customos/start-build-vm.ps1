param([ValidateSet('whpx','tcg')][string]$Accelerator = 'whpx')
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qemuPath = Join-Path $projectRoot 'artifacts/toolchain/qemu/qemu-system-x86_64.exe'
$vmPath = Join-Path $projectRoot 'artifacts/vm'
if (Get-Process qemu-system-x86_64 -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $qemuPath }) {
    throw 'Project QEMU already running; inspect artifacts/vm before starting another VM.'
}
foreach ($media in @('build.qcow2','seed.iso')) {
    if (!(Test-Path -LiteralPath (Join-Path $vmPath $media))) { throw "Missing $media" }
}
$accelOption = if ($Accelerator -eq 'tcg') { 'tcg,thread=multi' } else { 'whpx' }
$qemuArgs = @('-name','customos-builder','-machine','q35','-accel',$accelOption,'-cpu','qemu64',
    '-m','8192','-smp','4','-display','none','-monitor','none',
    '-serial','file:serial.log','-qmp','tcp:127.0.0.1:58241,server=on,wait=off',
    '-drive','file=build.qcow2,if=virtio,format=qcow2',
    '-drive','file=seed.iso,media=cdrom,readonly=on',
    '-netdev','user,id=net0,hostfwd=tcp:127.0.0.1:58222-:22',
    '-device','virtio-net-pci,netdev=net0')
$vmProcess = Start-Process -FilePath $qemuPath -ArgumentList $qemuArgs -WorkingDirectory $vmPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $vmPath 'qemu-stderr.log') -RedirectStandardOutput (Join-Path $vmPath 'qemu-stdout.log')
$vmProcess.Id | Set-Content (Join-Path $vmPath 'qemu.pid')
Write-Output "Project build VM PID $($vmProcess.Id); SSH 127.0.0.1:58222; serial artifacts/vm/serial.log"
