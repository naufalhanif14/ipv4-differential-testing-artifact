"""
RFC-based IPv4 differential testing oracle and corpus generator.

Evaluates syntax-level IPv4 literal parsing across multiple independent
implementations (Python ipaddress, Winsock inet_aton, Winsock inet_pton,
.NET System.Net.IPAddress, Node.js net.isIPv4, Java Inet4Address.ofLiteral)
and evaluates semantic (IPv4, prefix/mask) host-assignability rules derived
from RFC 791, RFC 950, RFC 1122, RFC 1812, RFC 3021, RFC 4632, and RFC 6890.

Safe and read-only: performs no modifications to any network interface.
"""

from __future__ import annotations

import csv
import ipaddress
import json
import os
import re
import socket
import subprocess
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

STRICT_DOTTED_QUAD_RE = re.compile(
    r"(?:0|[1-9][0-9]{0,2})\.(?:0|[1-9][0-9]{0,2})\.(?:0|[1-9][0-9]{0,2})\.(?:0|[1-9][0-9]{0,2})"
)


@dataclass
class SyntaxVector:
    vector_id: str
    category: str
    input_str: str
    rfc_strict_syntax: bool
    note: str


@dataclass
class HostVector:
    vector_id: str
    category: str
    ip_str: str
    mask_str: str
    prefix_len: Optional[int]
    valid_mask: bool
    rfc_classic_host_assignable: bool
    rfc_modern_p2p_assignable: bool
    role: str
    rfc_refs: str


def is_rfc_strict_dotted_quad(value: str) -> bool:
    """RFC 3986 / canonical IPv4 dotted-decimal: 4 decimal octets 0..255, no leading zeros."""
    if not STRICT_DOTTED_QUAD_RE.fullmatch(value):
        return False
    return all(0 <= int(part) <= 255 for part in value.split("."))


def is_valid_contiguous_mask(mask_str: str) -> Tuple[bool, Optional[int]]:
    """Checks whether mask_str is a canonical contiguous 32-bit IPv4 subnet mask."""
    if not is_rfc_strict_dotted_quad(mask_str):
        return False, None
    mask_int = int(ipaddress.IPv4Address(mask_str))
    # Contiguous leading 1s followed by trailing 0s in 32-bit representation
    inv = (~mask_int) & 0xFFFFFFFF
    if (inv & (inv + 1)) != 0:
        return False, None
    prefix_len = bin(mask_int).count("1")
    return True, prefix_len


