<#
.SYNOPSIS
    Optional disposable-VM harness to test Windows CLI IPv4 host validation.
.DESCRIPTION
    Run ONLY inside an isolated, disposable virtual machine on a non-production
    virtual adapter (e.g., an unconnected VMnet or Hyper-V internal switch).
    DO NOT execute on a host machine's active Internet adapter.
    Tests whether netsh and New-NetIPAddress accept or reject Network ID,
    Usable Host, and Broadcast Address across CIDR prefixes.
#>
param(
    [Parameter(Mandatory=$true)][string]$AdapterAlias,
    [Parameter(Mandatory=$false)][string]$OutputCsv = ".\windows_cli_results.csv",
    [switch]$WhatIfOnly
)

$cases = @(
    @{ IP="192.168.1.0";  Mask="255.255.255.224"; Pfx=27; Role="Network_ID" },
    @{ IP="192.168.1.1";  Mask="255.255.255.224"; Pfx=27; Role="First_Host" },
    @{ IP="192.168.1.30"; Mask="255.255.255.224"; Pfx=27; Role="Last_Host" },
    @{ IP="192.168.1.31"; Mask="255.255.255.224"; Pfx=27; Role="Broadcast" },
    @{ IP="192.168.1.0";  Mask="255.255.255.0";   Pfx=24; Role="Network_ID" },
    @{ IP="192.168.1.255";Mask="255.255.255.0";   Pfx=24; Role="Broadcast" },
    @{ IP="192.168.1.4";  Mask="255.255.255.252"; Pfx=30; Role="Network_ID" },
    @{ IP="192.168.1.7";  Mask="255.255.255.252"; Pfx=30; Role="Broadcast" },
    @{ IP="192.168.1.0";  Mask="255.255.255.254"; Pfx=31; Role="P2P_AllZeros_31" },
    @{ IP="192.168.1.1";  Mask="255.255.255.254"; Pfx=31; Role="P2P_AllOnes_31" }
)

if ($WhatIfOnly) {
    Write-Host "DRY RUN ONLY (no interface modified). Cases planned:" -ForegroundColor Yellow
    $cases | ForEach-Object { [PSCustomObject]$_ } | Format-Table -AutoSize
    exit 0
}

$rows = New-Object System.Collections.Generic.List[object]
foreach ($c in $cases) {
    # Test netsh
    $netshOut = & netsh interface ipv4 set address name="$AdapterAlias" source=static address=$($c.IP) mask=$($c.Mask) 2>&1
    $netshOk = ($LASTEXITCODE -eq 0)

    # Reset cleanly via Remove-NetIPAddress if needed
    Get-NetIPAddress -InterfaceAlias $AdapterAlias -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue

    # Test PowerShell New-NetIPAddress
    $psErr = $null
    try {
        New-NetIPAddress -InterfaceAlias $AdapterAlias -IPAddress $c.IP -PrefixLength $c.Pfx -ErrorAction Stop | Out-Null
        $psOk = $true
    } catch {
        $psOk = $false
        $psErr = $_.Exception.Message -replace "[\r\n]+"," "
    }

    $rows.Add([PSCustomObject]@{
        IP           = $c.IP
        Mask         = $c.Mask
        PrefixLength = $c.Pfx
        Role         = $c.Role
        Netsh_Accept = $netshOk
        Netsh_Msg    = ($netshOut -join " ")
        PS_Accept    = $psOk
        PS_Msg       = $psErr
    })

    Get-NetIPAddress -InterfaceAlias $AdapterAlias -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue
}

$rows | Export-Csv -NoTypeInformation -Encoding UTF8 -Path $OutputCsv
Write-Host "Saved results to $OutputCsv" -ForegroundColor Green
