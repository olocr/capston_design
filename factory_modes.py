#!/usr/bin/env python3
"""
스마트 공장 운영 모드별 트래픽 요구사항
"""

TRAFFIC_TYPES = {
    5001: "AGV 제어신호 (무인운반차)",
    5002: "로봇팔 제어신호",
    5003: "AI 비전검사 (불량 검출 카메라)",
    5004: "IoT 센서 데이터 (온도/압력/진동)",
    5005: "MES/ERP 관리 시스템"
}

FACTORY_MODES = {
    "production": {
        5001: {"latency_req": 2,  "bandwidth_req": 10, "priority": 1},
        5002: {"latency_req": 3,  "bandwidth_req": 15, "priority": 1},
        5003: {"latency_req": 10, "bandwidth_req": 40, "priority": 2},
        5004: {"latency_req": 20, "bandwidth_req": 5,  "priority": 3},
        5005: {"latency_req": 50, "bandwidth_req": 20, "priority": 4},
    },
    "qc": {
        5003: {"latency_req": 8,  "bandwidth_req": 50, "priority": 1},
        5004: {"latency_req": 15, "bandwidth_req": 10, "priority": 2},
        5005: {"latency_req": 30, "bandwidth_req": 25, "priority": 2},
        5001: {"latency_req": 50, "bandwidth_req": 5,  "priority": 3},
    },
    "night": {
        5004: {"latency_req": 30, "bandwidth_req": 5,  "priority": 1},
    }
}

def get_mode_requirements(mode_name):
    if mode_name not in FACTORY_MODES:
        raise ValueError(f"Unknown mode: {mode_name}")
    return FACTORY_MODES[mode_name]

def print_mode_info(mode_name):
    print(f"\n{'='*50}")
    print(f"  [{mode_name.upper()} 모드]")
    print(f"{'='*50}")
    requirements = get_mode_requirements(mode_name)
    for port, req in requirements.items():
        traffic_name = TRAFFIC_TYPES.get(port, str(port))
        print(f"  {port} ({traffic_name})")
        print(f"    - 지연: {req['latency_req']}ms 이하")
        print(f"    - 대역폭: {req['bandwidth_req']}Mbps")
        print(f"    - 우선순위: {req['priority']}")
    print(f"{'='*50}\n")

if __name__ == "__main__":
    for mode in ["production", "qc", "night"]:
        print_mode_info(mode)