def build_syntax_corpus() -> List[SyntaxVector]:
    vectors: List[SyntaxVector] = []

    def add(cat: str, items: List[Tuple[str, str]]) -> None:
        for val, note in items:
            vectors.append(
                SyntaxVector(
                    vector_id=f"S{len(vectors) + 1:03d}",
                    category=cat,
                    input_str=val,
                    rfc_strict_syntax=is_rfc_strict_dotted_quad(val),
                    note=note,
                )
            )

    add("S1_Canonical_Valid", [
        ("192.168.1.0", "RFC 1918 /27 network ID in case study"),
        ("192.168.1.1", "RFC 1918 typical first host"),
        ("192.168.1.30", "RFC 1918 /27 last usable host"),
        ("192.168.1.31", "RFC 1918 /27 broadcast address in case study"),
        ("192.168.1.255", "RFC 1918 /24 broadcast address"),
        ("10.0.0.1", "RFC 1918 Class A private host"),
        ("172.16.0.1", "RFC 1918 Class B private host"),
        ("192.0.2.1", "RFC 5737 TEST-NET-1"),
        ("198.51.100.1", "RFC 5737 TEST-NET-2"),
        ("203.0.113.1", "RFC 5737 TEST-NET-3"),
        ("8.8.8.8", "Public unicast DNS address"),
        ("1.1.1.1", "Public unicast address"),
        ("169.254.1.1", "RFC 3927 link-local address"),
        ("100.64.0.1", "RFC 6598 shared address space"),
        ("192.88.99.1", "Legacy 6to4 relay anycast"),
        ("198.18.0.1", "Benchmarking block RFC 2544"),
        ("0.0.0.0", "RFC 1122 unspecified/this-host"),
        ("0.1.2.3", "RFC 1122/6890 this-network block"),
        ("127.0.0.0", "RFC 1122 loopback network ID"),
        ("127.0.0.1", "RFC 1122 loopback host"),
        ("127.255.255.255", "RFC 1122 loopback top address"),
        ("224.0.0.1", "Multicast all-hosts"),
        ("239.255.255.255", "Organization-local multicast"),
        ("240.0.0.1", "Reserved for future use (Class E)"),
        ("255.255.255.255", "Limited broadcast RFC 919"),
        ("255.255.255.224", "Canonical /27 subnet mask"),
        ("255.255.255.254", "Canonical /31 subnet mask"),
        ("255.255.255.252", "Canonical /30 subnet mask"),
        ("255.0.0.0", "Canonical /8 subnet mask"),
        ("192.168.100.200", "Canonical multi-digit octets"),
    ])

    add("S2_Leading_Zero_Octal", [
        ("010.0.0.1", "Leading zero (octal 8 vs decimal 10)"),
        ("192.168.01.1", "Leading zero in 3rd octet"),
        ("192.168.001.001", "Zero-padded 3-digit octets"),
        ("192.168.1.00", "Double zero in last octet"),
        ("192.168.1.01", "Octal 1 in last octet"),
        ("192.168.1.07", "Valid octal digit 7"),
        ("192.168.1.08", "Invalid octal digit 8 with leading zero"),
        ("192.168.1.09", "Invalid octal digit 9 with leading zero"),
        ("0177.0.0.1", "Octal representation of 127.0.0.1"),
        ("0300.0250.01.01", "Full octal 192.168.1.1"),
        ("0300.0250.01.00", "Full octal 192.168.1.0"),
        ("00.00.00.00", "Zero-padded unspecified"),
        ("012.012.012.012", "Octal 10.10.10.10 vs 12.12.12.12"),
        ("127.0.0.01", "Zero-padded loopback"),
        ("0000.0.0.1", "Four-digit zero-padded octet"),
        ("192.168.010.1", "Octal 8 vs decimal 10 in 3rd octet"),
        ("0255.255.255.0", "Valid octal 173 vs decimal 255 ambiguity"),
        ("0377.0377.0377.0377", "Octal 255.255.255.255"),
        ("0400.0.0.1", "Octal 256 overflow"),
        ("192.000.001.002", "Multiple zero-padded octets"),
    ])

    add("S3_Shorthand_Multipart", [
        ("127.1", "BSD 2-part loopback shorthand"),
        ("127.0.1", "BSD 3-part loopback shorthand"),
        ("192.168.1", "BSD 3-part shorthand"),
        ("192.168.0", "BSD 3-part zero host"),
        ("10.1", "BSD 2-part Class A shorthand"),
        ("10.0.1", "BSD 3-part Class A shorthand"),
        ("1.2", "BSD 2-part generic"),
        ("1.2.3", "BSD 3-part generic"),
        ("0", "Single-integer zero"),
        ("1", "Single-integer one"),
        ("255", "Single-integer 255"),
        ("256", "Single-integer 256"),
        ("167772161", "32-bit decimal 10.0.0.1"),
        ("2130706433", "32-bit decimal 127.0.0.1"),
        ("3232235776", "32-bit decimal 192.168.1.0"),
        ("3232235807", "32-bit decimal 192.168.1.31"),
        ("4294967295", "32-bit max uint32 (255.255.255.255)"),
        ("192.65536", "2-part with 16-bit suffix"),
        ("192.168.257", "3-part with 16-bit suffix"),
        ("127.65535", "2-part with max 16-bit"),
    ])

    add("S4_Hex_Mixed_Base", [
        ("0x7f.0.0.1", "Hex first octet loopback"),
        ("0x7f.1", "Hex 2-part loopback"),
        ("0xc0.0xa8.0x01.0x00", "Full hex 192.168.1.0"),
        ("0xc0.0xa8.0x01.0x1f", "Full hex 192.168.1.31"),
        ("0xC0.168.1.1", "Uppercase hex mixed decimal"),
        ("0xc0a80101", "32-bit hex 192.168.1.1"),
        ("0x7f000001", "32-bit hex 127.0.0.1"),
        ("0xffffffff", "32-bit hex broadcast"),
        ("0177.0x0.0.1", "Mixed octal, hex, decimal"),
        ("192.168.0x1.0", "Inline hex octet"),
        ("0X0A.0.0.1", "Uppercase 0X prefix"),
        ("0x0.0x0.0x0.0x0", "All-hex unspecified"),
        ("0x100.0.0.1", "Hex octet overflow (256)"),
        ("0x100000000", "33-bit hex overflow"),
        ("0xgg.0.0.1", "Invalid hex digits"),
    ])

    add("S5_Out_Of_Range", [
        ("256.0.0.1", "First octet > 255"),
        ("192.256.1.1", "Second octet > 255"),
        ("192.168.256.1", "Third octet > 255"),
        ("192.168.1.256", "Fourth octet > 255"),
        ("255.255.255.256", "Mask-like octet > 255"),
        ("999.999.999.999", "All octets > 255"),
        ("4294967296", "32-bit decimal overflow (2^32)"),
        ("-1.0.0.1", "Negative first octet"),
        ("192.168.-1.1", "Negative third octet"),
        ("192.168.1.-1", "Negative fourth octet"),
        ("192.65536.1", "3-part second octet overflow"),
        ("192.168.65536", "3-part last part > 65535"),
        ("127.16777216", "2-part last part > 16777215"),
        ("1000000000000", "Way beyond 32-bit uint"),
        ("192.168.1.300", "Simple >255 final octet"),
    ])

    add("S6_Malformed_Delim_Misc", [
        ("", "Empty string"),
        ("   ", "Whitespace only"),
        ("192.168.1.1.", "Trailing dot"),
        (".192.168.1.1", "Leading dot"),
        ("192.168..1.1", "Double dot"),
        ("192.168.1.1.1", "Five octets"),
        (" 192.168.1.1", "Leading space"),
        ("192.168.1.1 ", "Trailing space"),
        ("192.168.1.1\n", "Trailing newline"),
        ("192.168. 1.1", "Internal space"),
        ("192.168.1.a", "Alphabetic octet"),
        ("192.168.1.1/24", "CIDR suffix included"),
        ("192.168.1.1:80", "Port suffix included"),
        ("[192.168.1.1]", "Bracketed literal"),
        ("+192.168.1.1", "Leading plus sign"),
        ("192.168.+1.1", "Plus sign inside octet"),
        ("192.168.1.1\x00", "Embedded null byte"),
        ("192,168,1,1", "Comma delimiter"),
        ("192.168.1.1\t", "Trailing tab"),
        ("localhost", "Hostname instead of IP"),
        ("::1", "IPv6 loopback"),
        ("::ffff:192.168.1.1", "IPv4-mapped IPv6"),
        ("192.168.1.1%", "Trailing percent"),
        ("192.168.1.1%1", "Zone ID appended to IPv4"),
        ("0..0.1", "Empty inner octets"),
    ])

    return vectors


