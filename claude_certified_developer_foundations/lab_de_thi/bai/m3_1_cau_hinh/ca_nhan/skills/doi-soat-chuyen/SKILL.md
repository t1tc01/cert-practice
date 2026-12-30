---
name: doi-soat-chuyen
description: Đối soát số chuyến xe trong ngày với phiếu giao hàng. Dùng khi có người nói "đối soát chuyến", "lệch phiếu".
---
1. Đọc phiếu giao trong `phieu/<ngày>.csv`.
2. So với kết quả của `python cong_cu/xem_hanh_trinh.py <ngày>`.
3. Lập bảng những chuyến bị lệch, ghi rõ lệch ở đâu.
