"""Bài 5: Với một file đang sửa, Claude Code nạp những chỉ dẫn nào?

Chạy:  python 05_config_resolver.py      (mô phỏng quy tắc nạp, không đọc cấu hình thật của bạn)
"""
import re

from common import banner

IN_GIT = {
    "CLAUDE.md": None,
    "packages/api/CLAUDE.md": "packages/api/",
}
PERSONAL = {"An": {"~/.claude/CLAUDE.md (luôn viết test trước)": None}, "Bình": {}}
RULES = {
    ".claude/rules/security.md": None,                        # không có paths: luôn nạp
    ".claude/rules/testing.md": ["**/*.test.tsx", "**/*.test.ts"],
    ".claude/rules/terraform.md": ["terraform/**/*"],
}


def glob_match(pattern, path):
    """** khớp nhiều cấp thư mục, * khớp trong một cấp."""
    rx = re.escape(pattern).replace(r"\*\*/", "(?:.*/)?").replace(r"\*", "[^/]*")
    return re.fullmatch(rx, path) is not None


def loaded(user, path):
    out = list(PERSONAL[user])
    out += [f for f, folder in IN_GIT.items() if folder is None or path.startswith(folder)]
    out += [f for f, globs in RULES.items()
            if globs is None or any(glob_match(g, path) for g in globs)]
    return out


def main():
    for path in ("packages/web/Button.tsx", "packages/web/Button.test.tsx",
                 "packages/api/user.test.ts", "terraform/prod/main.tf"):
        banner(path)
        for f in loaded("An", path):
            print("  ", f)

    banner("Vì sao máy Bình không làm theo quy tắc 'viết test trước'?")
    a, b = (set(loaded(u, "packages/web/Button.tsx")) for u in ("An", "Bình"))
    print("   chỉ An có:", a - b)
    print("   -> quy tắc của đội nằm nhầm ở cấp user. Chuyển vào CLAUDE.md của repo.")


if __name__ == "__main__":
    main()
