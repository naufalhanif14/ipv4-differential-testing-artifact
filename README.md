# Reproducible Artifact: IPv4 Differential Testing & RFC Oracle

This directory contains the exact scripts, test corpora, and raw outputs used in the manuscript:
**"Differential Testing of IPv4 Input Validation and Host-Assignability Inconsistencies: From a Windows 11 Settings Case Study to Cross-Validator Analysis"** (formatted for *Journal of Universal Computer Science*, J.UCS).

## Files
- `ipv4_oracle.py`: Generates the 125-vector syntax corpus (`S1`-`S6`) and 203-vector host-assignability corpus (`H1`-`H5`), evaluates Python `ipaddress`, Winsock `inet_aton`, Winsock `inet_pton`, and invokes the `.NET`, `Node.js`, and `Java` adapters.
- `dotnet_validator.ps1`: .NET Framework `System.Net.IPAddress.TryParse` adapter (PowerShell 5.1).
- `node_validator.js`: Node.js `net.isIPv4` adapter.
- `java_validator/CheckIPv4.java`: Java 25 `Inet4Address.ofLiteral` adapter.
- `semantic_divergence.py`: Resolves 14 ambiguous probes across Winsock `inet_aton`, `.NET`, and Java 25 (`ResolveIPv4.java`).
- `generate_figures.py`: Generates Figures 3, 4, 5, and 6 at 300 DPI.
- `build_jucs_manuscript.py`: Builds both the J.UCS-formatted `.docx` and `.tex` manuscripts directly from `results/summary.json` and `results/semantic_divergence.json`.
- `collect_os_interface_results.ps1`: Optional Windows CLI harness (`netsh` and `New-NetIPAddress`). Run **only** inside an isolated disposable VM (supports `-WhatIfOnly` dry run).
- `collect_os_interface_results.sh`: Optional Linux CLI harness (`iproute2`). Run **only** on an isolated `dummy0` interface inside a disposable VM.

## Reproducing All Measured Results
```powershell
javac "artifact\java_validator\CheckIPv4.java"
python "artifact\ipv4_oracle.py"
python "artifact\semantic_divergence.py"
python "artifact\generate_figures.py"
python "artifact\build_jucs_manuscript.py"
```

## Safety Notice
`ipv4_oracle.py`, `semantic_divergence.py`, `generate_figures.py`, and `build_jucs_manuscript.py` are strictly **read-only** and do not modify any network interface settings.
