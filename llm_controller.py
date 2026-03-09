#!/usr/bin/env python3
"""
LLM 기반 자연어 명령 파싱
Ollama의 Llama 3.1 모델 사용 (없으면 키워드 매칭 폴백)
"""

import subprocess
import json


def parse_intent(user_input):
    """
    자연어 명령을 파싱하여 모드 이름 반환

    Returns:
        str: "production", "qc", "night" 중 하나
    """
    prompt = f"""다음 명령을 분석하여 공장 운영 모드를 판단하세요.

가능한 모드:
- production: 생산 모드, 제조 모드, AGV 가동, 로봇 가동
- qc: 품질검사 모드, 검사 모드, 비전검사
- night: 야간 모드, 절전 모드, 최소 운영

명령: {user_input}

JSON 형식으로만 답변하세요: {{"mode": "production|qc|night", "confidence": 0.0-1.0}}
"""

    try:
        result = subprocess.run(
            ["ollama", "run", "llama3.1", prompt],
            capture_output=True,
            text=True,
            timeout=30
        )

        output = result.stdout.strip()
        json_start = output.find("{")
        json_end = output.rfind("}") + 1

        if json_start != -1 and json_end > json_start:
            json_str = output[json_start:json_end]
            parsed = json.loads(json_str)
            mode = parsed.get("mode", "production")
            confidence = parsed.get("confidence", 0.0)

            if mode not in ["production", "qc", "night"]:
                raise ValueError(f"Invalid mode: {mode}")

            print(f"[LLM 파싱] 입력: '{user_input}'")
            print(f"[LLM 파싱] 결과: {mode} (신뢰도: {confidence:.2f})")
            return mode
        else:
            raise ValueError("JSON 파싱 실패")

    except FileNotFoundError:
        # ollama 미설치
        return fallback_parse(user_input)
    except Exception as e:
        print(f"[경고] LLM 파싱 실패: {e}")
        print("[경고] 키워드 매칭으로 전환")
        return fallback_parse(user_input)


def fallback_parse(user_input):
    """LLM 실패 시 키워드 매칭"""
    text = user_input.lower()

    if any(kw in text for kw in ["생산", "제조", "agv", "로봇", "production", "가동"]):
        mode = "production"
    elif any(kw in text for kw in ["검사", "품질", "qc", "비전", "불량"]):
        mode = "qc"
    elif any(kw in text for kw in ["야간", "절전", "night", "최소"]):
        mode = "night"
    else:
        print("[경고] 모드를 판단할 수 없음. 기본값(production) 사용")
        mode = "production"

    print(f"[키워드 파싱] 입력: '{user_input}' → {mode}")
    return mode


if __name__ == "__main__":
    test_inputs = [
        "생산 모드로 전환해줘",
        "품질검사 시작",
        "야간 모드",
        "AGV 풀가동",
        "불량 검출 켜줘",
    ]
    for test in test_inputs:
        mode = parse_intent(test)
        print(f"  → {mode}\n")
