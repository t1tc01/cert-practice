"""Khung chấm dùng chung. Bạn không cần sửa file này."""
import importlib.util
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent


class BoCa(list):
    """Danh sách ca kiểm tra của một lab. Dùng làm decorator:

        ca = BoCa("Tên lab")

        @ca("Mô tả điều phải đúng", doc="02_applications_integration.md#ten-muc")
        def _(b):                      # b là module bài làm, hoặc Path nếu bài là thư mục
            bang(b.ham(1), 2, "gợi ý khi sai")

    giu=True: ca vốn đã đúng ở bản gốc, có mặt để bạn không làm hỏng nó khi sửa.
    """

    def __init__(self, ten):
        super().__init__()
        self.ten = ten

    def __call__(self, mo_ta, *, doc, giu=False):
        def dang_ky(ham):
            self.append({"mo_ta": mo_ta, "doc": doc, "giu": giu, "ham": ham})
            return ham
        return dang_ky


def bang(that, mong, goi_y=""):
    """Hai giá trị phải bằng nhau."""
    if that != mong:
        raise AssertionError(f"nhận được {that!r}, cần {mong!r}" + (f". {goi_y}" if goi_y else ""))


def dung(dieu_kien, goi_y):
    """Điều kiện phải đúng."""
    if not dieu_kien:
        raise AssertionError(goi_y)


def phai_loi(kieu, ham, *a, goi_y="đáng lẽ phải báo lỗi", **kw):
    """Lời gọi phải ném đúng loại lỗi. Trả về lỗi đó để kiểm tra tiếp."""
    try:
        ham(*a, **kw)
    except kieu as e:
        return e
    raise AssertionError(goi_y)


def nap(duong_dan):
    """Nạp một bài: file .py thành module, thư mục thì trả về Path."""
    if duong_dan.is_dir():
        return duong_dan
    ten = f"_{duong_dan.parent.name}_{duong_dan.stem}"
    spec = importlib.util.spec_from_file_location(ten, duong_dan)
    module = importlib.util.module_from_spec(spec)
    sys.modules[ten] = module
    spec.loader.exec_module(module)
    return module