def classify_special_block(ip_obj: ipaddress.IPv4Address) -> Optional[Tuple[str, str]]:
    """Checks IANA RFC 6890 special-purpose non-unicast-host blocks."""
    checks = [
        (ipaddress.IPv4Network("0.0.0.0/8"), "RFC6890_ThisNetwork", "RFC 1122/6890"),
        (ipaddress.IPv4Network("127.0.0.0/8"), "RFC6890_Loopback", "RFC 1122/6890"),
        (ipaddress.IPv4Network("224.0.0.0/4"), "RFC6890_Multicast", "RFC 5771/6890"),
        (ipaddress.IPv4Network("240.0.0.0/4"), "RFC6890_Reserved", "RFC 1112/6890"),
        (ipaddress.IPv4Network("255.255.255.255/32"), "RFC6890_LimitedBroadcast", "RFC 919/6890"),
    ]
    for net, label, ref in checks:
        if ip_obj in net:
            return label, ref
    return None


def evaluate_host_oracle(ip_str: str, mask_str: str) -> Tuple[Optional[int], bool, bool, bool, str, str]:
    """
    Returns (prefix_len, valid_mask, classic_assignable, modern_p2p_assignable, role, rfc_refs).
    """
    valid_mask, prefix_len = is_valid_contiguous_mask(mask_str)
    if not is_rfc_strict_dotted_quad(ip_str):
        return prefix_len, valid_mask, False, False, "Invalid_IP_Syntax", "RFC 791/3986"
    if not valid_mask or prefix_len is None:
        return prefix_len, False, False, False, "Invalid_Subnet_Mask", "RFC 950/4632"

    ip_obj = ipaddress.IPv4Address(ip_str)
    net = ipaddress.IPv4Network((ip_obj, prefix_len), strict=False)
    special = classify_special_block(ip_obj)
    if special is not None:
        return prefix_len, True, False, False, special[0], special[1]

    if prefix_len == 32:
        return prefix_len, True, True, True, "Host_Route_32", "RFC 4632/6890"
    if prefix_len == 31:
        # RFC 3021 allows both addresses on point-to-point /31 links; classic RFC 950 rejects both
        role = "P2P_AllZeros_31" if ip_obj == net.network_address else "P2P_AllOnes_31"
        return prefix_len, True, False, True, role, "RFC 950/3021"
    if prefix_len == 0:
        return prefix_len, True, False, False, "Default_Route_0", "RFC 1122/4632"

    if ip_obj == net.network_address:
        return prefix_len, True, False, False, "Network_ID", "RFC 950/1812"
    if ip_obj == net.broadcast_address:
        return prefix_len, True, False, False, "Broadcast_Address", "RFC 950/1812"
    return prefix_len, True, True, True, "Usable_Host", "RFC 950/4632"


