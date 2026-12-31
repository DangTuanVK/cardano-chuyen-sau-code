# Mã nguồn của sách "Cardano chuyên sâu"

Mã nguồn đi kèm sách **Cardano chuyên sâu -- Từ mô hình EUTXO đến Ouroboros Praos và quản
trị trên chuỗi: giao thức, mã nguồn và thực nghiệm** (TS. Đặng Minh Tuấn). Sách đang được
viết; hiện kho có mã của Chương 1 đến Chương 3. Số liệu in trong sách do các chương trình ở đây sinh ra,
đầu ra gốc lưu ở `chNN/ket-qua/`. Trong sách, đường dẫn bắt đầu bằng `code/` tính từ thư
mục gốc của kho này.

> **Cảnh báo.** Script `mang/mang.sh` sinh khóa cho mạng thử cục bộ; không dùng các khóa đó
> trên mạng công khai. Các mô-đun mật mã trong `thuvien/` phục vụ minh họa, không chạy trong thời
> gian hằng; không dùng với khóa giữ tiền thật.

## Cấu trúc

```
ch01/koios.py       đầu chuỗi, mốc phiên bản, cung ADA, 1000 khối mạng chính (đọc qua Koios)
ch01/tham_so.py     tham số giao thức và đề xuất hard fork (đọc qua Koios)
ch01/thoi_gian.py   đổi slot sang epoch và giờ UTC, xác suất tạo khối
ch01/phan_bo.py     phân bố khoảng cách khối so với phân bố hình học
ch01/vong_doi.py    gửi một giao dịch trên mạng cục bộ, lần theo nhật ký của nút
ch02/bam_ky.py      Blake2b, Ed25519, đối chiếu khóa của cardano-cli
ch02/duong_cong_nho.py  nhóm điểm trên đường cong nhỏ p = 73, dùng trong các ví dụ tính tay
ch02/tien_hoa_kes.py    tiến hóa khóa KES dạng tổng, 2 tầng và 6 tầng
ch02/vi_hd.py       từ câu ghi nhớ tới khóa và địa chỉ (CIP-0003, CIP-1852)
ch02/dia_chi.py     mã hóa, giải mã địa chỉ, vector của CIP-0019
ch02/giao_dich.py   đọc từng byte của một giao dịch, tính mã giao dịch
ch02/mang_chinh.py  mã và chữ ký của 100 giao dịch mạng chính (đọc qua Koios)
ch02/lay_khoi.py, khoi.py   kiểm chứng chỉ vận hành, KES, VRF, thân khối
ch02/lan_theo.sh, ngan_xep.py   ngăn xếp Haskell của nút khi tính VRF (gdb)
ch03/gia_tri.py     đại số giá trị đa tài sản, dạng nén, min-UTXO, vân tay CIP-0014
ch03/tai_san.py     đúc, chuyển, đốt tài sản; tám giao dịch cố ý sai (mạng cục bộ)
ch03/bo-dem/, bo_dem.py   bộ đếm Aiken: datum, token trạng thái, kịch bản tham chiếu
ch03/lan_theo.py, vet.py  ngăn xếp Haskell của nút ở quy tắc UTXO (gdb)
ch03/mang_chinh.py  đầu ra và tài sản trong 30 khối mạng chính (đọc qua Koios)
thuvien/mang.py     mở, dùng và đóng mạng cục bộ từ Python
thuvien/            Ed25519 và ECVRF, KES, CBOR, Bech32 bằng Python thuần
mang/mang.sh        mạng cục bộ một nút ở kỷ nguyên Conway, giao thức 11
phuluc/             công cụ kiểm mã trích của sách và tra cứu mã Haskell
VERSIONS.md         phiên bản mã nguồn mà sách đối chiếu
```

## Chạy

Cần Python 3.8 trở lên. `vong_doi.py` và `mang.sh` cần thêm `cardano-node`, `cardano-cli` và
`cardano-testnet` của bản phát hành cardano-node 11.2.4 trên `PATH`.

```bash
cd ch01 && python3 thoi_gian.py && cd ..   # không cần mạng
python3 ch01/vong_doi.py /tmp/mang-ch01    # tham số là thư mục chưa tồn tại
```

Mạng cho `lay_khoi.py` và `lan_theo.sh` (cần `gdb` có Python) mở bằng `mang/mang.sh`; `vi_hd.py` cần
danh sách từ BIP-39, lệnh tải ghi ở đầu tệp.
`mang_chinh.py` tự tải các giao dịch của đúng những khối trong sách ở lần chạy đầu.

```bash
KES=100 bash mang/mang.sh chay /tmp/mang-ch02 &
python3 ch02/lay_khoi.py /tmp/mang-ch02 && python3 ch02/khoi.py
```

Các chương trình mạng của `ch03/` tự mở và đóng mạng; tham số là thư mục chưa tồn tại, có đường dẫn ngắn.
`bo_dem.py` cần `aiken` 1.1.24 và chạy `aiken build` trong `ch03/bo-dem/` trước.

Các script trong `phuluc/` chạy từ thư mục gốc của sách, với các kho mã tải về theo
`VERSIONS.md`; `tra_haskell.py` cần gói `tree-sitter` và `tree-sitter-haskell`.

## Giấy phép

MIT, xem `LICENSE`.
