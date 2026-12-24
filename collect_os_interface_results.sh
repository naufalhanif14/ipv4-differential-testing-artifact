#!/usr/bin/env bash
# Optional disposable-VM harness for Linux CLI IPv4 host validation.
# Run ONLY on an isolated dummy interface (e.g., `ip link add dummy0 type dummy`).
set -u

IFACE="${1:-dummy0}"
OUT="${2:-linux_cli_results.csv}"

echo "ip,prefix,role,iproute2_accept,iproute2_msg" > "$OUT"

test_case() {
  local ip="$1" pfx="$2" role="$3"
  sudo ip addr flush dev "$IFACE" >/dev/null 2>&1 || true
  local msg
  if msg=$(sudo ip addr add "${ip}/${pfx}" dev "$IFACE" 2>&1); then
    echo "${ip},${pfx},${role},1,\"${msg}\"" >> "$OUT"
    sudo ip addr del "${ip}/${pfx}" dev "$IFACE" >/dev/null 2>&1 || true
  else
    msg="${msg//\"/\'}"
    echo "${ip},${pfx},${role},0,\"${msg}\"" >> "$OUT"
  fi
}

test_case "192.168.1.0"   27 "Network_ID"
test_case "192.168.1.1"   27 "First_Host"
test_case "192.168.1.30"  27 "Last_Host"
test_case "192.168.1.31"  27 "Broadcast"
test_case "192.168.1.0"   24 "Network_ID"
test_case "192.168.1.255" 24 "Broadcast"
test_case "192.168.1.4"   30 "Network_ID"
test_case "192.168.1.7"   30 "Broadcast"
test_case "192.168.1.0"   31 "P2P_AllZeros_31"
test_case "192.168.1.1"   31 "P2P_AllOnes_31"

echo "Saved results to $OUT"
