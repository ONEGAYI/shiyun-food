#requires -Version 7.0
param(
    [Parameter(Mandatory)][string] $OutDir,
    [string] $MeshBuild,
    [ValidateRange(1,4096)][int] $Samples = 28,
    [switch] $Offline
)

$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$out=[IO.Path]::TrimEndingDirectorySeparator([IO.Path]::GetFullPath($OutDir,$PWD.Path))
$rel=[IO.Path]::GetRelativePath($root,$out)
$log="$out.build.log"
if ((!([IO.Path]::IsPathRooted($rel)) -and $rel -notmatch '^\.\.[/\\]') -or
    (Test-Path -LiteralPath $out) -or (Test-Path -LiteralPath $log)) {
    throw '请指定源码外的新目录，避免覆盖已有文件。'
}
$python=$env:SHIYUN_PYTHON ? $env:SHIYUN_PYTHON : 'python'
# 旧入口继续接收 -Offline，独立构建本来就不下载依赖。
$argv=@('-B','-u','build.py','--stills',$out,'--samples',"$Samples")
if ($PSBoundParameters.ContainsKey('MeshBuild')) {
    $argv+=@('--mesh-build',(Resolve-Path -LiteralPath $MeshBuild).Path)
}
Push-Location -LiteralPath $root
try {
    & $python @argv *> $log
    $rc=$LASTEXITCODE
    Add-Content -LiteralPath $log -Value "EXIT=$rc"
    if ($rc) { throw "签墙食器失败，见 $log" }
    Write-Host "签墙食器已就绪：$out"
} finally {
    Pop-Location
}
