"""Chấm bài.

  python cham.py                 danh sách lab và số ca đã đạt
  python cham.py 2.1             chấm lab 2.1 của bạn
  python cham.py 2.1 --dap-an    chấm lời giải mẫu
  python cham.py --tu-kiem       kiểm tra chính bộ lab (dành cho người soạn)
"""
import contextlib
import io
import re
import shutil
import sys
import tempfile
from pathlib import Path

from khung import GOC, nap

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8")
sys.path.insert(0, str(GOC))
sys.dont_write_bytecode = True


def cac_lab():
    """{"2.1": "m2_1_vong_lap_tool"} theo thứ tự."""
    ds = {}
    for f in (GOC / "kiem_tra").glob("m*_*.py"):
        m, n = re.match(r"m(\d+)_(\d+)_", f.name).groups()
        ds[f"{m}.{n}"] = f.stem
    return dict(sorted(ds.items(), key=lambda x: [int(i) for i in x[0].split(".")]))


def tim(thu_muc, ten):
    for p in (GOC / thu_muc / f"{ten}.py", GOC / thu_muc / ten):
        if p.exists():
            return p
    raise SystemExit(f"Không thấy bài {thu_muc}/{ten}")


def cham(ten, thu_muc):
    """Trả về [(ca, thông báo lỗi hoặc None)]. Mỗi ca nạp lại bài từ đầu nên không ảnh hưởng nhau."""
    bo = nap(GOC / "kiem_tra" / f"{ten}.py").ca
    ket_qua = []
    for ca in bo:
        loi = None
        with tempfile.TemporaryDirectory() as tam, contextlib.redirect_stdout(io.StringIO()):
            try:
                goc = tim(thu_muc, ten)
                if goc.is_dir():        # bài là thư mục: chấm trên bản sao
                    goc = Path(shutil.copytree(goc, Path(tam) / ten))
                ca["ham"](nap(goc))
            except AssertionError as e:
                loi = str(e) or "sai"
            except NotImplementedError:
                loi = "phần này chưa viết"
            except Exception as e:      # bài làm có thể ném bất cứ lỗi gì
                loi = f"code báo {type(e).__name__}: {e}"
        ket_qua.append((ca, loi))
    return bo.ten, ket_qua


def in_ket_qua(ma, ten_lab, ket_qua):
    print(f"\nLab {ma}: {ten_lab}\n")
    for ca, loi in ket_qua:
        print(f"  {'✘' if loi else '✔'} {ca['mo_ta']}")
        if loi:
            print(f"      → {loi}")
            print(f"      Đọc: ../theory/{ca['doc']}")
    dat = sum(not loi for _, loi in ket_qua)
    print(f"\n{dat}/{len(ket_qua)} ca đạt." + (" Xong lab này!" if dat == len(ket_qua) else ""))
    return dat == len(ket_qua)


def tu_kiem():
    """Lời giải phải đạt mọi ca. Bản gốc phải trượt đúng các ca không có giu=True."""
    hong = tong = 0
    for ma, ten in cac_lab().items():
        for ca, loi in cham(ten, "dap_an")[1]:
            tong += 1
            if loi:
                hong += 1
                print(f"{ma} LỜI GIẢI TRƯỢT: {ca['mo_ta']} → {loi}")
        for ca, loi in cham(ten, "bai")[1]:
            if bool(loi) == ca["giu"]:
                hong += 1
                print(f"{ma} BẢN GỐC {'trượt ca giu' if loi else 'ĐẠT SẴN'}: {ca['mo_ta']} → {loi}")
    print(f"{len(cac_lab())} lab, {tong} ca, {hong} chỗ hỏng")
    return hong == 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--tu-kiem" in sys.argv:
        sys.exit(0 if tu_kiem() else 1)
    labs = cac_lab()
    if not args:
        for ma, ten in labs.items():
            ten_lab, kq = cham(ten, "bai")
            dat = sum(not loi for _, loi in kq)
            print(f"  {'✔' if dat == len(kq) else ' '} {ma:5} {dat:2}/{len(kq):<2}  {ten_lab}")
        print("\nChấm một lab: python cham.py 2.1")
        return
    if args[0] not in labs:
        raise SystemExit(f"Không có lab {args[0]}. Các lab: {', '.join(labs)}")
    ten = labs[args[0]]
    ten_lab, kq = cham(ten, "dap_an" if "--dap-an" in sys.argv else "bai")
    sys.exit(0 if in_ket_qua(args[0], ten_lab, kq) else 1)


if __name__ == "__main__":
    main()
