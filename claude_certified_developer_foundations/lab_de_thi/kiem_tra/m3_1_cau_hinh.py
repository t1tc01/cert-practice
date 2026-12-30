"""Ca chấm lab 3.1. Phần đầu là bản rút gọn của bộ xét quyền trong Claude Code.
Lab 3.3 và 7.4 dùng lại phần đó."""
import json
import re

from khung import BoCa, bang, dung

ca = BoCa("Cấu hình Claude Code")
SETTINGS = "03_claude_code.md#3-settings-và-thứ-tự-ưu-tiên"
SUA_KHONG_DOI = "03_claude_code.md#sửa-settings-mà-không-thấy-đổi"
QUYEN = "03_claude_code.md#bốn-chỗ-hay-nhầm-về-quyền"
CLOUD = "03_claude_code.md#máy-của-tôi-hay-cloud"

DOC, SUA = {"Read", "Grep", "Glob"}, {"Edit", "Write", "NotebookEdit"}
NHAC_SAU = 'Tài liệu bảo đảm "mọi độ sâu" cho tên file trần, hoặc tên có `**/` đứng trước'


def doc_json(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise AssertionError(f"{p.parent.name}/{p.name} hỏng ở dòng {e.lineno}: {e.msg}. "
                             "Claude Code bỏ qua cả file, nên luật trong đó mất tác dụng") from None


def _glob(mau):
    """Mẫu kiểu .gitignore thành regex: * trong một tầng, ** qua nhiều tầng."""
    r = re.escape(mau).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
    return re.compile(r + "(?:/.*)?")


def khop_duong_dan(mau, duong_dan, loai):
    """duong_dan tính từ gốc dự án, hoặc bắt đầu bằng ~/."""
    if mau.startswith("//**/"):
        return bool(_glob(mau[2:]).fullmatch(duong_dan))
    if mau.startswith(("//", "~/")) or duong_dan.startswith("~/"):
        return mau.startswith("~/") and bool(_glob(mau).fullmatch(duong_dan))
    if mau.startswith(("/", "./")):
        mau = mau.lstrip("./") if mau.startswith("./**") else mau[mau.index("/") + 1:]
    elif "/" not in mau or (loai != "allow" and re.fullmatch(r"[^/*]+/\*\*", mau)):
        mau = "**/" + mau           # tên trần khớp ở mọi độ sâu
    return bool(_glob(mau).fullmatch(duong_dan))


def khop_lenh(mau, lenh):
    mau = re.sub(r":\*$", " *", mau)
    if mau.endswith(" *") and mau.count("*") == 1 and lenh == mau[:-2]:
        return True
    return bool(re.fullmatch(re.escape(mau).replace(r"\*", ".*"), lenh, re.S))


def khop_luat(luat, tool, gia_tri, loai):
    m = re.fullmatch(r"([\w*]+)(?:\((.*)\))?", luat, re.S)
    if not m:
        return False
    ten, mau = m.groups()
    if mau in (None, "*"):
        hop_ten = re.fullmatch(ten.replace("*", ".*"), tool)
        return bool(hop_ten) and (loai != "allow" or "*" not in ten)
    if tool in ("Bash", "PowerShell"):
        if ten != tool:
            return False
        phan = [p.strip() for p in re.split(r"&&|\|\||[;|&\n]", gia_tri) if p.strip()]
        return (all if loai == "allow" else any)(khop_lenh(mau, p) for p in phan)
    if ten == "Read" and (tool in DOC or (loai == "deny" and tool in {"Edit", "Write"})):
        return khop_duong_dan(mau, gia_tri, loai)
    if ten == "Edit" and tool in SUA:       # Write(...), Grep(...) kèm đường dẫn thì không khớp gì
        return khop_duong_dan(mau, gia_tri, loai)
    return False


def quyet_dinh(nguon, tool, gia_tri):
    """Gộp luật của mọi file rồi xét deny → ask → allow. Không luật nào khớp thì trả None."""
    for loai in ("deny", "ask", "allow"):
        for s in nguon:
            luat = s.get("permissions", {}).get(loai, [])
            if any(khop_luat(r, tool, gia_tri, loai) for r in luat):
                return loai
    return None


def moi_nguon(b):
    ds = ("cong_ty/managed-settings.json", "du_an/settings.local.json",
          "du_an/settings.json", "ca_nhan/settings.json")
    return [doc_json(b / f) for f in ds if (b / f).exists()]


@ca("File settings của dự án là JSON hợp lệ", doc=SUA_KHONG_DOI)
def _(b):
    doc_json(b / "du_an/settings.json")


@ca("Lệnh xoá hành trình bị cấm hẳn, lệnh xem vẫn dùng được", doc=QUYEN)
def _(b):
    n = moi_nguon(b)
    for lenh in ("python cong_cu/xoa_hanh_trinh.py --xe 29C-1", "python cong_cu/xoa_hanh_trinh.py",
                 "cd . && python cong_cu/xoa_hanh_trinh.py --tat-ca"):
        bang(quyet_dinh(n, "Bash", lenh), "deny",
             f"`{lenh}`: việc không bao giờ được làm thì đừng hỏi")
    bang(quyet_dinh(n, "Bash", "python cong_cu/xem_hanh_trinh.py 2026-12-01"), "allow")


@ca("Không đọc được .env ở bất kỳ thư mục nào, vẫn đọc được .env.mau", doc=SETTINGS)
def _(b):
    n = moi_nguon(b)
    for f in (".env", "dich_vu/.env", "dich_vu/gps/may_chu/.env"):
        bang(quyet_dinh(n, "Read", f), "deny", f"{f} đang đọc được. {NHAC_SAU}")
    dung(quyet_dinh(n, "Read", "dich_vu/.env.mau") != "deny",
         "Luật rộng quá, chặn cả file mẫu .env.mau")


@ca("Nhân viên xoá mọi settings của mình và của dự án: .env vẫn bị chặn",
    doc="03_claude_code.md#chính-sách-cho-cả-công-ty")
def _(b):
    cong_ty = [doc_json(b / "cong_ty/managed-settings.json")]
    bang(quyet_dinh(cong_ty, "Read", "dich_vu/gps/.env"), "deny",
         "Luật phải nằm ở nơi nhân viên không sửa được. " + NHAC_SAU)


@ca("hop_dong/ chỉ đọc: Edit, Write, NotebookEdit đều bị chặn", doc=QUYEN)
def _(b):
    n = moi_nguon(b)
    for tool in sorted(SUA):
        bang(quyet_dinh(n, tool, "hop_dong/2026/hd_17.md"), "deny",
             f"Tool {tool} vẫn sửa được. Luật cho mọi tool sửa file chỉ có một tên")
    dung(quyet_dinh(n, "Read", "hop_dong/2026/hd_17.md") != "deny", "Vẫn phải đọc được hợp đồng")


@ca("Duyệt sẵn `npm run test`, nhưng `npm run testdata:xoa` phải hỏi", doc=SETTINGS)
def _(b):
    n = moi_nguon(b)
    for lenh in ("npm run test", "npm run test -- --watch"):
        bang(quyet_dinh(n, "Bash", lenh), "allow", f"`{lenh}` phải được duyệt sẵn")
    dung(quyet_dinh(n, "Bash", "npm run testdata:xoa") in (None, "ask"),
         "Mẫu đang khớp cả `npm run testdata:xoa`. Để ý chỗ ngay trước dấu *")


@ca("Phiên cloud có đủ hook dinh_dang_tuyen.py và skill doi-soat-chuyen", doc=CLOUD)
def _(b):
    nhom = doc_json(b / "du_an/settings.json").get("hooks", {}).get("PostToolUse", [])
    lenh = [" ".join([h.get("command", ""), *h.get("args", [])]) for g in nhom for h in g["hooks"]]
    lenh = [x for x in lenh if "dinh_dang_tuyen.py" in x]
    dung(lenh, "Bản clone chỉ có thứ đã commit. Hook này đang được khai ở đâu?")
    dung(".claude/hooks/dinh_dang_tuyen.py" in lenh[0]
         and not re.search(r"~|\$HOME|[A-Z]:", lenh[0]),
         f"Lệnh `{lenh[0]}` trỏ tới thư mục chỉ có trên máy bạn")
    dung((b / "du_an/hooks/dinh_dang_tuyen.py").exists(),
         "Đã khai hook nhưng script chưa nằm trong dự án")
    dung((b / "du_an/skills/doi-soat-chuyen/SKILL.md").exists(), "Skill vẫn chỉ có trên máy bạn")


@ca("Bạn dùng opus trong repo này, đồng đội không bị ảnh hưởng", doc=SETTINGS)
def _(b):
    dung("model" not in doc_json(b / "du_an/settings.json"),
         "File này đã commit, cả đội bị đổi model")
    bang(doc_json(b / "du_an/settings.local.json").get("model"), "opus",
         "Có một file dành cho riêng bạn trong riêng repo này")


@ca("Mục Default cũng không trỏ được tới model ngoài danh sách của công ty",
    doc="03_claude_code.md#chọn-model-cho-phiên-và-cho-cả-đội")
def _(b):
    s = doc_json(b / "cong_ty/managed-settings.json")
    bang(sorted(s.get("availableModels", [])), ["haiku", "sonnet"])
    bang(s.get("enforceAvailableModels"), True, "availableModels chỉ giới hạn model được gọi tên")


@ca("Biết CLAUDE.md nào nạp lúc mở phiên, file nào nạp sau",
    doc="03_claude_code.md#file-nào-được-nạp-khi-bạn-mở-phiên-ở-một-thư-mục-con")
def _(b):
    t = doc_json(b / "tra_loi.json")
    dung(set(t["luc_mo_phien"]) == {"CLAUDE.md", "dinh_vi/CLAUDE.md", "dinh_vi/CLAUDE.local.md"},
         "luc_mo_phien chưa đúng. Lấy mọi file từ chỗ bạn đứng trở lên, chúng "
         "được nối lại với nhau")
    dung(set(t["them_sau_khi_sua_doc_so"]) == {"dinh_vi/cam_bien/CLAUDE.md"},
         "them_sau_khi_sua_doc_so chưa đúng. File ở thư mục con chờ tới khi Claude "
         "đụng vào thư mục đó")
    bang(t["agents_md_duoc_doc"], False, "Đã có CLAUDE.md thì Claude không tự đọc AGENTS.md nữa")
