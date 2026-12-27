"""promptfoo가 실제 앱 코드(CRMMessageGenerator)로 메시지를 만들게 한다."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
_generator = None


def call_api(prompt, options, context):
    global _generator
    case = context["vars"]
    try:
        if _generator is None:
            from src.agent.message_generator import CRMMessageGenerator
            _generator = CRMMessageGenerator()
        result = _generator.generate_crm_message(case["customer_id"], case["purpose"])
    except Exception as e:  # promptfoo가 실패한 칸으로 보여 준다
        return {"error": f"{type(e).__name__}: {e}"}
    result["source_text"] = " ".join(p.get("tags", "") for p in result["recommended_products"])
    result.pop("persona")
    return {"output": json.dumps(result, ensure_ascii=False)}
