#!/usr/bin/env python3
"""
의도적으로 나쁜 배분 - 비교용
게임 → s4(고지연), 백업 → s2(저지연) 반대로 배분
"""
import requests
import json

ONOS_API = "http://127.0.0.1:8181"
ONOS_AUTH = ("onos", "rocks")

BAD_ASSIGNMENT = [
    {"name": "게임",     "port": 5001, "bw": 5,  "out_port": 4},  # s4 고지연
    {"name": "화상회의", "port": 5002, "bw": 10, "out_port": 4},  # s4 고지연
    {"name": "스트리밍", "port": 5003, "bw": 20, "out_port": 3},  # s3
    {"name": "파일다운", "port": 5004, "bw": 25, "out_port": 2},  # s2 저지연 낭비
    {"name": "백업",     "port": 5005, "bw": 30, "out_port": 2},  # s2 저지연 낭비
]

def install_flow(tcp_port, out_port, priority=60000):
    flow_forward = {
        "priority": priority,
        "isPermanent": True,
        "deviceId": "of:0000000000000001",
        "treatment": {"instructions": [{"type": "OUTPUT", "port": str(out_port)}]},
        "selector": {"criteria": [
            {"type": "IN_PORT", "port": "1"},
            {"type": "ETH_TYPE", "ethType": "0x0800"},
            {"type": "IP_PROTO", "protocol": 6},
            {"type": "TCP_DST", "tcpPort": tcp_port}
        ]}
    }
    flow_reverse = {
        "priority": priority,
        "isPermanent": True,
        "deviceId": "of:0000000000000005",
        "treatment": {"instructions": [{"type": "OUTPUT", "port": str(out_port)}]},
        "selector": {"criteria": [
            {"type": "IN_PORT", "port": "1"},
            {"type": "ETH_TYPE", "ethType": "0x0800"},
            {"type": "IP_PROTO", "protocol": 6},
            {"type": "TCP_SRC", "tcpPort": tcp_port}
        ]}
    }
    for flow, dpid in [(flow_forward, "of:0000000000000001"),
                       (flow_reverse, "of:0000000000000005")]:
        requests.post(
            f"{ONOS_API}/onos/v1/flows/{dpid}",
            auth=ONOS_AUTH,
            headers={"Content-Type": "application/json"},
            data=json.dumps(flow)
        )

print("[ 나쁜 배분 설치 중... ]")
print(f"{'트래픽':<10} {'경로':<5} {'문제'}")
print("-" * 40)
print("게임         s4    ❌ 고지연(10ms) 경로에 지연민감 트래픽")
print("화상회의     s4    ❌ 고지연(10ms) 경로에 지연민감 트래픽")
print("스트리밍     s3    △ 보통")
print("파일다운     s2    ❌ 저지연 경로 낭비")
print("백업         s2    ❌ 저지연 경로 낭비 + 용량 초과 위험")
print()

for t in BAD_ASSIGNMENT:
    install_flow(t["port"], t["out_port"])
    print(f"  ✓ {t['name']} → out_port {t['out_port']}")

print()
print("설치 완료! 이제 테스트하세요.")
