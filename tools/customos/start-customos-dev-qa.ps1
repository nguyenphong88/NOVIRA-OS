param([switch]$VirtualClock,
    [switch]$SingleCpuProbe,
    [switch]$Preview8QA,
    [switch]$Preview9QA,
    [switch]$Preview10QA,
    [switch]$BridgeLiveLab,
    [ValidateSet('bios','uefi')][string]$Firmware='bios',
    [ValidateSet('live','installed')][string]$Boot='live',
    [string]$IsoName='CustomOS-0.1-dev-cinnamon-amd64.iso',
    [ValidatePattern('^customos-dev(?:[0-9]+)?-install\.qcow2$')][string]$DiskName='customos-dev-install.qcow2',
    [switch]$DebugConsole,
    [switch]$SerialSocket,
    [switch]$Paused,
    [ValidatePattern('^customos-packages-[a-zA-Z0-9-]+\.iso$')][string]$ReviewMedia,
    [ValidatePattern('^[0-9a-f]{64}$')][string]$ReviewSHA256,
    [switch]$DisableHpet
)
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qaPath=Join-Path $projectRoot 'artifacts/qa'
if ([IO.Path]::GetFileName($IsoName) -ne $IsoName -or $IsoName -notmatch '^(CustomOS|NOVIRA)-[A-Za-z0-9._-]+\.iso$') { throw 'Require a project ISO basename' }
$isoPath=Join-Path $projectRoot "artifacts/customos/$IsoName"
$sumPath=Join-Path $projectRoot 'artifacts/customos/SHA256SUMS'
$qmpPort=58243
$serialPort=58225
$logPrefix='customos-dev'
$r2=$IsoName -eq 'NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso'
$r3b=$IsoName -eq 'NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso'
if ($r3b -and ($Firmware -ne 'bios' -or $VirtualClock -or $SingleCpuProbe -or ($ReviewMedia -and $ReviewMedia -ne 'customos-packages-dev25-office.iso'))) {throw 'Require dev33 WHPX and only the office QA disc'}
$r4=$IsoName -eq 'NOVIRA-0.1-preview10-r4-cinnamon-amd64.iso'
if ($r4 -and ($SingleCpuProbe -or $VirtualClock)) {throw 'Require standard R4 offline QA'}
if ($r4 -and ($ReviewMedia -or $ReviewSHA256)) {
    # Only the previously verified read-only fixture CD, never on the Live or UEFI test.
    if ($Boot -ne 'installed' -or $Firmware -ne 'bios' -or !$DisableHpet -or
        $ReviewMedia -cne 'customos-packages-dev25-office.iso' -or
        $ReviewSHA256 -cne 'bda316e1c75c210ad57c4df0513f81e59a34d6097fed084dd4ae4d8bbc85394f') {
        throw 'Require installed offline dev34 and pinned office fixture'
    }
}
$r5=$IsoName -eq 'NOVIRA-0.1-preview10-r5-cinnamon-amd64.iso'
if ($r5 -and ($SingleCpuProbe -or $VirtualClock -or $ReviewMedia -or $ReviewSHA256)) {throw 'Require standard offline R5 QA without extra media'}
$r3=$r5 -or $r4 -or $r3b -or $IsoName -eq 'NOVIRA-0.1-preview10-r3-cinnamon-amd64.iso'
if ($r3 -and !$Preview10QA) { throw 'Require Preview10QA' }
if ($SingleCpuProbe -and (!$r3 -or $Boot -ne 'installed' -or $Firmware -ne 'bios' -or $VirtualClock -or $ReviewMedia)) {
    throw 'Single CPU diagnosis requires installed dev31 WHPX without media'
}
if ($r2 -and !$Preview10QA) { throw 'Require Preview10QA' }
if ($Preview10QA -and $r2) {
    if ($IsoName -ne 'NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso' -or $DiskName -ne 'customos-dev30-install.qcow2' -or $Preview9QA -or $Preview8QA -or $BridgeLiveLab -or $DebugConsole -or $Firmware -ne 'uefi' -or !$SerialSocket) { throw 'Require separate dev30 Preview 10 UEFI QA' }
    if ($ReviewMedia -and ($Boot -ne 'installed' -or $ReviewMedia -ne 'customos-packages-dev30-wordcraft.iso')) { throw 'Only a verified WordCraft QA CD after installation' }
    if (Get-NetTCPConnection -LocalPort 58226 -State Listen -ErrorAction SilentlyContinue) { throw 'dev30 serial occupied' }
    $qmpPort=58244
    $serialPort=58226
    $logPrefix='novira-dev30'
}
elseif ($r3) {
    $dev=if ($r5 -and $Firmware -eq 'bios') {36} elseif ($r5) {37} elseif ($r4 -and $Firmware -eq 'bios') {34} elseif ($r4) {35} elseif ($r3b) {33} elseif ($Firmware -eq 'bios') {31} else {32}
    if ($DiskName -ne "customos-dev$dev-install.qcow2" -or $Preview9QA -or $Preview8QA -or $BridgeLiveLab -or $DebugConsole -or !$SerialSocket) {throw 'Require dedicated R3 disk and serial'}
    $allowedMedia=@('customos-packages-dev25-office.iso','customos-packages-dev30-wordcraft.iso')
    if ($dev -eq 31) { $allowedMedia+='customos-packages-dev31-lab1218.iso' }
    if ($ReviewMedia -and $ReviewMedia -notin $allowedMedia) {throw 'Unexpected QA CD'}
    $qmpPort=58214+$dev
    $serialPort=58196+$dev
    $logPrefix="novira-dev$dev"
    if (Get-NetTCPConnection -LocalPort $serialPort -State Listen -ErrorAction SilentlyContinue) {throw 'QA console busy'}
    if ($dev -in 31,33,34,36) {
        if ($VirtualClock -and ($Boot -ne 'installed' -or !$DisableHpet -or $ReviewMedia)) {throw 'dev31 TCG fallback requires installed boot without media and with HPET off'}
        if (!$VirtualClock -and !(Get-CimInstance Win32_ComputerSystem).HypervisorPresent) {throw 'dev31 needs WHPX'}
    }
}
elseif ($Preview10QA) {
    if ($IsoName -ne 'NOVIRA-0.1-preview10-cinnamon-amd64.iso' -or $DiskName -ne 'customos-dev29-install.qcow2' -or $Preview9QA -or $Preview8QA -or $BridgeLiveLab -or $DebugConsole -or $ReviewMedia -or $Firmware -ne 'uefi' -or !$SerialSocket) { throw 'Require separate dev29 Preview 10 UEFI QA' }
    if (Get-NetTCPConnection -LocalPort 58224 -State Listen -ErrorAction SilentlyContinue) { throw 'dev29 serial occupied' }
    $qmpPort=58242
    $serialPort=58224
    $logPrefix='novira-dev29'
}
if ($Preview9QA) {
    if ($IsoName -ne 'NOVIRA-0.1-preview9-cinnamon-amd64.iso' -or $DiskName -ne 'customos-dev25-install.qcow2' -or $Preview8QA -or $BridgeLiveLab -or $DebugConsole) { throw 'Require separate dev25 Preview 9 disk and media' }
    if ($ReviewMedia -and ($Boot -ne 'installed' -or $ReviewMedia -notin @('customos-packages-dev25.iso','customos-packages-dev25-office.iso'))) { throw 'Only dev25 QA CD after installation' }
    if (Get-NetTCPConnection -LocalPort 58224 -State Listen -ErrorAction SilentlyContinue) { throw 'dev25 serial occupied' }
    $qmpPort=58242
    $serialPort=58224
    $logPrefix='novira-dev25'
}
if ($Preview8QA) {
    if ($IsoName -ne 'NOVIRA-0.1-preview8-cinnamon-amd64.iso' -or $DiskName -ne 'customos-dev24-install.qcow2' -or $BridgeLiveLab -or $DebugConsole -or $ReviewMedia) { throw 'Require separate dev24 Preview 8 disk and media' }
    $qmpPort=58242
    $serialPort=58224
    $logPrefix='novira-dev24'
}
if (Get-NetTCPConnection -LocalPort $qmpPort -ErrorAction SilentlyContinue) { throw 'QA QMP occupied' }
$checksumPattern='^[a-f0-9]{64}  '+[regex]::Escape($IsoName)+'$'
$checksumLine=(Get-Content -LiteralPath $sumPath | Where-Object { $_ -match $checksumPattern })
if (@($checksumLine).Count -ne 1) { throw 'Expected exactly one development ISO hash' }
if ((Get-FileHash -LiteralPath $isoPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $checksumLine.Substring(0,64)) { throw 'Development ISO hash mismatch' }
$toolPath=Join-Path $projectRoot 'artifacts/toolchain/qemu'
$disk=Join-Path $qaPath $DiskName
if ((Test-Path -LiteralPath $disk) -and ((Get-Item -LiteralPath $disk -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'QA disk must be a regular project file' }
if (!(Test-Path -LiteralPath $disk)) {
    if ($Boot -eq 'installed') { throw 'No installed QA disk exists' }
    $qaDrive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($disk))
    if ($qaDrive.AvailableFreeSpace -lt 20GB) { throw 'Require20GiB host free space before creating a new disposable QA disk' }
    & (Join-Path $toolPath 'qemu-img.exe') create -f qcow2 $disk 64G
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create named QA virtual disk' }
}
if ($Preview9QA -or $Preview10QA) {
    $diskInfo = & (Join-Path $toolPath 'qemu-img.exe') info --output=json $disk | ConvertFrom-Json
    if ($LASTEXITCODE -or $diskInfo.format -ne 'qcow2' -or $diskInfo.'virtual-size' -ne 64GB -or $diskInfo.'backing-filename' -or $diskInfo.'format-specific'.data.'data-file') { throw 'QA requires a stand-alone 64 GiB qcow2' }
}
$machineOption=if ($DisableHpet) { 'q35,hpet=off' } else { 'q35' }
$vmArgs=@('-name','customos-development-qa','-machine',$machineOption,'-accel','tcg,thread=multi','-cpu','qemu64','-m','4096','-smp','2',
    '-display','none','-vga','std','-monitor','none','-nic','none','-qmp',"tcp:127.0.0.1:$qmpPort,server=on,wait=off",
    '-serial',"file:$logPrefix-serial.log",'-device','qemu-xhci','-device','usb-tablet',
    '-drive',"file=$DiskName,if=virtio,format=qcow2")
if ($SingleCpuProbe) { $vmArgs[[array]::IndexOf($vmArgs,'-smp')+1]='1' }
if ($Preview10QA) {
    $vmArgs[1]=$logPrefix
    $diskSerial=if ($r2) { 'NVR30INSTALL' } else { 'NVR29INSTALL' }
    if ($r3) {
        $diskSerial="NVR${dev}INSTALL"
        # The UEFI firmware on dev35 needs TCG here. WHPX failed before GRUB (MMIO).
        if (($dev -in 31,33,34,36) -and !$VirtualClock) { $vmArgs[[array]::IndexOf($vmArgs,'-accel')+1]='whpx,kernel-irqchip=off' }
    }
    $vmArgs[-1]="file=$DiskName,if=none,id=qa,format=qcow2"
    $vmArgs+=@('-device',"virtio-blk-pci,drive=qa,serial=$diskSerial")
}
if ($BridgeLiveLab) {
    if ($Boot -ne 'live' -or $IsoName -ne 'NOVIRA-0.1-preview7-cinnamon-amd64.iso' -or
        $DiskName -ne 'customos-dev23-install.qcow2' -or $ReviewMedia -or $ReviewSHA256 -or $DebugConsole -or
        $checksumLine.Substring(0,64) -ne '3d878d98e57fd860d683398abbc7e92bd75102f36cd7d5d784e5a06dd9bdc222') { throw 'Require isolated dev23 Preview 7 lab' }
    $vmArgs[[array]::IndexOf($vmArgs,'-m')+1]='8192'
}
if ($Boot -eq 'live') {
    $vmArgs+=@('-drive',"file=../customos/$IsoName,media=cdrom,readonly=on",'-boot','order=d')
} else { $vmArgs+=@('-boot','order=c') }
if ($BridgeLiveLab) {
    $labMedia=@{
        'customos-packages-bridge32.iso'='cdac2d81f99fab922f4bb40bc142da7025481d1a2ccc0b43bab6eb15782905b8'
        'customos-packages-lab10.iso'='2d83cc8ee0f9d6b49bd2f86935da95359daec6d041efea7b8b5d62119ed24dbb'
    }
    foreach ($name in $labMedia.Keys) {
        $item=Get-Item -LiteralPath (Join-Path $qaPath $name)
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            (Get-FileHash -LiteralPath $item.FullName).Hash -ne $labMedia[$name]) { throw 'Unknown lab media' }
        $vmArgs+=@('-drive',"file=$name,media=cdrom,format=raw,readonly=on")
    }
}
if ($ReviewMedia -or $ReviewSHA256) {
    if ($Boot -ne 'installed' -or !$ReviewMedia -or !$ReviewSHA256) { throw 'Review CD requires installed boot and an explicit checksum' }
    $review=Get-Item -LiteralPath (Join-Path $qaPath $ReviewMedia)
    if ($review.Attributes -band [IO.FileAttributes]::ReparsePoint -or
        (Get-FileHash -LiteralPath $review.FullName -Algorithm SHA256).Hash -ne $ReviewSHA256) { throw 'Invalid review medium' }
    $vmArgs+=@('-drive',"file=$ReviewMedia,media=cdrom,format=raw,readonly=on")
}
if ($DebugConsole -and ($Firmware -ne 'bios' -or $Boot -ne 'live')) { throw 'Direct-kernel diagnostics require BIOS Live; not firmware boot evidence' }
if ($SerialSocket -or $DebugConsole) {
    $serialIndex=[array]::IndexOf($vmArgs,'-serial')
    $vmArgs[$serialIndex+1]='chardev:con'
    $vmArgs+=@('-chardev',"socket,id=con,host=127.0.0.1,port=$serialPort,server=on,wait=off,logfile=$logPrefix-serial.log")
}
if ($DebugConsole) {
    $inputDir=Join-Path $qaPath ('customos-boot-inputs/'+$checksumLine.Substring(0,16))
    foreach ($inputName in @('vmlinuz','initrd.lz','casper-uuid-generic')) { if (!(Test-Path -LiteralPath (Join-Path $inputDir $inputName))) { throw 'Run prepare-customos-boot.py first' } }
    $inputRelative=[IO.Path]::GetRelativePath($qaPath,$inputDir)
    $uuid=(Get-Content -LiteralPath (Join-Path $inputDir 'casper-uuid-generic') -Raw).Trim()
    if ($uuid -notmatch '^[a-f0-9-]{36}$') { throw 'Unexpected casper UUID' }
    $vmArgs+=@('-kernel',"$inputRelative/vmlinuz",'-initrd',"$inputRelative/initrd.lz",'-append',"`"boot=casper username=caram hostname=caram uuid=$uuid console=tty0 console=ttyS0,115200n8`"")
}
if ($Firmware -eq 'uefi') {
    $varsName=$DiskName.Replace('-install.qcow2','-uefi-vars.fd')
    $vars=Join-Path $qaPath $varsName
    if (!(Test-Path -LiteralPath $vars)) { Copy-Item -LiteralPath (Join-Path $toolPath 'share/edk2-i386-vars.fd') -Destination $vars }
    $vmArgs+=@('-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
        '-drive',"if=pflash,format=raw,unit=1,file=$varsName")
}
if ($Paused) { $vmArgs+='-S' }
foreach ($logName in @("$logPrefix-serial.log","$logPrefix-stderr.log","$logPrefix-config.json")) {
    $logPath=Join-Path $qaPath $logName
    if (Test-Path -LiteralPath $logPath) { Copy-Item -LiteralPath $logPath -Destination "$logPath.$(Get-Date -Format yyyyMMddTHHmmss).prior" }
}
if ($VirtualClock) {
    $index = [array]::IndexOf($vmArgs, '-accel') + 1
    if ($vmArgs[$index] -notlike 'tcg*') { throw 'VirtualClock requires TCG' }
    $vmArgs[$index] = 'tcg,thread=single'
    $vmArgs += @('-icount','shift=auto,sleep=on')
}
$vmProcess=Start-Process -FilePath (Join-Path $toolPath 'qemu-system-x86_64.exe') -ArgumentList $vmArgs -WorkingDirectory $qaPath -WindowStyle Hidden -PassThru -RedirectStandardError (Join-Path $qaPath "$logPrefix-stderr.log")
@{accelerator=$vmArgs[[array]::IndexOf($vmArgs,'-accel')+1];reviewMedia=$ReviewMedia;reviewSHA256=$ReviewSHA256;bootIsoAttached=($Boot -eq 'live');virtualClock=[bool]$VirtualClock;pid=$vmProcess.Id;machine=$machineOption;firmware=$Firmware;boot=$Boot;directKernelDebug=[bool]$DebugConsole;serialSocket=([bool]$SerialSocket -or [bool]$DebugConsole);disk=$disk;iso=$isoPath;isoSHA256=$checksumLine.Substring(0,64);qmpPort=$qmpPort;network='none';memoryMiB=[int]$vmArgs[[array]::IndexOf($vmArgs,'-m')+1];bridgeLabMedia=$labMedia;vcpus=[int]$vmArgs[[array]::IndexOf($vmArgs,'-smp')+1]} | ConvertTo-Json | Set-Content (Join-Path $qaPath "$logPrefix-config.json")
Write-Output "Development QA started PID $($vmProcess.Id), QMP$qmpPort, $Firmware; no release acceptance implied"
