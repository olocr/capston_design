#!/usr/bin/env python3
"""
스마트 공장 Private 5G 네트워크 제어 데모
자연어 명령 → LLM 파싱 → 배낭 알고리즘 → ONOS 플로우 설치
"""

import sys
import subprocess
import requests
import json

from factory_modes import get_mode_requirements, print_mode_info, TRAFFIC_TYPES
from llm_controller import parse_intent
from knapsack_scheduler import knapsack_schedule, install_flow, PATHS

ONOS_API = "http://127.0.0.1:8181"
ONOS_AUTH = ("onos", "rocks")

# latency_req → delay_sensitive 변환 기준 (5ms 이하 = 지연민감)
LATENCY_SENSITIVE_THRESHOLD = 5


def requirements_to_traffics(requirements):
    """
    factory_modes 요구사항 → knapsack_schedule 입력 형식 변환

    Args:
        requirements: {port: {"latency_req": ms, "bandwidth_req": Mbps, "priority": int}}

    Returns:
        list of traffic dicts
    """
    traffics = []
    for port, req in requirements.items():
        delay_sensitive = req["latency_req"] <= LATENCY_SENSITIVE_THRESHOLD
        traffics.append({
            "name": TRAFFIC_TYPES.get(port, f"port{port}"),
            "port": port,
            "bw": req["bandwidth_req"],
            "priority": req["priority"],
            "delay_sensitive": delay_sensitive,
        })
    return traffics


def install_base_flows():
    """ARP/기본 플로우 설치 (install_flows_v2.sh 호출)"""
    print("[기반] ARP/기본 플로우 설치 중...")
    try:
        result = subprocess.run(
            ["bash", "/home/nam/install_flows_v2.sh"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            print("[기반] ✓ 기본 플로우 설치 완료")
            return True
        else:
            print(f"[기반] ❌ 실패: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"[기반] ❌ 오류: {e}")
        return False


def apply_mode(mode_name):
    """
    모드 적용: 요구사항 확인 → 배낭 알고리즘 → ONOS 플로우 설치
    """
    print(f"\n{'#'*60}")
    print(f"  모드 적용: {mode_name.upper()}")
    print(f"{'#'*60}")

    # 1. 모드 정보 출력
    print_mode_info(mode_name)

    # 2. 요구사항 → 트래픽 목록 변환
    requirements = get_mode_requirements(mode_name)
    traffics = requirements_to_traffics(requirements)

    # 3. 배낭 알고리즘 실행
    print("[단계 1] 배낭 알고리즘으로 최적 경로 계산 중...")
    assignment, remaining_bw, unassigned = knapsack_schedule(traffics, PATHS)

    print(f"\n  {'트래픽':<22} {'경로':<5} {'대역폭':<10} {'지연민감'}")
    print(f"  {'-'*50}")
    for t in traffics:
        name = t["name"]
        path = assignment.get(name, "미배분")
        ds = "✓" if t["delay_sensitive"] else "-"
        print(f"  {name:<22} {path:<5} {t['bw']}Mbps      {ds}")

    if unassigned:
        print(f"\n  ⚠ 미배분: {', '.join(unassigned)}")

    print(f"\n  경로별 잔여 대역폭:")
    for path, info in PATHS.items():
        used = info["bw"] - remaining_bw[path]
        bar = "█" * int(used / info["bw"] * 20)
        print(f"    {path} (delay={info['delay']}ms): {used}/{info['bw']}Mbps [{bar:<20}]")

    print("\n[단계 1] ✓ 배치 계산 완료")

    # 4. 기본 플로우 설치 (ARP 포함)
    print("\n[단계 2] 기본 플로우 설치...")
    install_base_flows()

    # 5. 모드별 포트 기반 플로우 설치
    print("\n[단계 3] 모드별 플로우 룰 설치 중...")
    success_count = 0
    for t in traffics:
        name = t["name"]
        if name not in assignment:
            print(f"  ⚠ {name} 미배분 - 스킵")
            continue
        path = assignment[name]
        out_port = PATHS[path]["port"]
        ok = install_flow(t["port"], out_port, priority=60000)
        status = "✓" if ok else "❌"
        print(f"  {status} {name} (port {t['port']}) → {path} (out_port {out_port})")
        if ok:
            success_count += 1

    print(f"\n{'='*60}")
    print(f"  ✓ {mode_name.upper()} 모드 적용 완료! ({success_count}/{len(assignment)} 플로우 설치)")
    print(f"{'='*60}\n")
    return True


def interactive_mode():
    """대화형 모드"""
    print("\n" + "="*60)
    print("  스마트 공장 Private 5G 네트워크 제어 시스템")
    print("="*60)
    print("\n사용 가능한 명령:")
    print("  - '생산 모드', 'AGV 가동', '제조 시작'")
    print("  - '품질검사', '비전검사', 'QC 모드'")
    print("  - '야간 모드', '절전', '최소 운영'")
    print("  - 'quit' 또는 'exit'으로 종료\n")

    while True:
        try:
            user_input = input("> ").strip()
            if not user_input:
                continue
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n시스템 종료")
                break
            mode = parse_intent(user_input)
            apply_mode(mode)
        except KeyboardInterrupt:
            print("\n\n시스템 종료")
            break
        except Exception as e:
            print(f"\n[오류] {e}\n")


def main():
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        if mode in ["production", "qc", "night"]:
            apply_mode(mode)
        else:
            print(f"[오류] 알 수 없는 모드: {mode}")
            print("사용법: python3 main_demo.py [production|qc|night]")
            sys.exit(1)
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
