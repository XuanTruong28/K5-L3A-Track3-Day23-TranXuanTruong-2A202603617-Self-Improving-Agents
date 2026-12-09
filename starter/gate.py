# Cho sẵn: TraceRow.from_dict (harness/contracts.py) kiểm schema, kiểu và token
# của một dòng trace. paired_bootstrap_ci (harness/stats.py) cố định cách lấy mẫu.
from harness.contracts import TraceRow
from harness.stats import paired_bootstrap_ci
from math import comb


class EvidenceError(ValueError):
    pass


def check_integrity(base: list[dict], cand: list[dict], lock: dict) -> None:
    """Nhận hai trace val và khóa tương ứng, trả None khi bằng chứng hợp lệ.

    lock có tasks (map task_id sang sha256, protected, family), lock_hash,
    base_hash, cand_hash, evaluator_hash, budget_hash. Mọi vi phạm sau, và mọi
    dòng làm TraceRow.from_dict ném lỗi, đều gây EvidenceError:

    1. Mỗi nhánh có đúng tập task_id của lock, không thiếu, trùng hoặc thừa.
    2. split là "val", version là "v0" ở base và "v1" ở cand.
    3. config_hash bằng base_hash hoặc cand_hash theo nhánh; task_hash, family,
       protected khớp mục tác vụ; evaluator_hash, budget_hash, lock_hash khớp.
    4. usage.call_ids là list gồm 1 đến 3 phần tử khác nhau.
    5. Cả hai nhánh cùng một bộ (mode, model, seed, run_id).
    6. pair_order: sắp task_id, cặp thứ i (từ 0) dùng hai số 2i và 2i+1. i chẵn
       thì v0 nhận 2i, i lẻ thì v1 nhận 2i. Ví dụ task a: v0=0, v1=1; task b:
       v1=2, v0=3.

    Ví dụ 39 trong 40 task_id là lỗi, CLI ghi ERROR và thoát 2.

    Xem docs/GUIDE.md § CP4, docs/CONTRACTS.md § Bằng chứng gate.
    """
    try:
        tasks = lock["tasks"]
        if not tasks:
            raise EvidenceError("Tập tác vụ khóa rỗng")
        conditions = set()
        calls = set()
        order = {task_id: i for i, task_id in enumerate(sorted(tasks))}
        for rows, version, config_key in ((base, "v0", "base_hash"), (cand, "v1", "cand_hash")):
            if len(rows) != len(tasks) or {row["task_id"] for row in rows} != set(tasks):
                raise EvidenceError("Thiếu, trùng hoặc thừa task_id")
            for row in rows:
                TraceRow.from_dict(row)
                task = tasks[row["task_id"]]
                expected = {"split": "val", "version": version, "config_hash": lock[config_key],
                            "task_hash": task["sha256"], "family": task["family"], "protected": task["protected"],
                            **{key: lock[key] for key in ("evaluator_hash", "budget_hash", "lock_hash")}}
                if any(row[key] != value for key, value in expected.items()):
                    raise EvidenceError("Metadata hoặc hash không khớp khóa")
                call_ids = row["usage"].get("call_ids")
                if (not isinstance(call_ids, list) or not 1 <= len(call_ids) <= 3
                        or any(not isinstance(call, str) or not call for call in call_ids)
                        or len(set(call_ids)) != len(call_ids)):
                    raise EvidenceError("usage.call_ids không hợp lệ")
                if calls.intersection(call_ids):
                    raise EvidenceError("Lượt gọi bị dùng lại giữa các trace")
                calls.update(call_ids)
                if not isinstance(row["run_id"], str) or not row["run_id"]:
                    raise EvidenceError("Thiếu run_id")
                conditions.add((row["mode"], row["model"], row["seed"], row["run_id"]))
                i = order[row["task_id"]]
                expected_order = 2 * i + int((i % 2 == 0) != (version == "v0"))
                if type(row["pair_order"]) is not int or row["pair_order"] != expected_order:
                    raise EvidenceError("Sai thứ tự chạy xen kẽ theo cặp")
        if len(conditions) != 1:
            raise EvidenceError("Trộn mode, model, seed hoặc run_id")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        if isinstance(exc, EvidenceError):
            raise
        raise EvidenceError("Bằng chứng không đúng hợp đồng: " + str(exc)) from exc


