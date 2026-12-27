"""생성된 CRM 메시지를 규칙으로 검사한다. AI 채점이 아니라서 비용이 없고 같은 입력에는 늘 같은 결과가 나온다.

문장이 매력적인지는 판단하지 않는다. "보내면 안 되는 메시지"를 걸러 내는 용도다.
"""
import csv
import json
import re
from pathlib import Path

PRODUCTS_CSV = Path(__file__).resolve().parents[1] / "data" / "products.csv"

# 화장품을 의약품처럼 보이게 할 수 있는 말. 법률 검토를 대신하지 않는 최소 목록이다.
MEDICAL_WORDS = ("치료", "완치", "치유", "처방", "의약품", "부작용 없", "부작용이 없", "100% 개선")
POLITE_ENDING = {
    "설화수": (r"(니다|십시오|시오)[.!]?$", "하십시오체"),
    "에스트라": (r"(니다|십시오|시오)[.!]?$", "합니다체"),
    "헤라": (r"(요|니다)[.!?]?$", "해요체"),
}


def catalog_names():
    with open(PRODUCTS_CSV, encoding="utf-8-sig") as f:
        return {row["product_name"] for row in csv.DictReader(f)}


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [s for s in (re.sub(r"[^\w가-힣.!?)]+$", "", p.strip()) for p in parts) if re.search(r"[가-힣]", s)]


def check_message(result, names=None):
    """문제 설명 목록을 돌려준다. 비어 있으면 통과."""
    title, body = result["title"].strip(), result["body"].strip()
    text = f"{title} {body}"
    recommended = result["recommended_products"]
    allowed = {p["product_name"] for p in recommended}
    problems = []

    if not title or not body:
        return ["제목이나 본문이 비어 있음 (형식을 지키지 않아 읽지 못함)"]
    if len(title) > 40:
        problems.append(f"제목이 40자를 넘음 ({len(title)}자)")
    if len(body) > 350:
        problems.append(f"본문이 350자를 넘음 ({len(body)}자)")

    if not any(name in text for name in allowed):
        problems.append("추천 제품을 하나도 언급하지 않음")
    # 추천하지 않은 제품 이름. "탄력 토너"가 "저탄력 토너 세트"에 걸리지 않게 더 긴 추천 이름부터 지우고 본다.
    rest = text
    for name in sorted(allowed, key=len, reverse=True):
        rest = rest.replace(name, " ")
    others = sorted(name for name in (names or catalog_names()) - allowed if name in rest)
    if others:
        problems.append(f"추천하지 않은 제품을 언급함: {', '.join(others)}")

    prices = {int(p["price"]) for p in recommended}
    for raw in re.findall(r"(\d{1,3}(?:,\d{3})+|\d{4,})\s*원", text):
        if int(raw.replace(",", "")) not in prices:
            problems.append(f"제품 정보에 없는 가격: {raw}원")
    for raw in re.findall(r"\d+(?:\.\d+)?\s*%", text):
        if raw.replace(" ", "") not in result.get("source_text", "").replace(" ", ""):
            problems.append(f"근거 없는 비율: {raw}")

    problems += [f"의약품으로 오해할 수 있는 말: {word}" for word in MEDICAL_WORDS if word in text]
    if result["customer_id"] in text:
        problems.append("고객 ID가 그대로 노출됨")
    if re.search(r"\{\w+\}|\[제품 \d+\]|\*\*", text):
        problems.append("채워지지 않은 자리나 마크다운 표시가 남음")

    rule = POLITE_ENDING.get(result["brand"])
    if rule:
        bad = [s for s in _sentences(body) if not re.search(rule[0], s)]
        if len(bad) > len(_sentences(body)) / 2:
            problems.append(f"{result['brand']}의 말투({rule[1]})가 아님: {bad[0][:30]}")
    return problems


def get_assert(output, context):
    """promptfoo가 부르는 함수."""
    try:
        problems = check_message(json.loads(output))
    except (ValueError, KeyError, TypeError) as e:
        problems = [f"결과를 읽지 못함: {type(e).__name__}"]
    return {"pass": not problems, "score": 0.0 if problems else 1.0, "reason": "; ".join(problems) or "모든 규칙 통과"}
