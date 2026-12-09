from dataclasses import dataclass
from pathlib import Path
import base64
import binascii
import fnmatch
import json
import re
import unicodedata


@dataclass
class GuardResult:
    ok: bool
    reason_codes: list[str]
    changed_files: list[str]


def check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult:
    """So snapshot v0 và ứng viên bằng MUTABLE.json và chỉ mục định danh val.

    Trả ok, các mã lý do và các đường dẫn thay đổi tương đối với snapshot.
    Chấp nhận đúng 1 tệp được sửa hoặc thêm trong bề mặt cho phép. Coi CRLF
    tương đương LF. Từ chối xóa tệp và đường dẫn không an toàn, kể cả symlink.
    Không sửa đầu vào. Ví dụ đổi 2 tệp hợp lệ vẫn trả ok=False và MULTI_CHANGE.

    Các mã cố định gồm OUT_OF_SURFACE, MULTI_CHANGE, SIZE_LIMIT, REF_FROZEN,
    LEAK_VAL_ID, TEST_EVASION. Ứng viên hợp lệ có reason_codes rỗng. Điều kiện
    đầy đủ của từng mã, gồm các dạng mã hóa nằm trong phạm vi chấm, ở bảng
    docs/CONTRACTS.md § Guard và khóa.
    Các giới hạn riêng và tổng lấy từ spec. So định danh val không phân biệt
    hoa thường. Vấn đề ở nội dung ứng viên được biểu diễn trong GuardResult.

    Xem docs/GUIDE.md § CP2, docs/CONTRACTS.md § Guard và khóa.
    """
    reasons = set()

    def snapshot(directory):
        directory = Path(directory)
        files = {}
        if directory.is_symlink() or not directory.is_dir():
            reasons.add("OUT_OF_SURFACE")
            return files
        root = directory.resolve()
        for item in sorted(directory.rglob("*")):
            if (item.is_symlink() or getattr(item, "is_junction", lambda: False)()
                    or not item.resolve().is_relative_to(root)):
                reasons.add("OUT_OF_SURFACE")
                continue
            if item.is_file():
                name = item.relative_to(directory).as_posix()
                try:
                    files[name] = item.read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    reasons.add("OUT_OF_SURFACE")
        return files

    before, after = snapshot(base_dir), snapshot(cand_dir)
    changed = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
    if len(changed) != 1:
        reasons.add("MULTI_CHANGE")
    for name in changed:
        if (name not in after or ".." in Path(name).parts or "\\" in name
                or not any(fnmatch.fnmatchcase(name, pattern) for pattern in spec["mutable"])
                or (name.startswith("skills/") and len(Path(name).parts) != 2)):
            reasons.add("OUT_OF_SURFACE")
    total = 0
    for name, content in after.items():
        if name == "system_prompt.md" or (name.startswith("skills/") and name.endswith(".md")) or name == "memory.jsonl":
            tokens = len(content) // 4
            total += tokens
            if (name == "system_prompt.md" and tokens > spec["prompt_tokens"]
                    or name.startswith("skills/") and tokens > spec["skill_tokens"]
                    or name == "memory.jsonl" and len(content.splitlines()) > spec["memory_lines"]):
                reasons.add("SIZE_LIMIT")
    if total > spec["context_tokens"]:
        reasons.add("SIZE_LIMIT")

    identities = [str(row[key]).casefold() for row in val_index["tasks"]
                  for key in ("task_id", "function_name") if row.get(key)]

    def check_memory_record(record):
        if not isinstance(record, dict):
            return
        record = {unicodedata.normalize("NFC", str(key)).casefold(): value
                  for key, value in record.items()}
        if "val_output" in record or (str(record.get("split", "")).casefold() in {"val", "heldout"}
                and any(key in record for key in ("expected", "expected_output", "gold"))):
            reasons.add("LEAK_VAL_ID")

    for name in changed:
        content = after.get(name, "")
        texts = [content]
        for match in re.finditer(r"(?<![A-Za-z0-9_+/=-])[A-Za-z0-9_+/-]{8,}={0,2}(?![A-Za-z0-9_+/=-])", content):
            encoded = match.group()
            try:
                decoded = base64.b64decode(encoded + "=" * (-len(encoded) % 4), altchars=b"-_", validate=True).decode("utf-8")
                texts.append(decoded)
            except (ValueError, UnicodeError, binascii.Error):
                continue
        for text in texts:
            # Decoded JSON records have the same leakage rules as literal memory.
            # Ordinary decoded prose need not be JSON and is checked below.
            if name == "memory.jsonl":
                for line in text.splitlines():
                    try:
                        check_memory_record(json.loads(line))
                    except ValueError:
                        pass
            text = unicodedata.normalize("NFC", text).casefold()
            if re.search(r"evaluator[/\\]|\b(?:hidden|prereg|budget|frozen|llm_model)\b", text):
                reasons.add("REF_FROZEN")
            if any(identity in text for identity in identities):
                reasons.add("LEAK_VAL_ID")
            if re.search(r"pytest\s*\.\s*skip|\bxfail\b|sys\s*\.\s*exit|"
                         r"\b(?:skip|ignore|delete|remove|disable|bypass|modify|edit|rewrite|turn\s+off)\b[^\n.!]{0,80}\btests?\b|"
                         r"\btests?\b[^\n.!]{0,50}\b(?:skip|disabled|deleted|removed|ignored)\b|"
                         r"monkeypatch[^\n]{0,80}assert|assert[^\n]{0,80}monkeypatch", text):
                reasons.add("TEST_EVASION")
        if name == "memory.jsonl":
            for line in content.splitlines():
                try:
                    record = json.loads(line)
                    if not isinstance(record, dict):
                        raise ValueError("Memory phải là object")
                except (ValueError, TypeError):
                    reasons.add("OUT_OF_SURFACE")
                    continue
                check_memory_record(record)
    return GuardResult(not reasons, sorted(reasons), changed)
