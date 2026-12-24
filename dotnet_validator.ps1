param([Parameter(Mandatory=$true)][string]$InputPath)

$raw = Get-Content -Raw -Encoding UTF8 -Path $InputPath
$items = ConvertFrom-Json -InputObject $raw
$results = New-Object System.Collections.Generic.List[bool]
foreach ($s in $items) {
    $parsed = $null
    $ok = [System.Net.IPAddress]::TryParse([string]$s, [ref]$parsed)
    if ($ok -and $parsed.AddressFamily -eq [System.Net.Sockets.AddressFamily]::InterNetwork) {
        $results.Add($true)
    } else {
        $results.Add($false)
    }
}
$results | ConvertTo-Json -Compress
