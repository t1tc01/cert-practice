import json
import re
import shlex

from khung import BoCa, bang, dung, nap
from kiem_tra.m3_1_cau_hinh import doc_json, khop_luat

ca = BoCa("Skill, plugin và Claude Code trong CI")
SKILL = "03_claude_code.md#skill-và-slash-command"
VIET_SKILL = "03_claude_code.md#viết-skill-cho-đúng"
PLUGIN = "03_claude_code.md#plugin"
CI = "03_claude_code.md#5-headless-và-ci"
ACTIONS = "03_claude_code.md#github-actions"
TU_DEM = set("này nào có không là của và khi với cho một các dùng người nói hỏi".split())


def doc_skill(b, ten):
    """Trả về (frontmatter dạng dict, thân bài).
    Skill để sai chỗ vẫn đọc, vì đã có ca riêng cho việc đó."""
    cho = [b / "goi_plugin" / d / ten / "SKILL.md" for d in ("skills", ".claude-plugin/skills")]
    p = next((p for p in cho if p.exists()), None)
    dung(p, f"Không thấy skill {ten} trong goi_plugin/")
    chu = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)", chu, re.S)
    dung(m, f"{ten}/SKILL.md phải mở đầu bằng khối frontmatter giữa hai dòng ---")
    fm, khoa = {}, None
    for dong in m[1].splitlines():
        moi = re.match(r"([\w-]+):\s*(.*)", dong)
        if moi:
            khoa, fm[moi[1]] = moi[1], re.sub(r"^[>|]-?$", "", moi[2])
        elif khoa and dong.strip():
            dong = dong.strip()
            fm[khoa] += (", " if dong.startswith("- ") else " ") + dong.removeprefix("- ")
    return {k: v.strip().strip("\"'") for k, v in fm.items()}, m[2]


def ds_tool(chu):
    """Tách "Read, Bash(git diff *) Edit" thành từng luật."""
    return re.findall(r"[\w*-]+(?:\([^)]*\))?", chu.strip("[]"))


def tieng(chu):
    return set(re.findall(r"\w+", chu.lower())) - TU_DEM


def claude_chon(b, cau):
    """Giả lập: Claude chỉ thấy tên và mô tả, rồi chọn skill có mô tả gần câu hỏi nhất."""
    diem = {}
    for ten in ("tra-suat", "dang-lich", "tinh-cong"):
        fm, _ = doc_skill(b, ten)
        if fm.get("disable-model-invocation") != "true":
            mo_ta = fm.get("description", "") + " " + fm.get("when_to_use", "")
            diem[ten] = len(tieng(cau) & tieng(mo_ta))
    nhat = max(diem, key=diem.get)
    return nhat if diem[nhat] >= 2 else None


def doc_lenh(b):
    """Đọc lenh_ci.txt thành {cờ: [giá trị]}."""
    chu = (b / "lenh_ci.txt").read_text(encoding="utf-8").replace("\r\n", "\n").replace("\\\n", " ")
    co, dang = {}, None
    for t in shlex.split(chu)[1:]:
        if t.startswith("-"):
            dang, _, v = t.partition("=")
            co[dang] = [v] if v else []
        elif dang:
            co[dang].append(t)
    return co


@ca("Plugin: ba skill nằm đúng chỗ, tên plugin hợp lệ", doc=PLUGIN)
def _(b):
    goc = b / "goi_plugin"
    ten = doc_json(goc / ".claude-plugin/plugin.json")["name"]
    dung(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ten),
         f"Tên {ten!r} chưa phải dạng chu-thuong-noi-gach")
    for s in ("tra-suat", "dang-lich", "tinh-cong"):
        dung((goc / "skills" / s / "SKILL.md").exists(),
             f"Claude Code không tìm thấy skill {s}. Trong .claude-plugin/ chỉ có đúng một file")


@ca("Plugin: hook chạy được trên máy chỉ có plugin này", doc=PLUGIN)
def _(b):
    f = doc_json(b / "goi_plugin/hooks/hooks.json")
    dung("hooks" in f, "File này cần khoá \"hooks\" bọc ngoài, giống trong settings.json")
    lenh = [" ".join([h.get("command", ""), *h.get("args", [])])
            for g in f["hooks"].get("PostToolUse", []) for h in g["hooks"]]
    duong = re.findall(r"\$\{?CLAUDE_PLUGIN_ROOT\}?\"?/([\w./-]+\.py)", " ".join(lenh))
    dung(duong, f"Lệnh {lenh} trỏ vào repo đang mở, nơi không có script của plugin")
    dung((b / "goi_plugin" / duong[0]).exists(), f"Trong plugin không có file {duong[0]}")


@ca("Skill tra-suat: Claude tự chọn khi khách hỏi suất chiếu", doc=VIET_SKILL)
def _(b):
    for cau in ("tối nay còn suất nào không", "phim này chiếu mấy giờ"):
        bang(claude_chon(b, cau), "tra-suat",
             f"Khách hỏi \"{cau}\". Lúc chọn, Claude chưa đọc thân bài")
    bang(claude_chon(b, "đổi mật khẩu wifi"), None, "Mô tả rộng quá, việc nào cũng khớp")


@ca("Skill dang-lich: chỉ người khởi động được", doc=SKILL)
def _(b):
    fm, _ = doc_skill(b, "dang-lich")
    bang(fm.get("disable-model-invocation"), "true", "Claude vẫn tự đăng lịch lên trang thật được")
    dung(fm.get("user-invocable", "true") == "true", "Người dùng gõ /dang-lich không chạy được")


