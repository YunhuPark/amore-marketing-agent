"""promptfoo 결과(JSON)를 사람이 읽을 표로 요약한다. 사용: python eval/summary.py eval/results.json"""
import json
import sys
from collections import Counter
from pathlib import Path


def summarize(data):
    rows = data["results"]["results"]
    problems, failed, errors = Counter(), [], Counter()
    for row in rows:
        case = f"{row['vars']['customer_id']} {row['vars']['purpose']}"
        output = (row.get("response") or {}).get("output")
        if not output:
            errors[(row.get("error") or "빈 응답").splitlines()[0][:200]] += 1
            continue
        if not row["success"]:
            reason = row["gradingResult"]["reason"]
            failed.append(f"| {case} | {reason.replace('|', '/')} |")
            problems.update(part.split(":")[0] for part in reason.split("; "))
    made = len(rows) - sum(errors.values())
    lines = ["## 메시지 품질 평가", "", f"메시지 {len(rows)}개 중 **{made - len(failed)}개 통과**, {len(failed)}개 규칙 위반, {sum(errors.values())}개 생성 실패"]
    if errors:
        lines += ["", "생성 실패 이유:"] + [f"- {n}번: `{text}`" for text, n in errors.most_common()]
    if failed:
        lines += ["", "많이 걸린 규칙: " + ", ".join(f"{name} {n}" for name, n in problems.most_common(5))]
        lines += ["", "| 고객·목적 | 걸린 이유 |", "|---|---|"] + failed
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    path = Path(sys.argv[1])
    print(summarize(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else "평가가 끝까지 돌지 않아 결과 파일이 없습니다.")
