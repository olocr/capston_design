#!/usr/bin/env python3
"""
ONOS 플로우 관리 스크립트
"""
import requests
import json
import time
from collections import Counter

ONOS_API = "http://127.0.0.1:8181"
ONOS_AUTH = ("onos", "rocks")

SWITCHES = [
    ("s1", "of:0000000000000001"),
    ("s2", "of:0000000000000002"),
    ("s3", "of:0000000000000003"),
    ("s4", "of:0000000000000004"),
    ("s5", "of:0000000000000005")
]

# ==========================================
# 1. 플로우 전체 삭제
# ==========================================
def wipe_all_flows():
    """모든 스위치의 플로우 삭제"""
    print("=" * 60)
    print("🧹 ONOS 플로우 전체 정리")
    print("=" * 60)
    print()
    
    total_deleted = 0
    
    for name, dpid in SWITCHES:
        print(f"[{name}] {dpid}")
        url = f"{ONOS_API}/onos/v1/flows/{dpid}"
        
        try:
            r = requests.get(url, auth=ONOS_AUTH, timeout=5)
            
            if r.status_code != 200:
                print(f"  ❌ 조회 실패 (HTTP {r.status_code})")
                continue
            
            flows = r.json().get("flows", [])
            count = len(flows)
            
            if count == 0:
                print(f"  ✅ 깨끗함 (0개)")
                continue
            
            print(f"  📝 {count}개 발견", end=" → ")
            
            deleted = 0
            for flow in flows:
                flow_id = flow.get("id")
                if not flow_id:
                    continue
                
                del_url = f"{ONOS_API}/onos/v1/flows/{dpid}/{flow_id}"
                del_r = requests.delete(del_url, auth=ONOS_AUTH, timeout=3)
                
                if del_r.status_code in [200, 204]:
                    deleted += 1
            
            print(f"🔥 {deleted}개 삭제")
            total_deleted += deleted
            
        except requests.exceptions.Timeout:
            print(f"  ❌ 타임아웃")
        except Exception as e:
            print(f"  ❌ 에러: {e}")
    
    print()
    print("=" * 60)
    print(f"✅ 완료: 총 {total_deleted}개 플로우 삭제됨")
    print("=" * 60)
    
    if total_deleted > 0:
        print("⏳ ONOS 반영 대기 중 (3초)...")
        time.sleep(3)
        print("🎉 정리 완료!")
    
    print()

# ==========================================
# 2. 현재 플로우 확인
# ==========================================
def check_flows():
    """현재 설치된 플로우 확인"""
    print("=" * 60)
    print("🔍 현재 플로우 상태")
    print("=" * 60)
    print()
    
    total_flows = 0
    all_priorities = []
    
    for name, dpid in SWITCHES:
        try:
            r = requests.get(f"{ONOS_API}/onos/v1/flows/{dpid}",
                           auth=ONOS_AUTH, timeout=5)
            
            if r.status_code == 200:
                flows = r.json().get("flows", [])
                count = len(flows)
                total_flows += count
                
                priorities = []
                for flow in flows:
                    priority = flow.get("priority", 0)
                    all_priorities.append(priority)
                    priorities.append(priority)
                
                print(f"[{name}] {count}개")
                
                if priorities:
                    priority_dist = Counter(priorities)
                    for p in sorted(priority_dist.keys(), reverse=True):
                        print(f"  Priority {p}: {priority_dist[p]}개")
            else:
                print(f"[{name}] 조회 실패")
                
        except Exception as e:
            print(f"[{name}] 에러: {e}")
    
    print()
    print("=" * 60)
    print(f"📊 전체 통계")
    print("=" * 60)
    print(f"총 플로우: {total_flows}개")
    
    if all_priorities:
        print(f"\nPriority 분포:")
        priority_counts = Counter(all_priorities)
        for priority in sorted(priority_counts.keys(), reverse=True):
            count = priority_counts[priority]
            
            desc = ""
            if priority == 80000:
                desc = " (VIP)"
            elif priority == 70000:
                desc = " (Migration)"
            elif priority == 60000:
                desc = " (포트 기반)"
            elif priority == 50000:
                desc = " (ARP)"
            elif priority == 40000:
                desc = " (기본 경로)"
            
            print(f"  {priority}: {count}개{desc}")
    
    print()

# ==========================================
# 3. 특정 포트 검색
# ==========================================
def check_port_flows(port_number):
    """특정 포트 번호의 플로우 확인"""
    print("=" * 60)
    print(f"🔍 Port {port_number} 플로우 검색")
    print("=" * 60)
    print()
    
    found = False
    
    for name, dpid in SWITCHES:
        try:
            r = requests.get(f"{ONOS_API}/onos/v1/flows/{dpid}",
                           auth=ONOS_AUTH, timeout=5)
            
            if r.status_code == 200:
                flows = r.json().get("flows", [])
                
                switch_found = False
                for flow in flows:
                    selector = flow.get("selector", {}).get("criteria", [])
                    
                    tcp_dst = next((c.get("tcpPort") for c in selector 
                                   if c.get("type") == "TCP_DST"), None)
                    tcp_src = next((c.get("tcpPort") for c in selector 
                                   if c.get("type") == "TCP_SRC"), None)
                    
                    if tcp_dst == port_number or tcp_src == port_number:
                        if not switch_found:
                            print(f"[{name}]")
                            switch_found = True
                            found = True
                        
                        priority = flow.get("priority", 0)
                        treatment = flow.get("treatment", {}).get("instructions", [])
                        out_ports = [t.get("port") for t in treatment 
                                    if t.get("type") == "OUTPUT"]
                        
                        direction = "Forward" if tcp_dst == port_number else "Reverse"
                        print(f"  {direction}: Priority {priority}, OUT: {out_ports}")
        except:
            pass
    
    if not found:
        print(f"  ⚠️  Port {port_number} 관련 플로우 없음")
    
    print()

# ==========================================
# 실행
# ==========================================
if __name__ == "__main__":
    import sys
    
    try:
        if len(sys.argv) > 1:
            if sys.argv[1] == "wipe":
                wipe_all_flows()
            elif sys.argv[1] == "check":
                check_flows()
            elif sys.argv[1] == "port" and len(sys.argv) > 2:
                check_port_flows(int(sys.argv[2]))
            else:
                print("사용법:")
                print("  python3 flow_manager.py wipe        # 전체 삭제")
                print("  python3 flow_manager.py check       # 상태 확인")
                print("  python3 flow_manager.py port 5001   # 포트 검색")
        else:
            print("사용법:")
            print("  python3 flow_manager.py wipe        # 전체 삭제")
            print("  python3 flow_manager.py check       # 상태 확인")
            print("  python3 flow_manager.py port 5001   # 포트 검색")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  중단됨")
    except Exception as e:
        print(f"\n❌ 에러: {e}")
