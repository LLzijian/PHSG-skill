# Build editable MathType objects in a separate Word document. No clipboard or global preferences.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$InputFile,
    [Parameter(Mandatory=$true)][string]$OutputFile
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if (-not [Environment]::Is64BitProcess -or [Threading.Thread]::CurrentThread.ApartmentState -ne 'STA') {throw 'Use 64-bit PowerShell with -STA.'}
$src=(Resolve-Path -LiteralPath $InputFile).Path
$dst=[IO.Path]::GetFullPath($OutputFile,$PWD.Path)
if (-not $dst.EndsWith('.docx',[StringComparison]::OrdinalIgnoreCase)) {throw 'OutputFile must be .docx'}
$proof=[IO.Path]::ChangeExtension($dst,'pdf')
if ((Test-Path -LiteralPath $dst) -or (Test-Path -LiteralPath $proof)) {throw 'Use a fresh docx / pdf filename.'}
$eqList=@(Get-Content -LiteralPath $src -Raw -Encoding utf8 | ConvertFrom-Json)
if ($eqList.Count -lt 1) {throw 'No equations.'}
foreach ($it in $eqList) {
    if ($it.type -notin @('tex','mathml') -or [string]::IsNullOrWhiteSpace($it.value)) {throw 'Each item needs type tex or mathml and a nonempty value.'}
}
$mtDir=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'MathType'
$blank=Join-Path $mtDir 'Office Support\BlankEqn.doc'
$api=Join-Path $mtDir 'MathPage\64\MathPage.wll'
if (!(Test-Path -LiteralPath $api) -or !(Test-Path -LiteralPath $blank)) {throw 'MathType desktop for Windows or its Word integration is missing.'}
if ($api.Contains('"')) {throw 'Invalid MathType library filename'}
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class PhsgMT {
    private const string Module = @"$api";
    [DllImport(Module,ExactSpelling=true)] public static extern int MTInitAPI(short opts,short timeout);
    [DllImport(Module,ExactSpelling=true)] public static extern int MTIsFullFunctionality();
    [DllImport(Module,ExactSpelling=true)] public static extern int MTSetEqnFromLangStr(IntPtr obj,int lang,[MarshalAs(UnmanagedType.LPWStr)] string text,int nchars);
    [DllImport(Module,ExactSpelling=true)] public static extern int MTCloseOleObject(int save,IntPtr obj);
    [DllImport(Module,ExactSpelling=true)] public static extern int MTTermAPI();
}
"@
$word=$null
$doc=$null
$started=$false
try {
    $init=[PhsgMT]::MTInitAPI(0,30)
    if ($init -le 0) {throw "MathType API could not initialize ($init)"}
    $started=$true
    $full=[PhsgMT]::MTIsFullFunctionality()
    Write-Output "MathType ready. init=$init, capabilities=$full"
    if ($full -eq 0) { throw 'MathType reported limited functionality. Check its license.' }
    $word=New-Object -ComObject Word.Application
    $word.Visible=$false
    $word.AutomationSecurity=3
    $word.DisplayAlerts=0
    $doc=$word.Documents.Add()
    $doc.PageSetup.LeftMargin=36
    $doc.PageSetup.RightMargin=36
    $n=0
    foreach ($it in $eqList) {
        $n++
        $lang=if ($it.type -eq 'tex') {1} else {2}
        $s=[string]$it.value
        $end=$doc.Content.End-1
        $target=$doc.Range($end,$end)
        $target.InsertFile($blank,'MTBlankEqn',$false,$false,$false)
        if ($doc.InlineShapes.Count -ne $n) {throw "Expected one new embedded object for equation $n"}
        $shape=$doc.InlineShapes.Item($n)
        $ole=$shape.OLEFormat
        if ($ole.ProgID -ne 'Equation.DSMT4') {throw "Unexpected ProgID $($ole.ProgID)"}
        $ptr=[IntPtr]::Zero
        $closed=$false
        try {
            $ole.DoVerb(0)
            Start-Sleep -Milliseconds 1300
            $com=$ole.Object
            if ($null -eq $com) {throw 'MathType object unavailable.'}
            $ptr=[Runtime.InteropServices.Marshal]::GetIDispatchForObject($com.PSObject.BaseObject)
            $rc=[PhsgMT]::MTSetEqnFromLangStr($ptr,$lang,$s,$s.Length)
            if ($rc -ne 0) {throw "MathType import failed for equation $n ($rc). Check the input format."}
            $closed=$true
            $res=[PhsgMT]::MTCloseOleObject(1,$ptr)
            if ($res -ne 0) {throw "Saving equation $n failed ($res)."}
        } finally {
            if ($ptr -ne [IntPtr]::Zero) {
                if (!$closed) { [void][PhsgMT]::MTCloseOleObject(0,$ptr) }
                [void][Runtime.InteropServices.Marshal]::Release($ptr)
            }
        }
        Start-Sleep -Milliseconds 450
        $shp=$doc.InlineShapes.Item($n)
        Write-Output "object $n $($shp.OLEFormat.ProgID) $($shp.Width) x $($shp.Height) pt"
        $shp.AlternativeText="Equation $n"
        $doc.Paragraphs.Last.Range.InsertParagraphAfter()
    }
    $doc.SaveAs2($dst,16)
    $doc.ExportAsFixedFormat($proof,17,$false)
    Write-Output "created $dst"
} finally {
    if ($null -ne $doc) {$doc.Close(0)}
    if ($null -ne $word) {$word.Quit(0);[void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)}
    if ($started) {[void][PhsgMT]::MTTermAPI()}
}
