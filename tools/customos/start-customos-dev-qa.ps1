param([ValidateSet('bios','uefi')][string]$Firmware='bios')
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qaPath=Join-Path $projectRoot 'artifacts/qa'
$isoPath=Join-Path $projectRoot 'artifacts/customos/CustomOS-0.1-dev-cinnamon-amd64.iso'
$sumPath=Join-Path $projectRoot 'artifacts/customos/SHA256SUMS'
if (Get-NetTCPConnection -LocalPort 58243 -ErrorAction SilentlyContinue) { throw 'QA QMP58243 occupied' }
$checksumLine=(Get-Content -LiteralPath $sumPath | Where-Object { $_ -match '^[a-f0-9]{64}  CustomOS-0\.1-dev-cinnamon-amd64\.iso$' })
if (@($checksumLine).Count -ne 1) { throw 'Expected exactly one development ISO hash' }
if ((Get-FileHash -LiteralPath $isoPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $checksumLine.Substring(0,64)) { throw 'Development ISO hash mismatch' }
$toolPath=Join-Path $projectRoot 'artifacts/toolchain/qemu'
$disk=Join-Path $qaPath 'customos-dev-install.qcow2'
if (!(Test-Path -LiteralPath $disk)) {
    & (Join-Path $toolPath 'qemu-img.exe') create -f qcow2 $disk 64G
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create named QA virtual disk' }
}
$vmArgs=@('-name','customos-development-qa','-machine','q35','-accel','tcg,thread=multi','-cpu','qemu64','-m','4096','-smp','2',
    '-display','none','-vga','std','-monitor','none','-nic','none','-qmp','tcp:127.0.0.1:58243,server=on,wait=off',
    '-serial','file:customos-dev-serial.log','-device','qemu-xhci','-device','usb-tablet',
    '-drive','file=customos-dev-install.qcow2,if=virtio,format=qcow2',
    '-drive','file=../customos/CustomOS-0.1-dev-cinnamon-amd64.iso,media=cdrom,readonly=on','-boot','order=d')
if ($Firmware -eq 'uefi') {
    $vars=Join-Path $qaPath 'customos-dev-uefi-vars.fd'
    if (!(Test-Path -LiteralPath $vars)) { Copy-Item -LiteralPath (Join-Path $toolPath 'share/edk2-i386-vars.fd') -Destination $vars }
    $vmArgs+=@('-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
        '-drive','if=pflash,format=raw,unit=1,file=customos-dev-uefi-vars.fd')
}
$vmProcess=Start-Process -FilePath (Join-Path $toolPath 'qemu-system-x86_64.exe') -ArgumentList $vmArgs -WorkingDirectory $qaPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $qaPath 'customos-dev-stderr.log')
@{pid=$vmProcess.Id;firmware=$Firmware;disk=$disk;iso=$isoPath;isoSHA256=$checksumLine.Substring(0,64);qmpPort=58243;network='none';memoryMiB=4096;vcpus=2} | ConvertTo-Json | Set-Content (Join-Path $qaPath 'customos-dev-config.json')
Write-Output "Development QA started PID $($vmProcess.Id), QMP58243, $Firmware; no release acceptance implied"
