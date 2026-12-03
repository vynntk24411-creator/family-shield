"""Che dữ liệu cá nhân trong lời kể TRƯỚC khi lưu và trước khi gửi AI (FR-05, BR10, BR14).

Nguyên tắc:
- Chạy trên server, không tin dữ liệu frontend đã che.
- Thay bằng nhãn dễ đọc để AI và người dùng vẫn hiểu ngữ cảnh: [SĐT], [SỐ TÀI KHOẢN], [OTP]...
- Giữ lại số tiền (20.000.000đ, 20 triệu, 185.000 đồng) vì cần cho phân tích.
- Đây là lớp bảo vệ theo mẫu (regex), không phải kiểm định đầy đủ mọi dạng dữ liệu cá nhân.
"""
import re

MAX_NARRATIVE_CHARS = 1500

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# OTP / mật khẩu / PIN / mã xác thực đi kèm từ khóa: che cả giá trị phía sau.
_SECRET_KEYWORDS = (
    r"otp|mã\s*otp|mã\s*xác\s*(?:thực|nhận|minh)|mã\s*pin|pin|mật\s*khẩu|password|pass|mk|"
    r"mã\s*bảo\s*mật|mã\s*giao\s*dịch|cvv|cvc"
)
_SECRET_VALUE = re.compile(
    r"(?i)(?P<kw>\b(?:" + _SECRET_KEYWORDS + r")\b)(?P<sep>\s*(?:là|:|=|-)?\s*)(?P<val>(?=[A-Za-z@#$%^&*!._-]*\d)[A-Za-z0-9@#$%^&*!._-]{4,32})"
)

# Số tiền: không che. Nhận dạng chuỗi số theo sau bởi đơn vị tiền hoặc có tiền tố "số tiền".
_MONEY_SUFFIX = re.compile(r"^\s*(?:đ\b|đồng|vnđ|vnd|₫|k\b|nghìn|ngàn|triệu|tr\b|tỷ|tỉ)", re.IGNORECASE)

# Chuỗi chữ số (cho phép khoảng trắng . - giữa các nhóm), tối thiểu 4 chữ số.
_DIGIT_RUN = re.compile(r"(?<![\w])\+?\d(?:[ .\-]?\d){3,}(?![\w])")

# Số đã được che một phần (vd 09xx·812, ••• 4821) giữ nguyên.


def _label_for_digits(digits: str, raw: str, before: str) -> str | None:
    """Trả nhãn cần thay, hoặc None nếu giữ nguyên (số tiền, năm, giờ...)."""
    n = len(digits)
    ctx = before[-25:].casefold()
    if raw.startswith("+84") or (n in (10, 11) and digits.startswith("0")) or (n == 11 and digits.startswith("84")):
        return "[SĐT]"
    if any(k in ctx for k in ("cccd", "cmnd", "căn cước", "chứng minh")):
        return "[SỐ GIẤY TỜ]"
    if any(k in ctx for k in ("thẻ", "card")) and 12 <= n <= 19:
        return "[SỐ THẺ]"
    if n == 12 and not any(k in ctx for k in ("tài khoản", "stk", "tk ")):
        return "[SỐ GIẤY TỜ]"
    if n >= 8:
        return "[SỐ TÀI KHOẢN]"
    if 4 <= n <= 8 and any(k in ctx for k in ("mã", "code", "otp", "pin")):
        return "[OTP]"
    return None


def mask_pii(text: str) -> str:
    if not text:
        return text
    text = _EMAIL.sub("[EMAIL]", text)
    text = _SECRET_VALUE.sub(lambda m: m.group("kw") + m.group("sep") + "[OTP]", text)

    out = []
    last = 0
    for m in _DIGIT_RUN.finditer(text):
        raw = m.group(0)
        after = text[m.end():m.end() + 12]
        # Số tiền: có đơn vị ngay sau, hoặc dạng nhóm nghìn bằng dấu chấm (20.000.000) mà không bắt đầu bằng 0
        if _MONEY_SUFFIX.match(after):
            continue
        if re.fullmatch(r"[1-9]\d{0,2}(?:\.\d{3})+", raw):
            continue
        digits = re.sub(r"\D", "", raw)
        label = _label_for_digits(digits, raw, text[max(0, m.start() - 25):m.start()])
        if label is None:
            continue
        out.append(text[last:m.start()])
        out.append(label)
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def clean_narrative(text: str) -> str:
    """Chuẩn hóa khoảng trắng, cắt độ dài tối đa rồi che dữ liệu cá nhân."""
    text = re.sub(r"[ \t]+", " ", (text or "").replace("\r\n", "\n")).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return mask_pii(text[:MAX_NARRATIVE_CHARS])
