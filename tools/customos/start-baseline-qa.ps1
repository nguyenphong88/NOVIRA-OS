param(
    [ValidateSet('bios','uefi')][string]$Firmware = 'bios',
    [ValidateSet('live','installed')][string]$Boot = 'live',
    [ValidateSet('tcg','whpx')][string]$Accelerator = 'tcg'
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$isoPath = Join-Path $projectRoot 'artifacts/baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso'
$qaPath = Join-Path $projectRoot 'artifacts/qa'
$qemuDirectory = Join-Path $projectRoot 'artifacts/toolchain/qemu'
$port = if ($Firmware -eq 'bios') { 58242 } else { 58243 }
if (Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue) { throw "QA QMP port $port is occupied" }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $isoPath).Hash.ToLowerInvariant() -ne 'dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91') {
    throw 'Baseline ISO digest mismatch or incomplete transfer'
}
New-Item -ItemType Directory -Force $qaPath | Out-Null
$diskName = "baseline-$Firmware-install.qcow2"
$diskPath = Join-Path $qaPath $diskName
if (!(Test-Path -LiteralPath $diskPath)) {
    if ($Boot -eq 'installed') { throw 'No existing installation disk' }
    & (Join-Path $qemuDirectory 'qemu-img.exe') create -f qcow2 $diskPath 64G
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create QA virtual disk' }
}
$accelOption = if ($Accelerator -eq 'tcg') { 'tcg,thread=multi' } else { 'whpx' }
$qemuArgs = @('-name',"customos-baseline-$Firmware",'-machine','q35','-accel',$accelOption,
    '-cpu','qemu64','-m','4096','-smp','2','-vga','std','-display','none','-monitor','none',
    '-serial',"file:baseline-$Firmware-serial.log",'-qmp',"tcp:127.0.0.1:$port,server=on,wait=off",
    '-drive',"file=$diskName,if=virtio,format=qcow2",'-nic','none')
if ($Boot -eq 'live') {
    $qemuArgs += @('-drive','file=../baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso,media=cdrom,readonly=on','-boot','order=d')
} else { $qemuArgs += @('-boot','order=c') }
if ($Firmware -eq 'uefi') {
    $varsName = 'baseline-uefi-vars.fd'
    if (!(Test-Path -LiteralPath (Join-Path $qaPath $varsName))) {
        Copy-Item -LiteralPath (Join-Path $qemuDirectory 'share/edk2-i386-vars.fd') -Destination (Join-Path $qaPath $varsName)
    }
    $qemuArgs += @('-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
        '-drive',"if=pflash,format=raw,unit=1,file=$varsName")
}
$vmProcess = Start-Process -FilePath (Join-Path $qemuDirectory 'qemu-system-x86_64.exe') -ArgumentList $qemuArgs -WorkingDirectory $qaPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $qaPath "baseline-$Firmware-stderr.log") -RedirectStandardOutput (Join-Path $qaPath "baseline-$Firmware-stdout.log")
$vmProcess.Id | Set-Content (Join-Path $qaPath "baseline-$Firmware.pid")
@{ firmware=$Firmware; boot=$Boot; accelerator=$Accelerator; cpu='qemu64'; vcpus=2; memoryMiB=4096; network='none'; disk=$diskName; qmpPort=$port; pid=$vmProcess.Id; isoSha256='dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91' } | ConvertTo-Json | Set-Content (Join-Path $qaPath "baseline-$Firmware-config.json")
Write-Output "Started offline $Firmware baseline QA PID $($vmProcess.Id), QMP $port, named 64 GiB virtual disk $diskName"
