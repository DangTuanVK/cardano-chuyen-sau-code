# Mã nguồn của sách "Cardano chuyên sâu"

Mã nguồn đi kèm sách **Cardano chuyên sâu -- Từ mô hình EUTXO đến Ouroboros Praos và quản
trị trên chuỗi: giao thức, mã nguồn và thực nghiệm** (TS. Đặng Minh Tuấn). Sách đang được
viết; hiện kho có mã của Chương 1. Số liệu in trong sách do các chương trình ở đây sinh ra,
đầu ra gốc lưu ở `chNN/ket-qua/`. Trong sách, đường dẫn bắt đầu bằng `code/` tính từ thư
mục gốc của kho này.

> **Cảnh báo.** Script `mang/mang.sh` sinh khóa cho mạng thử cục bộ; không dùng các khóa đó
> trên mạng công khai.

## Cấu trúc

```
ch01/koios.py       đầu chuỗi, mốc phiên bản, cung ADA, 1000 khối mạng chính (đọc qua Koios)
ch01/tham_so.py     tham số giao thức và đề xuất hard fork (đọc qua Koios)
ch01/thoi_gian.py   đổi slot sang epoch và giờ UTC, xác suất tạo khối
ch01/phan_bo.py     phân bố khoảng cách khối so với phân bố hình học
ch01/vong_doi.py    gửi một giao dịch trên mạng cục bộ, lần theo nhật ký của nút
mang/mang.sh        mạng cục bộ một nút ở kỷ nguyên Conway, giao thức 11
phuluc/             công cụ kiểm mã trích của sách và tra cứu mã Haskell
VERSIONS.md         phiên bản mã nguồn mà sách đối chiếu
```

## Chạy

Cần Python 3.7 trở lên. `vong_doi.py` và `mang.sh` cần thêm `cardano-node`, `cardano-cli` và
`cardano-testnet` của bản phát hành cardano-node 11.2.4 trên `PATH`.

```bash
cd ch01 && python3 thoi_gian.py && cd ..   # không cần mạng
python3 ch01/vong_doi.py /tmp/mang-ch01    # tham số là thư mục chưa tồn tại
```

Các script trong `phuluc/` chạy từ thư mục gốc của sách, với các kho mã tải về theo
`VERSIONS.md`; `tra_haskell.py` cần gói `tree-sitter` và `tree-sitter-haskell`.

## Giấy phép

MIT, xem `LICENSE`.