def build_host_corpus() -> List[HostVector]:
    vectors: List[HostVector] = []
    seen = set()

    def add(cat: str, ip_str: str, mask_str: str) -> None:
        key = (cat, ip_str, mask_str)
        if key in seen:
            return
        seen.add(key)
        prefix_len, valid_mask, classic_ok, p2p_ok, role, refs = evaluate_host_oracle(ip_str, mask_str)
        vectors.append(HostVector(
            vector_id=f"H{len(vectors) + 1:03d}",
            category=cat,
            ip_str=ip_str,
            mask_str=mask_str,
            prefix_len=prefix_len,
            valid_mask=valid_mask,
            rfc_classic_host_assignable=classic_ok,
            rfc_modern_p2p_assignable=p2p_ok,
            role=role,
            rfc_refs=refs,
        ))

    # H1: Exhaustive sweep of case-study /27 subnet (192.168.1.0 - 192.168.1.31)
    for last in range(32):
        add("H1_CaseStudy_27_Exhaustive", f"192.168.1.{last}", "255.255.255.224")

    # H2: Boundary sweep across all CIDR prefix lengths /0 to /32
    for pfx in range(33):
        net = ipaddress.IPv4Network(f"192.0.2.0/{pfx}", strict=False)
        mask_str = str(net.netmask)
        if pfx == 32:
            add("H2_All_CIDR_Boundaries", str(net.network_address), mask_str)
        elif pfx == 31:
            add("H2_All_CIDR_Boundaries", str(net.network_address), mask_str)
            add("H2_All_CIDR_Boundaries", str(net.broadcast_address), mask_str)
        else:
            add("H2_All_CIDR_Boundaries", str(net.network_address), mask_str)
            add("H2_All_CIDR_Boundaries", str(net.network_address + 1), mask_str)
            add("H2_All_CIDR_Boundaries", str(net.broadcast_address - 1), mask_str)
            add("H2_All_CIDR_Boundaries", str(net.broadcast_address), mask_str)

    # H3: RFC 1918 private subnet boundary cases (/8, /12, /16, /24, /25, /26, /28, /29, /30)
    private_cases = [
        ("10.0.0.0", "255.0.0.0"), ("10.0.0.1", "255.0.0.0"),
        ("10.255.255.254", "255.0.0.0"), ("10.255.255.255", "255.0.0.0"),
        ("172.16.0.0", "255.240.0.0"), ("172.31.255.255", "255.240.0.0"),
        ("192.168.0.0", "255.255.0.0"), ("192.168.255.255", "255.255.0.0"),
        ("192.168.1.0", "255.255.255.0"), ("192.168.1.1", "255.255.255.0"),
        ("192.168.1.254", "255.255.255.0"), ("192.168.1.255", "255.255.255.0"),
        ("192.168.1.128", "255.255.255.128"), ("192.168.1.255", "255.255.255.128"),
        ("192.168.1.64", "255.255.255.192"), ("192.168.1.127", "255.255.255.192"),
        ("192.168.1.32", "255.255.255.240"), ("192.168.1.47", "255.255.255.240"),
        ("192.168.1.8", "255.255.255.248"), ("192.168.1.15", "255.255.255.248"),
        ("192.168.1.4", "255.255.255.252"), ("192.168.1.5", "255.255.255.252"),
        ("192.168.1.6", "255.255.255.252"), ("192.168.1.7", "255.255.255.252"),
    ]
    for ip_s, mask_s in private_cases:
        add("H3_Private_RFC1918", ip_s, mask_s)

    # H4: RFC 6890 special-purpose address blocks
    special_cases = [
        ("0.0.0.0", "255.0.0.0"), ("0.0.0.1", "255.0.0.0"),
        ("127.0.0.0", "255.0.0.0"), ("127.0.0.1", "255.0.0.0"),
        ("127.255.255.255", "255.0.0.0"),
        ("169.254.0.0", "255.255.0.0"), ("169.254.1.1", "255.255.0.0"),
        ("169.254.255.255", "255.255.0.0"),
        ("224.0.0.1", "255.255.255.0"), ("239.0.0.1", "255.255.255.0"),
        ("240.0.0.1", "255.255.255.0"), ("255.255.255.255", "255.255.255.255"),
    ]
    for ip_s, mask_s in special_cases:
        add("H4_Special_RFC6890", ip_s, mask_s)

    # H5: Non-contiguous & invalid subnet masks
    invalid_masks = [
        ("192.168.1.10", "255.255.0.255"),
        ("192.168.1.10", "255.0.255.0"),
        ("192.168.1.10", "255.255.255.1"),
        ("192.168.1.10", "255.255.255.129"),
        ("192.168.1.10", "127.0.0.0"),
        ("192.168.1.10", "255.255.255.256"),
        ("192.168.1.10", "255.255.255.01"),
        ("192.168.1.10", "0.255.255.255"),
    ]
    for ip_s, mask_s in invalid_masks:
        add("H5_Invalid_Masks", ip_s, mask_s)

    return vectors


