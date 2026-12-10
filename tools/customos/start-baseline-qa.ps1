param(
    [ValidateSet('bios','uefi')][string]$Firmware = 'bios',
    [ValidateSet('live','installed')][string]$Boot = 'live',
    [ValidateSet('tcg','whpx')][string]$Accelerator = 'tcg',
    [switch]$DebugConsole,
    [switch]$SerialSocket,
    [switch]$Integration,
    [string]$PackageMedia,
    [switch]$Paused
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
foreach ($previous in @("baseline-$Firmware-serial.log", "baseline-$Firmware-stderr.log", "baseline-$Firmware-config.json")) {
    $previousPath = Join-Path $qaPath $previous
    if (Test-Path -LiteralPath $previousPath) { Copy-Item -LiteralPath $previousPath -Destination "$previousPath.$(Get-Date -Format yyyyMMddTHHmmss).prior" }
}
if ($DebugConsole -and ($Firmware -ne 'bios' -or $Boot -ne 'live')) { throw 'Debug direct-kernel mode is only for BIOS live diagnostics; it does not validate firmware boot' }
$diskName = "baseline-$Firmware-install.qcow2"
if ($Integration) { $diskName = "customos-$Firmware-integration.qcow2" }
$diskPath = Join-Path $qaPath $diskName
if (!(Test-Path -LiteralPath $diskPath)) {
    if ($Integration) { throw 'Create the disposable integration overlay explicitly before starting it' }
    if ($Boot -eq 'installed') { throw 'No existing installation disk' }
    & (Join-Path $qemuDirectory 'qemu-img.exe') create -f qcow2 $diskPath 64G
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create QA virtual disk' }
}
$accelOption = if ($Accelerator -eq 'tcg') { 'tcg,thread=multi' } else { 'whpx' }
$vmName = if ($Integration) { "customos-integration-$Firmware" } else { "customos-baseline-$Firmware" }
$qemuArgs = @('-name',$vmName,'-machine','q35','-accel',$accelOption,
    '-cpu','qemu64','-m','4096','-smp','2','-vga','std','-display','none','-monitor','none',
    '-serial',"file:baseline-$Firmware-serial.log",'-qmp',"tcp:127.0.0.1:$port,server=on,wait=off",
    '-drive',"file=$diskName,if=virtio,format=qcow2",'-nic','none',
    '-device','qemu-xhci','-device','usb-tablet')
if ($Boot -eq 'live') {
    $qemuArgs += @('-drive','file=../baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso,media=cdrom,readonly=on','-boot','order=d')
} else { $qemuArgs += @('-boot','order=c') }
if ($PackageMedia) {
    $mediaPath = (Resolve-Path -LiteralPath $PackageMedia).Path
    $artifactRoot = (Join-Path $projectRoot 'artifacts') + [IO.Path]::DirectorySeparatorChar
    if (!$mediaPath.StartsWith($artifactRoot, [StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetExtension($mediaPath) -ne '.iso' -or $mediaPath.Contains(',')) { throw 'Package medium must be a project artifact ISO' }
    $mediaRelative = [IO.Path]::GetRelativePath($qaPath, $mediaPath)
    $qemuArgs += @('-drive',"file=$mediaRelative,media=cdrom,readonly=on")
}
if ($DebugConsole -or $SerialSocket) {
    $consolePort = if ($Firmware -eq 'bios') { 58224 } else { 58225 }
    $serialIndex = [array]::IndexOf($qemuArgs, '-serial')
    $qemuArgs[$serialIndex + 1] = 'chardev:con'
    $qemuArgs += @('-chardev',"socket,id=con,host=127.0.0.1,port=$consolePort,server=on,wait=off,logfile=baseline-$Firmware-serial.log")
}
if ($DebugConsole) {
    foreach ($inputName in @('vmlinuz','initrd.lz')) {
        if (!(Test-Path -LiteralPath (Join-Path $qaPath "boot-inputs/$inputName"))) { throw "Missing ISO-extracted $inputName" }
    }
    $qemuArgs += @('-kernel','boot-inputs/vmlinuz','-initrd','boot-inputs/initrd.lz',
        '-append','"boot=casper debian-installer/locale?=vi_VN.UTF-8 uuid=6e72f523-dc09-4880-8910-93ffa64401c5 username=caram hostname=caram console=tty0 console=ttyS0,115200n8"')
}
if ($Firmware -eq 'uefi') {
    $varsName = 'baseline-uefi-vars.fd'
    if (!(Test-Path -LiteralPath (Join-Path $qaPath $varsName))) {
        Copy-Item -LiteralPath (Join-Path $qemuDirectory 'share/edk2-i386-vars.fd') -Destination (Join-Path $qaPath $varsName)
    }
    $qemuArgs += @('-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
        '-drive',"if=pflash,format=raw,unit=1,file=$varsName")
}
if ($Paused) { $qemuArgs += '-S' }
$vmProcess = Start-Process -FilePath (Join-Path $qemuDirectory 'qemu-system-x86_64.exe') -ArgumentList $qemuArgs -WorkingDirectory $qaPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $qaPath "baseline-$Firmware-stderr.log") -RedirectStandardOutput (Join-Path $qaPath "baseline-$Firmware-stdout.log")
$vmProcess.Id | Set-Content (Join-Path $qaPath "baseline-$Firmware.pid")
@{ firmware=$Firmware; boot=$Boot; integration=[bool]$Integration; packageMedia=$PackageMedia; directKernelDebug=[bool]$DebugConsole; serialSocket=([bool]$DebugConsole -or [bool]$SerialSocket); accelerator=$Accelerator; cpu='qemu64'; vcpus=2; memoryMiB=4096; network='none'; input='USB tablet + keyboard'; disk=$diskName; qmpPort=$port; pid=$vmProcess.Id; isoSha256='dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91' } | ConvertTo-Json | Set-Content (Join-Path $qaPath "baseline-$Firmware-config.json")
Write-Output "Started offline $Firmware baseline QA PID $($vmProcess.Id), QMP $port, named 64 GiB virtual disk $diskName"
