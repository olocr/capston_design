#!/bin/bash

ONOS="127.0.0.1:8181"
AUTH="onos:rocks"

echo "=== 플로우 설치 시작 ==="

# ==========================================
# [1/3] ARP
# ==========================================
echo "[1/3] ARP 플로우..."

# s1: h1(port1) → s2,s3,s4 (port2,3,4)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"2"},{"type":"OUTPUT","port":"3"},{"type":"OUTPUT","port":"4"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'

# s1: s2,s3,s4 → h1(port1)
for port in 2 3 4; do
  curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"'$port'"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'
done

# s2: s1(port1) ↔ s5(port2)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000002 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000002","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000002 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000002","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"2"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'

# s3: s1(port1) ↔ s5(port2)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000003 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000003","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000003 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000003","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"2"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'

# s4: s1(port1) ↔ s5(port2)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000004 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000004","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000004 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000004","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"2"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'

# s5: h2(port1) → s2,s3,s4 (port2,3,4)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"2"},{"type":"OUTPUT","port":"3"},{"type":"OUTPUT","port":"4"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'

# s5: s2,s3,s4 → h2(port1)
for port in 2 3 4; do
  curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":50000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"'$port'"},{"type":"ETH_TYPE","ethType":"0x0806"}]}}'
done

echo "  ✓ ARP 완료"

# ==========================================
# [2/3] 기본 IPv4 경로 (Priority 40000)
# ==========================================
echo "[2/3] 기본 IPv4 경로..."

# s1: h1 → s2 (기본)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'

# s1: s2,s3,s4 → h1
for port in 2 3 4; do
  curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"'$port'"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'
done

# s2,s3,s4 양방향
for dpid in 2 3 4; do
  curl -s -X POST http://$ONOS/onos/v1/flows/of:000000000000000$dpid -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:000000000000000'$dpid'","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'
  curl -s -X POST http://$ONOS/onos/v1/flows/of:000000000000000$dpid -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:000000000000000'$dpid'","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"2"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'
done

# s5: s2,s3,s4 → h2(port1)
for port in 2 3 4; do
  curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"1"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"'$port'"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'
done

# s5: h2 → s2(port2) 기본
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":40000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"}]}}'

echo "  ✓ 기본 경로 완료"

# ==========================================
# [3/3] 포트 기반 제어 (Priority 60000)
# ==========================================
echo "[3/3] 포트 기반 제어..."

# s1: TCP 포트별 경로 분리
# 5001 → s2(port2), 5002 → s3(port3), 5003 → s4(port4)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_DST","tcpPort":5001}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"3"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_DST","tcpPort":5002}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000001 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000001","treatment":{"instructions":[{"type":"OUTPUT","port":"4"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_DST","tcpPort":5003}]}}'

echo "  ✓ s1"

# s5: reverse (h2 port1 기준)
# 5001 → s2(port2), 5002 → s3(port3), 5003 → s4(port4)
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"2"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_SRC","tcpPort":5001}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"3"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_SRC","tcpPort":5002}]}}'
curl -s -X POST http://$ONOS/onos/v1/flows/of:0000000000000005 -u $AUTH -H 'Content-Type: application/json' -d '{"priority":60000,"isPermanent":true,"deviceId":"of:0000000000000005","treatment":{"instructions":[{"type":"OUTPUT","port":"4"}]},"selector":{"criteria":[{"type":"IN_PORT","port":"1"},{"type":"ETH_TYPE","ethType":"0x0800"},{"type":"IP_PROTO","protocol":6},{"type":"TCP_SRC","tcpPort":5003}]}}'

echo "  ✓ s5"

echo ""
echo "=== 설치 완료! ==="
