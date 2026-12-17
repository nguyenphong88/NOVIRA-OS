param([ValidateSet('builder','control','trial','diagnostic','ordering','usb','restart')][string]$Mode='control',
      [ValidateRange(3,99)][int]$Round=3)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qa=Join-Path $root 'artifacts/qa'
$tool=Join-Path $root 'artifacts/toolchain/qemu'
$iso='../customos/NOVIRA-0.1-preview9-cinnamon-amd64.iso'
$port=if ($Mode -in @('builder','usb')) {58241} else {58242}
$prefix=if ($Mode -eq 'builder') {'dev28-builder2'} else {"dev28-$Mode$Round"}
$vars="$prefix-vars.fd"
Push-Location $qa
try {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {throw 'QMP busy'}
    if ((Test-Path -LiteralPath $vars) -or (Test-Path -LiteralPath "$prefix.json")) {throw "Keep $prefix evidence"}
    if ((Get-FileHash -LiteralPath $iso).Hash -ne 'b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9'){throw 'Unknown Preview 9'}
    $vm=@('-name',$prefix,'-machine','q35','-accel','tcg,thread=multi','-cpu','qemu64','-smp','2','-m','4096',
        '-display','none','-vga','std','-monitor','none','-qmp',"tcp:127.0.0.1:$port,server=on,wait=off")
    $debugBoot=$Mode -in @('diagnostic','ordering','restart')
    if ($debugBoot) {
        if ($Mode -eq 'restart') {$vm+='-no-reboot'}
        if (Get-NetTCPConnection -LocalPort 58224 -State Listen -ErrorAction SilentlyContinue){throw 'QA serial busy'}
        $inputDir='customos-boot-inputs/b268a66a46f48559'
        if ((Get-FileHash -LiteralPath "$inputDir/vmlinuz").Hash -ne '39cc3d97d415d99523754af0203f3951fa3bfdace5f3387926ccf2a7fd4fc8f0' -or
            (Get-FileHash -LiteralPath "$inputDir/initrd.lz").Hash -ne 'd6027c853cad529d625c57e220e07fdbc40d7dd3d72e57129f85b66eaf7d9ea1'){throw 'Check kernel and initrd'}
        if ($Mode -eq 'diagnostic') {
            $vm[[array]::IndexOf($vm,'-accel')+1]='tcg,thread=single'
            $vm+=@('-icount','shift=auto,sleep=on')
        }
        $vm+=@('-kernel',"$inputDir/vmlinuz",'-initrd',"$inputDir/initrd.lz",
           '-chardev',"socket,id=con,host=127.0.0.1,port=58224,server=on,wait=off,logfile=$prefix.log",'-serial','chardev:con',
           '-append','"boot=casper debian-installer/locale?=vi_VN.UTF-8 uuid=6e72f523-dc09-4880-8910-93ffa64401c5 username=novira hostname=novira console=tty0 console=ttyS0,115200n8"')
    } else {
        $vm+=@('-serial',"file:$prefix.log",'-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
               '-drive',"if=pflash,format=raw,unit=1,file=$vars")
    }
    if ($Mode -eq 'builder') {
        $vm[[array]::IndexOf($vm,'-machine')+1]='q35,hpet=off'
        $vm[[array]::IndexOf($vm,'-accel')+1]='tcg,thread=single'
        $vm+=@('-icount','shift=auto,sleep=on')
        if (Get-NetTCPConnection -LocalPort 58222 -State Listen -ErrorAction SilentlyContinue){throw 'Builder SSH busy'}
        if (Test-Path dev28-builder2.qcow2){throw 'Preserve existing overlay'}
        $info=& "$tool/qemu-img.exe" info --output=json ../vm/build.qcow2 | ConvertFrom-Json
        if ($LASTEXITCODE -or $info.format -ne 'qcow2' -or $info.'backing-filename' -ne (Resolve-Path ../vm/ubuntu-24.04-server-cloudimg-amd64.img).Path -or ((Get-Item ../vm/build.qcow2).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Require the project builder with reviewed Noble base'}
        & "$tool/qemu-img.exe" create -f qcow2 -F qcow2 -b ../vm/build.qcow2 dev28-builder2.qcow2
        if ($LASTEXITCODE){throw 'Overlay failed'}
        $vm+=@('-drive','file=dev28-builder2.qcow2,format=qcow2,if=none,id=build','-device','virtio-blk-pci,drive=build,serial=NVR28BUILD,bootindex=1',
              '-drive','file=../vm/seed.iso,format=raw,media=cdrom,readonly=on',
              '-netdev','user,id=net0,restrict=on,hostfwd=tcp:127.0.0.1:58222-:22','-device','virtio-net-pci,netdev=net0')
    } else {
        $vm+=@('-nic','none','-device','qemu-xhci','-device','usb-tablet')
    }
    if ($Mode -eq 'usb') {
        if ((Get-FileHash -LiteralPath dev28-usb-v3.iso).Hash -ne '6406cb63c39840fdbb4bfa86eb8cfc94f3166cec5d466dfbd2056c32f4424637'){throw 'Review USB QA media first'}
        $vm+=@('-drive',"file=$iso,format=raw,readonly=on,if=none,id=usbboot",
               '-device','usb-storage,drive=usbboot,removable=on,serial=NVR28USB,bootindex=1',
               '-drive','file=dev28-usb-v3.iso,media=cdrom,format=raw,readonly=on')
    } else {
        $vm+=@('-drive',"file=$iso,media=cdrom,format=raw,readonly=on")
    }
    if ($Mode -eq 'trial' -or $debugBoot) {
        if ((Get-FileHash -LiteralPath dev28-media-v3.iso).Hash -ne '7fc32e1b4a192a40d8d900fc142592747d1c4d6f1e631c9f674b855bc9255a17'){throw 'Review QA media first'}
        $vm+=@('-drive','file=dev28-media-v3.iso,media=cdrom,format=raw,readonly=on')
    }
    if (!$debugBoot) {Copy-Item -LiteralPath "$tool/share/edk2-i386-vars.fd" -Destination $vars}
    $process=Start-Process -FilePath "$tool/qemu-system-x86_64.exe" -ArgumentList $vm -WorkingDirectory $qa -PassThru -WindowStyle Hidden -RedirectStandardError "$prefix-stderr.log"
    @{pid=$process.Id;boot=$Mode;firmware=if($debugBoot){'bios'}else{'uefi'};bootIsoAttached=$true;directKernelDebug=$debugBoot;qmpPort=$port} |ConvertTo-Json|Set-Content "$prefix.json"
    Write-Output "$prefix PID $($process.Id)"
} finally {Pop-Location}
