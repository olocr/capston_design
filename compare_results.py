#!/usr/bin/env python3
"""
나쁜 배치 vs 배낭 알고리즘 배치 성능 비교 그래프
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# 한글 폰트 설정
import matplotlib.font_manager as fm
font_candidates = [
    '/usr/share/fonts/truetype/nanum/NanumGothic.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
]
for font_path in font_candidates:
    import os
    if os.path.exists(font_path):
        plt.rcParams['font.family'] = fm.FontProperties(fname=font_path).get_name()
        break

plt.rcParams['axes.unicode_minus'] = False

# =====================================================
# 데이터 정의
# =====================================================
labels = ['AGV\n제어신호', '로봇팔\n제어신호', 'AI\n비전검사', 'IoT\n센서', 'MES/ERP']

# 경로별 지연시간 (ms)
bad_latency  = [10, 10, 1, 5, 5]   # AGV/로봇팔→s4(고지연), 비전→s2, IoT/MES→s3
good_latency = [1,   1, 5, 10, 10]  # AGV/로봇팔→s2(저지연), 비전→s3, IoT/MES→s4

# SLA 요구사항 (ms)
sla_req = [2, 3, 10, 20, 50]

# 경로 배정
bad_path  = ['s4', 's4', 's2', 's3', 's3']
good_path = ['s2', 's2', 's3', 's4', 's4']

# 대역폭 달성률 (%) - 비전검사가 나쁜 배치에선 s2(30Mbps)에 배정 → 40Mbps 필요 → 75% 달성
bad_bw_ratio  = [100, 100, 75, 100, 100]   # 비전검사 s2→부족
good_bw_ratio = [100, 100, 100, 100, 100]  # 모두 충분

# SLA 위반량 (초과 ms, 0이면 만족)
bad_violation  = [max(0, bad_latency[i]  - sla_req[i]) for i in range(5)]
good_violation = [max(0, good_latency[i] - sla_req[i]) for i in range(5)]

# =====================================================
# 색상 정의
# =====================================================
RED    = '#EF4444'
TEAL   = '#00A896'
AMBER  = '#F59E0B'
NAVY   = '#0F2044'
LIGHT  = '#F8FAFC'
GRAY   = '#94A3B8'

x = np.arange(len(labels))
width = 0.35

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.patch.set_facecolor(LIGHT)
fig.suptitle('배낭 알고리즘 vs 나쁜 배치 성능 비교', fontsize=15, fontweight='bold',
             color=NAVY, y=1.01)

# =====================================================
# 그래프 1: 경로 지연시간 비교
# =====================================================
ax1 = axes[0]
ax1.set_facecolor(LIGHT)

b1 = ax1.bar(x - width/2, bad_latency,  width, label='나쁜 배치',     color=RED,  alpha=0.85, edgecolor='white', linewidth=0.8)
b2 = ax1.bar(x + width/2, good_latency, width, label='배낭 알고리즘', color=TEAL, alpha=0.85, edgecolor='white', linewidth=0.8)

# SLA 기준선
for i, (req, xi) in enumerate(zip(sla_req, x)):
    ax1.plot([xi - width*0.8, xi + width*0.8], [req, req],
             color=NAVY, linestyle='--', linewidth=1.2, alpha=0.5)

ax1.text(x[-1] + width*0.9, sla_req[-1], 'SLA\n기준', fontsize=7, color=NAVY, alpha=0.7, va='center')

# 값 레이블
for bar in b1:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, h + 0.15,
             f'{int(h)}ms', ha='center', va='bottom', fontsize=8, color=RED, fontweight='bold')
for bar in b2:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, h + 0.15,
             f'{int(h)}ms', ha='center', va='bottom', fontsize=8, color=TEAL, fontweight='bold')

ax1.set_title('① 경로 지연시간 비교 (낮을수록 좋음)', fontsize=12, fontweight='bold', color=NAVY, pad=12)
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=9)
ax1.set_ylabel('지연시간 (ms)', fontsize=10)
ax1.set_ylim(0, 13)
ax1.legend(fontsize=10, loc='upper right')
ax1.spines[['top', 'right']].set_visible(False)
ax1.grid(axis='y', alpha=0.25, linestyle='--')
ax1.set_axisbelow(True)

# =====================================================
# 그래프 2: SLA 위반량
# =====================================================
ax2 = axes[1]
ax2.set_facecolor(LIGHT)

b3 = ax2.bar(x - width/2, bad_violation,  width, label='나쁜 배치',     color=RED,  alpha=0.85, edgecolor='white', linewidth=0.8)
b4 = ax2.bar(x + width/2, good_violation, width, label='배낭 알고리즘', color=TEAL, alpha=0.85, edgecolor='white', linewidth=0.8)

# 0 기준선
ax2.axhline(y=0, color=NAVY, linewidth=1.2, alpha=0.4)

# 값 레이블
for bar in b3:
    h = bar.get_height()
    if h > 0:
        ax2.text(bar.get_x() + bar.get_width()/2, h + 0.1,
                 f'+{int(h)}ms', ha='center', va='bottom', fontsize=9, color=RED, fontweight='bold')
    else:
        ax2.text(bar.get_x() + bar.get_width()/2, 0.15,
                 '✓', ha='center', va='bottom', fontsize=11, color=GRAY)

for bar in b4:
    h = bar.get_height()
    if h > 0:
        ax2.text(bar.get_x() + bar.get_width()/2, h + 0.1,
                 f'+{int(h)}ms', ha='center', va='bottom', fontsize=9, color=TEAL, fontweight='bold')
    else:
        ax2.text(bar.get_x() + bar.get_width()/2, 0.15,
                 '✓', ha='center', va='bottom', fontsize=11, color=TEAL)

ax2.set_title('② SLA 위반 초과 지연 (0 = SLA 만족)', fontsize=12, fontweight='bold', color=NAVY, pad=12)
ax2.set_xticks(x)
ax2.set_xticklabels(labels, fontsize=9)
ax2.set_ylabel('SLA 초과 지연 (ms)', fontsize=10)
ax2.set_ylim(-0.5, 10)
ax2.legend(fontsize=10, loc='upper right')
ax2.spines[['top', 'right']].set_visible(False)
ax2.grid(axis='y', alpha=0.25, linestyle='--')
ax2.set_axisbelow(True)

# 결과 요약 텍스트
summary = f"나쁜 배치: {sum(1 for v in bad_violation if v>0)}개 SLA 위반  |  배낭 알고리즘: {sum(1 for v in good_violation if v>0)}개 SLA 위반"
fig.text(0.5, -0.02, summary, ha='center', fontsize=11, color=NAVY, fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.4', facecolor=AMBER, alpha=0.25, edgecolor=AMBER))

plt.tight_layout(pad=2.5)

output_path = '/home/nam/comparison_result.png'
plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor=LIGHT)
print(f"그래프 저장 완료: {output_path}")