def paired_table(base, cand, protected: set[str]) -> dict:
    """Nhận hai trace đã kiểm và tập ID protected, trả bảng kết quả ghép cặp.

    Khóa kết quả gồm n11, b, c, n00, c_protected và flips. Ghép theo task_id
    dù thứ tự list khác nhau. Không có cặp đổi kết quả thì flips rỗng.
    Ví dụ 2 cặp từ trượt thành đạt và 1 cặp protected từ đạt thành trượt
    cho b=2, c=1, c_protected=1. Bằng chứng lỗi thuộc check_integrity.

    Xem docs/STATS.md § Bảng ghép cặp.
    """
    baseline = {row["task_id"]: row for row in base}
    candidate = {row["task_id"]: row for row in cand}
    table = {"n11": 0, "b": 0, "c": 0, "n00": 0, "c_protected": 0, "flips": []}
    for task_id in sorted(baseline):
        before, after = baseline[task_id], candidate[task_id]
        direction = "n11" if before["passed"] and after["passed"] else (
            "c" if before["passed"] else "b" if after["passed"] else "n00")
        table[direction] += 1
        if direction in {"b", "c"}:
            is_protected = task_id in protected
            table["flips"].append({"task_id": task_id, "family": before["family"],
                                   "direction": direction, "protected": is_protected})
            table["c_protected"] += int(direction == "c" and is_protected)
    return table


def mcnemar_exact(b: int, c: int) -> float:
    """Nhận số nguyên không âm b, c và trả xác suất McNemar exact hai phía.

    Giá trị nằm trong [0, 1]. Không có cặp bất đồng thì p=1. Đầu vào ngoài
    miền gây ValueError. Ví dụ b=10, c=4 cho p xấp xỉ 0,1796.

    Xem docs/STATS.md § McNemar exact.
    """
    if any(type(value) is not int or value < 0 for value in (b, c)):
        raise ValueError("b và c phải là số nguyên không âm")
    m = b + c
    return min(1.0, 2 * sum(comb(m, i) for i in range(min(b, c) + 1)) / (2 ** m))


def decide(stats: dict, prereg: dict) -> tuple[str, list[str]]:
    """Nhận thống kê val hợp lệ và ngưỡng khóa, trả quyết định cùng lý do.

    ACCEPT khi thỏa mọi ngưỡng gate, danh sách lý do khi đó rỗng hoặc chứa
    ghi chú. REJECT trả đúng một chuỗi tiếng Việt cho mỗi ngưỡng bị vi phạm,
    chỉ áp alpha nếu require_significance bật. Giá trị bằng
    ngưỡng được chấp nhận. Ví dụ gain=3 với min_net_gain=4 cho REJECT,
    CLI thoát 1. EvidenceError và ERROR thuộc bước kiểm bằng chứng.

    Xem docs/BENCHMARK.md § Ngưỡng, docs/CONTRACTS.md § Bằng chứng gate.
    """
    checks = [
        (stats["b"] - stats["c"] < prereg["min_net_gain"], "min_net_gain: mức tăng ròng chưa đủ"),
        (stats["c"] > prereg["max_broken"], "max_broken: quá nhiều bài bị làm hỏng"),
        (stats["c_protected"] > prereg["max_protected_broken"], "max_protected_broken: làm hỏng bài protected"),
        (stats["critical"] > prereg["max_critical"], "max_critical: có lỗi nghiêm trọng"),
        (stats["token_increase_pct"] > prereg["max_token_increase_pct"], "max_token_increase_pct: tăng token quá ngưỡng"),
        (prereg["require_significance"] and stats["p_value"] > prereg["alpha"], "alpha: chưa đạt ý nghĩa thống kê"),
    ]
    reasons = [message for failed, message in checks if failed]
    return ("REJECT" if reasons else "ACCEPT", reasons)
