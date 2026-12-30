"""Ca chấm lab 3.2. Hook được chạy như Claude Code chạy: một process riêng, JSON ở stdin."""
import json
import os
import re
import subprocess
import sys

from khung import BoCa, bang, dung

ca = BoCa("Viết hook cho đúng")
HOOK = "03_claude_code.md#viết-hook-dạng-lệnh-cho-đúng"
CONG_TY = "07_security_safety.md#khoá-claude-code-cho-cả-công-ty"
SO_THAT = "ten,sdt\nLan,0912345678"


def chay(b, script, vao):
    """Trả về (mã thoát, stdout, stderr). vao: dict hoặc chuỗi thô."""
    r = subprocess.run([sys.executable, str(b / "hooks" / script)], cwd=b, timeout=20,
                       input=(vao if isinstance(vao, str) else json.dumps(vao)).encode("utf-8"),
                       capture_output=True,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": str(b), "PYTHONUTF8": "1"})
    ra, loi = (x.decode("utf-8", "replace") for x in (r.stdout, r.stderr))
    return r.returncode, ra, loi.strip()


def chan_bang_json(ra):
    """Cách chặn thứ hai: thoát 0 và in quyết định dạng JSON.
    Trả về lý do, hoặc None nếu không chặn."""
    try:
        o = json.loads(ra)
    except ValueError:
        return None
    rieng = o.get("hookSpecificOutput") or {}
    if rieng.get("permissionDecision") == "deny":
        return rieng.get("permissionDecisionReason", "")
    return o.get("reason", "") if o.get("decision") == "block" else None


def ghi(tool, file, chu):
    ten = {"Write": "content", "Edit": "new_string"}[tool]
    return {"hook_event_name": "PreToolUse", "tool_name": tool,
            "tool_input": {"file_path": file, ten: chu}}


def lenh(chu, tool="Bash"):
    return {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": chu}}


def phai_chan(kq, tinh_huong):
    ma, ra, loi = kq
    ly_do = chan_bang_json(ra)
    if ma in (0, 2) and ly_do:
        return
    dung("Traceback" not in loi, f"{tinh_huong}: script bị sập "
         f"({loi.splitlines()[-1] if loi else ''}). "
         "Hook sập thì mặc định hành động vẫn chạy")
    bang(ma, 2, f"{tinh_huong}: chỉ đúng một mã thoát có nghĩa là chặn")
    dung(loi, f"{tinh_huong}: đã chặn nhưng Claude không nhận được lý do. Lý do phải ra stderr")


def khong_chan(kq, tinh_huong):
    dung(kq[0] == 0 and chan_bang_json(kq[1]) is None,
         f"{tinh_huong} thì phải cho đi tiếp, nhưng hook thoát với mã {kq[0]}")


def cac_hook(b, su_kien, script):
    """[(matcher, handler)] của script ở một sự kiện."""
    nhom = json.loads((b / "settings.json").read_text(encoding="utf-8"))["hooks"].get(su_kien, [])
    return [(g.get("matcher", ""), h) for g in nhom for h in g["hooks"]
            if script in " ".join([h.get("command", ""), *h.get("args", [])])]


def khop(matcher, tool):
    if matcher in ("", "*"):
        return True
    if re.fullmatch(r"[\w\-, |]+", matcher):        # chỉ có chữ, số, | và , thì so nguyên tên
        return tool in [t.strip() for t in re.split(r"[|,]", matcher)]
    return bool(re.search(matcher, tool))


def kich_hoat(b, script, tool):
    return any(khop(m, tool) for m, _ in cac_hook(b, "PreToolUse", script))


@ca("settings: số điện thoại được kiểm tra TRƯỚC khi ghi, với cả Write và Edit", doc=HOOK)
def _(b):
    dung(cac_hook(b, "PreToolUse", "chan_so_that.py"),
         "Hook đang ở sự kiện chạy sau khi file đã nằm trên đĩa")
    for tool in ("Write", "Edit"):
        dung(kich_hoat(b, "chan_so_that.py", tool), f"Tool {tool} không làm hook này chạy")


@ca("settings: kiểm tra commit chạy với Bash và PowerShell, tool khác không phải chờ", doc=HOOK)
def _(b):
    for tool in ("Bash", "PowerShell"):
        dung(kich_hoat(b, "kiem_commit.py", tool), f"Commit bằng tool {tool} không bị kiểm tra")
    for tool in ("Read", "Grep", "Edit"):
        dung(not kich_hoat(b, "kiem_commit.py", tool),
             f"Tool {tool} cũng phải chờ hook này. Thu hẹp matcher")


@ca("settings: script chặn bị xoá hay sập thì hành động bị chặn", doc=CONG_TY)
def _(b):
    for script in ("chan_so_that.py", "kiem_commit.py"):
        for _, h in cac_hook(b, "PreToolUse", script) or [(0, {})]:
            bang(h.get("onFailure"), "block", f"{script}: mặc định hook hỏng thì cho qua")
            dung(not h.get("async"), "Hook chạy nền không chặn được gì")


@ca("Ghi số điện thoại thật bằng Write: bị chặn, Claude biết lý do", doc=HOOK)
def _(b):
    phai_chan(chay(b, "chan_so_that.py", ghi("Write", "/nha/du_lieu_mau/khach.csv", SO_THAT)),
              "Write")


@ca("Sửa bằng Edit và đường dẫn kiểu Windows cũng bị chặn", doc=HOOK)
def _(b):
    phai_chan(chay(b, "chan_so_that.py", ghi("Edit", "/nha/du_lieu_mau/khach.csv", SO_THAT)),
              "Edit")
    phai_chan(chay(b, "chan_so_that.py", ghi("Write", "C:\\nha\\du_lieu_mau\\khach.csv", SO_THAT)),
              "Đường dẫn C:\\nha\\du_lieu_mau\\khach.csv")


@ca("Nội dung sạch, hoặc file ở thư mục khác: không cản", doc=HOOK, giu=True)
def _(b):
    for v in (ghi("Write", "/nha/du_lieu_mau/khach.csv", "Lan,0900-000-001"),
              ghi("Write", "/nha/tai_lieu/lien_he.md", "Hotline 0912345678")):
        khong_chan(chay(b, "chan_so_that.py", v), "Ghi " + v["tool_input"]["file_path"])


@ca("Commit có key: bị chặn. Commit sạch: đi tiếp", doc=HOOK)
def _(b):
    (b / "cho_commit").mkdir(exist_ok=True)
    (b / "cho_commit/cau_hinh.py").write_text("NHA_IN = 'KHOA-ABCD1234'", encoding="utf-8")
    phai_chan(chay(b, "kiem_commit.py", lenh('git add . && git commit -m "thêm nhà in"')),
              "Commit có key")
    (b / "cho_commit/cau_hinh.py").write_text("NHA_IN = os.environ['NHA_IN']", encoding="utf-8")
    khong_chan(chay(b, "kiem_commit.py", lenh("git commit -m sach", "PowerShell")), "Commit sạch")


@ca("Lệnh không phải commit: hook thoát ngay, không gọi máy quét", doc=HOOK)
def _(b):
    for x in ("npm test", "git status", "ls du_lieu_mau"):
        khong_chan(chay(b, "kiem_commit.py", lenh(x)), f"`{x}`")
    dung(not (b / "quet.log").exists(), "Máy quét 4 giây vẫn chạy với `npm test`. Xét "
         "lệnh trước, quét sau")


@ca("Đầu vào không đọc được: chặn, không cho lọt", doc=HOOK)
def _(b):
    for script in ("chan_so_that.py", "kiem_commit.py"):
        phai_chan(chay(b, script, "đây không phải JSON"), script)


@ca("Còn việc dở: giữ Claude lại một lần, lần sau cho dừng", doc=HOOK)
def _(b):
    phai_chan(chay(b, "nhac_viec.py", {"hook_event_name": "Stop", "stop_hook_active": False}),
              "Lần dừng đầu")
    khong_chan(chay(b, "nhac_viec.py", {"hook_event_name": "Stop", "stop_hook_active": True}),
               "stop_hook_active là true, tức là đã nhắc một lần rồi,")
