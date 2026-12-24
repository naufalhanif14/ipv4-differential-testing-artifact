"""
Check silent semantic value divergence on leading-zero and shorthand IPv4 inputs
across Winsock inet_aton, .NET Framework System.Net.IPAddress, and Java 25 Inet4Address.ofLiteral.
"""
import json
import socket
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"

PROBES = [
    "010.0.0.1",
    "0177.0.0.1",
    "012.012.012.012",
    "192.168.010.1",
    "192.168.01.1",
    "192.168.1.07",
    "192.168.1.08",
    "192.168.1.09",
    "0255.255.255.0",
    "0300.0250.01.01",
    "127.1",
    "192.168.1",
    "3232235776",
    "0xc0a80101",
]

probe_path = RESULTS_DIR / "semantic_probes.json"
probe_path.write_text(json.dumps(PROBES, indent=2), encoding="utf-8")

# 1. Winsock inet_aton
aton_out = {}
for s in PROBES:
    try:
        aton_out[s] = socket.inet_ntoa(socket.inet_aton(s))
    except Exception:
        aton_out[s] = "REJECTED"

# 2. .NET TryParse via PowerShell
ps_script = f'''
$items = ConvertFrom-Json (Get-Content -Raw -Encoding UTF8 "{probe_path}")
$map = @{{}}
foreach ($s in $items) {{
    $p = $null
    if ([System.Net.IPAddress]::TryParse([string]$s, [ref]$p) -and $p.AddressFamily -eq [System.Net.Sockets.AddressFamily]::InterNetwork) {{
        $map[$s] = $p.IPAddressToString
    }} else {{
        $map[$s] = "REJECTED"
    }}
}}
$map | ConvertTo-Json -Compress
'''
ps_proc = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, check=True)
dotnet_out = json.loads(ps_proc.stdout.strip())

# 3. Java 25 Inet4Address.ofLiteral
java_src = BASE_DIR / "java_validator" / "ResolveIPv4.java"
java_src.write_text(r'''
import java.net.Inet4Address;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class ResolveIPv4 {
    public static void main(String[] args) throws Exception {
        String content = Files.readString(Path.of(args[0]), StandardCharsets.UTF_8);
        String[] lines = content.split("\n");
        StringBuilder sb = new StringBuilder("{");
        boolean first = true;
        for (String raw : lines) {
            String t = raw.trim();
            if (t.startsWith("\"")) {
                int end = t.lastIndexOf('"');
                if (end > 0) {
                    String s = t.substring(1, end);
                    String res;
                    try {
                        Inet4Address addr = Inet4Address.ofLiteral(s);
                        res = addr.getHostAddress();
                    } catch (Exception e) {
                        res = "REJECTED";
                    }
                    if (!first) sb.append(",");
                    first = false;
                    sb.append("\"").append(s).append("\":\"").append(res).append("\"");
                }
            }
        }
        sb.append("}");
        System.out.print(sb.toString());
    }
}
''', encoding="utf-8")

subprocess.run(["javac", str(java_src)], check=True)
java_proc = subprocess.run(["java", "-cp", str(BASE_DIR / "java_validator"), "ResolveIPv4", str(probe_path)], capture_output=True, text=True, check=True)
java_out = json.loads(java_proc.stdout.strip())

rows = []
for s in PROBES:
    a, d, j = aton_out[s], dotnet_out[s], java_out[s]
    accepted_vals = {v for v in (a, d, j) if v != "REJECTED"}
    rows.append({
        "input": s,
        "winsock_inet_aton": a,
        "dotnet_ipaddress": d,
        "java25_ofLiteral": j,
        "value_mismatch": len(accepted_vals) > 1,
        "accept_reject_mismatch": (0 < len([v for v in (a, d, j) if v != "REJECTED"]) < 3),
    })

out_path = RESULTS_DIR / "semantic_divergence.json"
out_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
for r in rows:
    flag = "VALUE_MISMATCH!" if r["value_mismatch"] else ("ACC/REJ_DIFF" if r["accept_reject_mismatch"] else "same")
    print(f"{r['input']:18s} | aton={r['winsock_inet_aton']:15s} | dotnet={r['dotnet_ipaddress']:15s} | java={r['java25_ofLiteral']:15s} | {flag}")
