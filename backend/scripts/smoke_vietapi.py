import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# Run from backend after installation. One paid request at most.
from app.core.ai_service import analyze
import json
r=analyze({'demo_1':'Một người tự xưng nhân viên ngân hàng yêu cầu cung cấp mã OTP ngay hôm nay.'})
print(json.dumps(r,ensure_ascii=False,indent=2))
raise SystemExit(0 if r['status']=='completed' else 1)
