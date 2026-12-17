param([ValidateSet('stage','boot','live')][string]$Mode='stage')
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$qa=Join-Path $root 'artifacts/qa'
$tool=Join-Path $root 'artifacts/toolchain/qemu'
$disk='novira-dev27.qcow2'
$vars='novira-dev27-vars.fd'
$builder='novira-dev27-builder.qcow2'
$iso='../customos/NOVIRA-0.1-preview9-cinnamon-amd64.iso'
if (Get-NetTCPConnection -LocalPort 58241,58222,58242 -State Listen -ErrorAction SilentlyContinue) {throw 'QA ports busy'}
Push-Location $qa
try {
    if ($Mode -eq 'live') {
        # Diagnostic only. No virtual disk, firmware change or installation.
        $inputDir='customos-boot-inputs/b268a66a46f48559'
        $pins=@{
            $iso='b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9'
            "$inputDir/vmlinuz"='39cc3d97d415d99523754af0203f3951fa3bfdace5f3387926ccf2a7fd4fc8f0'
            "$inputDir/initrd.lz"='d6027c853cad529d625c57e220e07fdbc40d7dd3d72e57129f85b66eaf7d9ea1'
        }
        foreach ($f in $pins.Keys) {
            if ((Get-FileHash -LiteralPath $f).Hash -ne $pins[$f]) {throw "Wrong image $f"}
        }
        $qargs=@('-name','novira-casper-dev27','-machine','q35','-accel','tcg,thread=single','-icount','shift=auto,sleep=on',
            '-cpu','qemu64','-smp','2','-m','4096','-display','none','-vga','std','-monitor','none','-nic','none',
            '-qmp','tcp:127.0.0.1:58242,server=on,wait=off','-serial','file:dev27-live.log',
            '-drive',"file=$iso,media=cdrom,format=raw,readonly=on",'-kernel',"$inputDir/vmlinuz",'-initrd',"$inputDir/initrd.lz",
            '-append','"boot=casper debian-installer/locale?=vi_VN.UTF-8 uuid=6e72f523-dc09-4880-8910-93ffa64401c5 username=novira hostname=novira console=tty0 console=ttyS0,115200n8"')
        $vm=Start-Process -FilePath "$tool/qemu-system-x86_64.exe" -ArgumentList $qargs -WorkingDirectory $qa -WindowStyle Hidden -PassThru -RedirectStandardError 'dev27-live-stderr.log'
        @{pid=$vm.Id;boot='live';bootIsoAttached=$true;directKernelDebug=$true;disk=$null} | ConvertTo-Json |Set-Content dev27-live.json
        Write-Output "dev27 live PID $($vm.Id)"
        return
    }
    $qargs=@('-name',"novira-efi-dev27-$Mode",'-machine','q35','-accel','tcg,thread=multi','-cpu','qemu64','-smp','2','-m','4096',
        '-display','none','-vga','std','-monitor','none','-serial',"file:dev27-$Mode.log",'-qmp','tcp:127.0.0.1:58242,server=on,wait=off',
        '-drive','if=pflash,format=raw,unit=0,file=../toolchain/qemu/share/edk2-x86_64-code.fd,readonly=on',
        '-drive',"if=pflash,format=raw,unit=1,file=$vars")
    if ($Mode -eq 'stage') {
        foreach ($f in $vars,$builder,$disk) { if(Test-Path -LiteralPath $f){throw "Preserve existing $f"} }
        if ((Get-FileHash -LiteralPath $iso).Hash -ne 'b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9'){throw 'Unknown Preview 9'}
        foreach ($f in '../vm/build.qcow2','customos-dev25-install.qcow2') {
            $info=& "$tool/qemu-img.exe" info --output=json $f|ConvertFrom-Json
            if ($LASTEXITCODE -or $info.format -ne 'qcow2' -or ((Get-Item -LiteralPath $f).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Require regular project images'}
            if ($f -eq 'customos-dev25-install.qcow2' -and ($info.'virtual-size' -ne 64GB -or $info.'backing-filename')){throw 'Require the standalone dev25 image'}
        }
        & "$tool/qemu-img.exe" create -f qcow2 -F qcow2 -b ../vm/build.qcow2 $builder
        if ($LASTEXITCODE) {throw 'Builder overlay failed'}
        & "$tool/qemu-img.exe" create -f qcow2 -F qcow2 -b customos-dev25-install.qcow2 $disk
        if ($LASTEXITCODE) {throw 'Test overlay failed'}
        Copy-Item -LiteralPath "$tool/share/edk2-i386-vars.fd" -Destination $vars
        $qargs+=@('-drive',"file=$builder,format=qcow2,if=none,id=build",'-device','virtio-blk-pci,drive=build,bootindex=1,serial=NVR27BUILD',
            '-drive','file=../vm/seed.iso,media=cdrom,readonly=on','-drive',"file=$iso,media=cdrom,readonly=on",
            '-netdev','user,id=net0,restrict=on,hostfwd=tcp:127.0.0.1:58222-:22','-device','virtio-net-pci,netdev=net0')
    } else {
        foreach ($f in $disk,$vars,'customos-dev25-install.qcow2') {
            $item=Get-Item -LiteralPath $f
            if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Require regular dev27 files'}
        }
        $info=& "$tool/qemu-img.exe" info --output=json $disk|ConvertFrom-Json
        if ($LASTEXITCODE -or $info.'backing-filename' -ne 'customos-dev25-install.qcow2' -or $info.'virtual-size' -ne 64GB){throw 'Wrong dev27 overlay'}
        $qargs+=@('-nic','none')
    }
    $qargs+=@('-drive',"file=$disk,format=qcow2,if=none,id=test",'-device','virtio-blk-pci,drive=test,serial=NVR27TEST')
    $vm=Start-Process -FilePath "$tool/qemu-system-x86_64.exe" -ArgumentList $qargs -WorkingDirectory $qa -WindowStyle Hidden -PassThru -RedirectStandardError "dev27-$Mode-stderr.log"
    @{pid=$vm.Id;disk=$disk;firmware='uefi';boot=$(if($Mode -eq 'stage'){'builder'}else{'installed'});bootIsoAttached=($Mode -eq 'stage');directKernelDebug=$false;overlay=$true} | ConvertTo-Json |Set-Content "dev27-$Mode.json"
    Write-Output "dev27 $Mode PID $($vm.Id)"
} finally {Pop-Location}
