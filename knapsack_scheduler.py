#!/usr/bin/env python3
"""
배낭 알고리즘 기반 네트워크 트래픽 스케줄러
"""
import requests
import json

ONOS_API = "http://127.0.0.1:8181"
ONOS_AUTH = ("onos", "rocks")

# ==========================================
# 경로 정의 (실측 기반)
# ==========================================
PATHS = {
    "s2": {"port": 2, "bw": 30, "delay": 1,  "dpid": "of:0000000000000001"},
    "s3": {"port": 3, "bw": 48, "delay": 5,  "dpid": "of:0000000000000001"},
    "s4": {"port": 4, "bw": 55, "delay": 10, "dpid": "of:0000000000000001"},
}

# ==========================================
# 트래픽 정의
# ==========================================
TRAFFICS = [
    {"name": "게임",     "port": 5001, "bw": 5,  "priority": 10, "delay_sensitive": True},
    {"name": "화상회의", "port": 5002, "bw": 10, "priority": 9,  "delay_sensitive": True},
    {"name": "스트리밍", "port": 5003, "bw": 20, "priority": 5,  "delay_sensitive": False},
    {"name": "파일다운", "port": 5004, "bw": 25, "priority": 3,  "delay_sensitive": False},
    {"name": "백업",     "port": 5005, "bw": 30, "priority": 1,  "delay_sensitive": False},
]

# ==========================================
# 배낭 알고리즘
# ==========================================
def knapsack_schedule(traffics, paths):
    """
    각 경로에 트래픽을 최적 배분
    - delay_sensitive 트래픽은 저지연 경로 우선
    - 우선순위 높은 트래픽 먼저 배분
    - 경로 용량 초과 시 다음 경로로
    """
    # 우선순위 높은 순으로 정렬
    sorted_traffics = sorted(traffics, key=lambda x: x["priority"], reverse=True)
    
    # 경로별 남은 대역폭
    remaining_bw = {path: paths[path]["bw"] for path in paths}
    
    # 배분 결과
    assignment = {}
    unassigned = []

    for traffic in sorted_traffics:
        assigned = False

        # delay_sensitive면 저지연 경로 우선 (s2 → s3 → s4)
        # 아니면 고대역폭 우선 (s4 → s3 → s2)
        if traffic["delay_sensitive"]:
            path_order = ["s2", "s3", "s4"]
        else:
            path_order = ["s4", "s3", "s2"]

        for path in path_order:
            if remaining_bw[path] >= traffic["bw"]:
                assignment[traffic["name"]] = path
                remaining_bw[path] -= traffic["bw"]
                assigned = True
                break

        if not assigned:
            unassigned.append(traffic["name"])

    return assignment, remaining_bw, unassigned

# ==========================================
# ONOS 플로우 룰 설치
# ==========================================
def install_flow(tcp_port, out_port, priority=60000):
    """s1에 포트 기반 플로우 룰 설치"""
    
    # Forward (h1 → h2)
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
    
    # Reverse (h2 → h1)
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
        r = requests.post(
            f"{ONOS_API}/onos/v1/flows/{dpid}",
            auth=ONOS_AUTH,
            headers={"Content-Type": "application/json"},
            data=json.dumps(flow)
        )
        if r.status_code not in [200, 201]:
            print(f"  ❌ 플로우 설치 실패: {r.status_code}")
            return False
    return True

# ==========================================
# 메인 실행
# ==========================================
def main():
    print("=" * 60)
    print("배낭 알고리즘 기반 트래픽 스케줄러")
    print("=" * 60)
    print()

    # 배낭 알고리즘 실행
    assignment, remaining_bw, unassigned = knapsack_schedule(TRAFFICS, PATHS)

    # 결과 출력
    print("[ 배분 결과 ]")
    print(f"{'트래픽':<10} {'경로':<5} {'요구BW':<10} {'지연민감':<10} {'우선순위'}")
    print("-" * 55)
    for traffic in TRAFFICS:
        name = traffic["name"]
        path = assignment.get(name, "미배분")
        print(f"{name:<10} {path:<5} {traffic['bw']}Mbps     "
              f"{'✓' if traffic['delay_sensitive'] else '-':<10} {traffic['priority']}")

    print()
    print("[ 경로별 대역폭 사용량 ]")
    for path, info in PATHS.items():
        used = info["bw"] - remaining_bw[path]
        total = info["bw"]
        bar = "█" * int(used / total * 20)
        print(f"{path} (delay={info['delay']}ms): {used}/{total}Mbps [{bar:<20}]")

    if unassigned:
        print()
        print(f"⚠️  미배분 트래픽: {', '.join(unassigned)}")

    print()

    # ONOS에 플로우 룰 설치
    print("[ ONOS 플로우 룰 설치 ]")
    for traffic in TRAFFICS:
        name = traffic["name"]
        if name not in assignment:
            continue
        path = assignment[name]
        out_port = PATHS[path]["port"]
        success = install_flow(traffic["port"], out_port)
        status = "✓" if success else "❌"
        print(f"  {status} {name} → {path} (port {traffic['port']} → out_port {out_port})")

    print()
    print("완료!")
    print()
    print("[ 테스트 명령어 ]")
    for traffic in TRAFFICS:
        name = traffic["name"]
        port = traffic["port"]
        print(f"  h2 iperf -s -p {port} &   # {name} 서버")
    print()
    for traffic in TRAFFICS:
        name = traffic["name"]
        port = traffic["port"]
        print(f"  h1 iperf -c 10.0.0.2 -p {port} -t 10 -b {traffic['bw']}M &   # {name}")

if __name__ == "__main__":
    main()