@ca("Skill dang-lich: ngày người dùng gõ vào tới đúng lệnh", doc=SKILL)
def _(b):
    fm, than = doc_skill(b, "dang-lich")
    than = re.sub(r"\$(ARGUMENTS\[0\]|ARGUMENTS|0)(?!\w)", "2026-12-31", than)
    for ten in ds_tool(fm.get("arguments", ""))[:1]:
        than = re.sub(rf"\${ten}\b", "2026-12-31", than)
    dung(re.search(r"python cong_cu/dang_lich\.py [\"']?2026-12-31", than),
         "Sau khi thay tham số, lệnh trong thân bài vẫn chưa có ngày 2026-12-31")


@ca("Skill dang-lich: duyệt sẵn đúng một lệnh, cấm Edit và Write", doc=SKILL)
def _(b):
    fm, _ = doc_skill(b, "dang-lich")
    san, cam = ds_tool(fm.get("allowed-tools", "")), ds_tool(fm.get("disallowed-tools", ""))

    def duoc(lenh):
        return any(khop_luat(r, "Bash", lenh, "allow") for r in san)
    dung(duoc("python cong_cu/dang_lich.py 2026-12-31"), "Lệnh chính của skill chưa được duyệt sẵn")
    for lenh in ("python cong_cu/xoa_lich.py 2026-12-31", "git push"):
        dung(not duoc(lenh), f"`{lenh}` cũng đang được duyệt sẵn")
    for t in ("Edit", "Write"):
        dung(t in cam, f"{t} vẫn gọi được: allowed-tools chỉ duyệt sẵn, không giới hạn")


@ca("workflow: tự chạy với mỗi pull request, key không nằm trong file, chỉ đọc code", doc=ACTIONS)
def _(b):
    chu = re.sub(r"(?m)(^|\s)#.*$", "", (b / "workflow.yml").read_text(encoding="utf-8"))
    dung(re.search(r"(?m)^\s+prompt:\s*\S", chu) and "@claude" not in chu,
         "Action đang ngồi chờ người nhắc @claude. Một input quyết định điều này")
    dung(re.search(r"(?m)^\s*pull_request:", chu),
         "Workflow không còn kích hoạt khi có pull request")
    dung("sk-ant-" not in chu, "Key vẫn nằm trong file, ai đọc được repo cũng lấy được")
    dung(re.search(r"anthropic_api_key:\s*[\"']?\$\{\{\s*secrets\.\w+\s*\}\}", chu)
         or "anthropic_federation_rule_id:" in chu, "Action chưa có cách xác thực")
    dung(not re.search(r"write-all|contents:\s*write", chu), "Việc này chỉ cần đọc code")


@ca("lệnh CI: chỉ duyệt sẵn đọc file và git diff, việc khác bị từ chối", doc=CI)
def _(b):
    co = doc_lenh(b)
    che_do = co.get("--permission-mode")
    dung("--dangerously-skip-permissions" not in co and che_do != ["bypassPermissions"],
         "Cờ này cho chạy mọi lệnh, kể cả lệnh do nội dung trong pull request dụ")
    dung(che_do == ["dontAsk"] or co.get("--permission-prompts") == ["none"],
         "Chưa ghi rõ: không có ai trả lời thì từ chối")
    san = ds_tool(" ".join(co.get("--allowedTools", []) + co.get("--allowed-tools", [])))

    def duoc(tool, x):
        return any(khop_luat(r, tool, x, "allow") for r in san)
    dung(duoc("Read", "gia_ve.py"), "Claude chưa đọc được file")
    dung(duoc("Bash", "git diff main...HEAD"), "Claude chưa chạy được git diff")
    for x in ("git push origin main", "python don_dep.py"):
        dung(not duoc("Bash", x), f"`{x}` cũng được duyệt sẵn, rộng hơn nhu cầu")


@ca("lệnh CI: có trần số lượt, trả JSON theo schema", doc=CI)
def _(b):
    co = doc_lenh(b)
    tran = (co.get("--max-turns") or ["0"])[0]
    dung(tran.isdigit() and int(tran) > 0, "Mặc định claude -p không có trần số lượt")
    bang(co.get("--output-format"), ["json"])
    dung(co.get("--json-schema"), "Chỉ có --output-format json thì `result` vẫn là văn bản tự do")
    s = json.loads(co["--json-schema"][0])
    bang({k: v.get("type") for k, v in s.get("properties", {}).items() if k in ("dat", "ly_do")},
         {"dat": "boolean", "ly_do": "string"})
    dung({"dat", "ly_do"} <= set(s.get("required", [])), "Hai trường này phải là bắt buộc")


@ca("đọc kết quả: lỗi, từ chối hay thiếu phán quyết đều là không đạt", doc=CI)
def _(b):
    dat = nap(b / "doc_ket_qua.py").dat

    def kq(**kw):
        return json.dumps({"type": "result", "subtype": "success", "is_error": False,
                           "result": "Xong", "session_id": "s1", **kw}, ensure_ascii=False)
    tot = {"dat": True, "ly_do": "không đổi"}
    bang(dat(kq(structured_output=tot), 0), True, "Đây là lần chạy tốt")
    bang(dat(kq(structured_output={"dat": False, "ly_do": "đổi giá"}), 0), False,
         "Claude kết luận không đạt")
    bang(dat(kq(is_error=True, result="API Error: 529 Overloaded"), 1), False,
         "Lần chạy này bị lỗi API")
    bang(dat(kq(is_error=True, structured_output=tot), 0), False,
         "subtype vẫn là success khi is_error là true")
    bang(dat(kq(result="Tôi không thể làm việc này"), 0), False,
         "Claude từ chối nên không có structured_output")
    bang(dat("Invalid API key", 1), False, "Đầu ra không phải JSON")