def run_python_ipaddress(inputs: List[str]) -> List[bool]:
    out = []
    for s in inputs:
        try:
            ipaddress.IPv4Address(s)
            out.append(True)
        except Exception:
            out.append(False)
    return out


def run_winsock_inet_aton(inputs: List[str]) -> List[bool]:
    out = []
    for s in inputs:
        try:
            socket.inet_aton(s)
            out.append(True)
        except Exception:
            out.append(False)
    return out


def run_winsock_inet_pton(inputs: List[str]) -> List[bool]:
    out = []
    for s in inputs:
        try:
            socket.inet_pton(socket.AF_INET, s)
            out.append(True)
        except Exception:
            out.append(False)
    return out


def run_external_json_validator(cmd: List[str], inputs: List[str]) -> List[bool]:
    proc = subprocess.run(
        cmd,
        input=json.dumps(inputs),
        text=True,
        capture_output=True,
        check=True,
        timeout=60,
    )
    return [bool(x) for x in json.loads(proc.stdout.strip())]


def main() -> None:
    syntax_vectors = build_syntax_corpus()
    inputs = [v.input_str for v in syntax_vectors]

    # Save corpus JSON for external validators
    corpus_path = RESULTS_DIR / "syntax_inputs.json"
    corpus_path.write_text(json.dumps(inputs, ensure_ascii=False, indent=2), encoding="utf-8")

    # Run all 6 validators
    results: Dict[str, List[bool]] = {
        "RFC_Strict": [v.rfc_strict_syntax for v in syntax_vectors],
        "Python_ipaddress": run_python_ipaddress(inputs),
        "Winsock_inet_aton": run_winsock_inet_aton(inputs),
        "Winsock_inet_pton": run_winsock_inet_pton(inputs),
        "DotNet_IPAddress": run_external_json_validator(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(BASE_DIR / "dotnet_validator.ps1"), str(corpus_path)],
            inputs,
        ),
        "NodeJS_net_isIPv4": run_external_json_validator(
            ["node", str(BASE_DIR / "node_validator.js"), str(corpus_path)],
            inputs,
        ),
        "Java_InetAddress_ofLiteral": run_external_json_validator(
            ["java", "-cp", str(BASE_DIR / "java_validator"), "CheckIPv4", str(corpus_path)],
            inputs,
        ),
    }

    validators = [k for k in results if k != "RFC_Strict"]

    # Write detailed syntax CSV
    syntax_csv = RESULTS_DIR / "syntax_differential_results.csv"
    with syntax_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["vector_id", "category", "input_str", "note", "RFC_Strict"] + validators + ["n_accept", "differential_disagreement"])
        for i, v in enumerate(syntax_vectors):
            row_vals = [results[k][i] for k in validators]
            n_acc = sum(1 for x in row_vals if x)
            disagree = (0 < n_acc < len(validators))
            writer.writerow(
                [v.vector_id, v.category, repr(v.input_str)[1:-1], v.note, int(v.rfc_strict_syntax)]
                + [int(x) for x in row_vals]
                + [n_acc, int(disagree)]
            )

    # Summarize syntax results
    summary_syntax = {"total_vectors": len(syntax_vectors), "validators": {}, "by_category": {}, "disagreement_count": 0}
    disagreements = []
    for i, v in enumerate(syntax_vectors):
        row_vals = [results[k][i] for k in validators]
        if 0 < sum(row_vals) < len(validators):
            summary_syntax["disagreement_count"] += 1
            disagreements.append({
                "vector_id": v.vector_id,
                "category": v.category,
                "input": v.input_str,
                "rfc_strict": v.rfc_strict_syntax,
                "results": {k: results[k][i] for k in validators},
            })

    for k in validators:
        tp = fp = tn = fn = 0
        for i, v in enumerate(syntax_vectors):
            pred = results[k][i]
            gold = v.rfc_strict_syntax
            if pred and gold:
                tp += 1
            elif pred and not gold:
                fp += 1
            elif not pred and not gold:
                tn += 1
            else:
                fn += 1
        summary_syntax["validators"][k] = {
            "accepted": tp + fp,
            "rejected": tn + fn,
            "tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "agreement_with_rfc": round((tp + tn) / len(syntax_vectors) * 100, 2),
        }

    cats = sorted(set(v.category for v in syntax_vectors))
    for cat in cats:
        idxs = [i for i, v in enumerate(syntax_vectors) if v.category == cat]
        cat_info = {"total": len(idxs), "disagreements": 0, "accepted": {}}
        for i in idxs:
            row_vals = [results[k][i] for k in validators]
            if 0 < sum(row_vals) < len(validators):
                cat_info["disagreements"] += 1
        for k in validators:
            cat_info["accepted"][k] = sum(1 for i in idxs if results[k][i])
        summary_syntax["by_category"][cat] = cat_info

    # Pairwise disagreement matrix
    pairwise = {}
    for a in validators:
        pairwise[a] = {}
        for b in validators:
            pairwise[a][b] = sum(1 for i in range(len(syntax_vectors)) if results[a][i] != results[b][i])
    summary_syntax["pairwise_disagreements"] = pairwise

    # Part B: Host-assignability corpus evaluation
    host_vectors = build_host_corpus()
    host_csv = RESULTS_DIR / "host_assignability_results.csv"
    py_iface_syntax_ok = 0
    py_net_strict_ok = 0
    broadcast_only_bug_fp = 0
    network_id_accepted_by_buggy_model = 0
    classic_reject_count = 0
    p2p_diff_count = 0

    host_rows = []
    with host_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "vector_id", "category", "ip_str", "mask_str", "prefix_len", "valid_mask",
            "role", "rfc_refs", "RFC_Classic_Host", "RFC_Modern_P2P",
            "Python_IPv4Interface_Accepts", "Python_IPv4Network_Strict_Accepts",
            "BroadcastOnly_Model_Accepts"
        ])
        for hv in host_vectors:
            # What Python ipaddress.IPv4Interface accepts (checks syntax + contiguous mask, NOT host assignability)
            try:
                ipaddress.IPv4Interface(f"{hv.ip_str}/{hv.mask_str}")
                py_if = True
            except Exception:
                py_if = False

            # What Python ipaddress.IPv4Network(..., strict=True) accepts (ONLY network IDs!)
            try:
                ipaddress.IPv4Network(f"{hv.ip_str}/{hv.mask_str}", strict=True)
                py_net_strict = True
            except Exception:
                py_net_strict = False

            # Simulated asymmetric Settings-like bug model (rejects invalid mask, special blocks? Wait:
            # strictly models ONLY the missing network-ID check while rejecting broadcast address for /0../30)
            if not hv.valid_mask or not is_rfc_strict_dotted_quad(hv.ip_str):
                bcast_only = False
            else:
                bcast_only = (hv.role not in {"Broadcast_Address", "RFC6890_LimitedBroadcast"})

            if py_if:
                py_iface_syntax_ok += 1
            if py_net_strict:
                py_net_strict_ok += 1
            if bcast_only and not hv.rfc_classic_host_assignable:
                broadcast_only_bug_fp += 1
            if bcast_only and hv.role == "Network_ID":
                network_id_accepted_by_buggy_model += 1
            if not hv.rfc_classic_host_assignable:
                classic_reject_count += 1
            if hv.rfc_classic_host_assignable != hv.rfc_modern_p2p_assignable:
                p2p_diff_count += 1

            writer.writerow([
                hv.vector_id, hv.category, hv.ip_str, hv.mask_str,
                hv.prefix_len if hv.prefix_len is not None else "",
                int(hv.valid_mask), hv.role, hv.rfc_refs,
                int(hv.rfc_classic_host_assignable), int(hv.rfc_modern_p2p_assignable),
                int(py_if), int(py_net_strict), int(bcast_only),
            ])
            host_rows.append({
                "category": hv.category,
                "role": hv.role,
                "rfc_classic": hv.rfc_classic_host_assignable,
                "rfc_p2p": hv.rfc_modern_p2p_assignable,
                "py_if": py_if,
                "py_net_strict": py_net_strict,
            })

    summary_host = {
        "total_vectors": len(host_vectors),
        "rfc_classic_assignable": sum(1 for hv in host_vectors if hv.rfc_classic_host_assignable),
        "rfc_classic_rejected": classic_reject_count,
        "rfc_modern_p2p_diff_count": p2p_diff_count,
        "python_ipv4interface_accepted": py_iface_syntax_ok,
        "python_ipv4interface_over_accept_vs_classic": sum(
            1 for r in host_rows if r["py_if"] and not r["rfc_classic"]
        ),
        "python_ipv4network_strict_accepted": py_net_strict_ok,
        "broadcast_only_model_false_accepts_vs_classic": broadcast_only_bug_fp,
        "network_id_vectors_accepted_by_broadcast_only_model": network_id_accepted_by_buggy_model,
        "by_category": {},
    }
    for cat in sorted(set(hv.category for hv in host_vectors)):
        sub = [hv for hv in host_vectors if hv.category == cat]
        sub_r = [r for r in host_rows if r["category"] == cat]
        summary_host["by_category"][cat] = {
            "total": len(sub),
            "rfc_classic_ok": sum(1 for x in sub if x.rfc_classic_host_assignable),
            "rfc_p2p_ok": sum(1 for x in sub if x.rfc_modern_p2p_assignable),
            "py_iface_ok": sum(1 for x in sub_r if x["py_if"]),
            "py_net_strict_ok": sum(1 for x in sub_r if x["py_net_strict"]),
        }

    # Verify Java/Node/DotNet notes cleanly
    summary_all = {
        "syntax": summary_syntax,
        "sample_disagreements": disagreements[:30],
        "host_assignability": summary_host,
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary_all, indent=2), encoding="utf-8")
    print("DONE")
    print(json.dumps(summary_all["syntax"]["validators"], indent=2))
    print("Total syntax vectors:", summary_syntax["total_vectors"], "Disagreements:", summary_syntax["disagreement_count"])
    print("Host summary:", json.dumps({k: v for k, v in summary_host.items() if k != "by_category"}, indent=2))


if __name__ == "__main__":
    main()
