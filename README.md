# Mã nguồn của sách "Cardano chuyên sâu"

Mã nguồn đi kèm sách **Cardano chuyên sâu -- Từ mô hình EUTXO đến Ouroboros Praos và quản
trị trên chuỗi: giao thức, mã nguồn và thực nghiệm** (TS. Đặng Minh Tuấn). Bản thảo đủ
14 chương đã rà soát nguồn, chờ tác giả duyệt; kho có mã của Chương 1 đến Chương 14 và của các phụ lục. Số liệu in trong sách do các chương trình ở đây sinh ra,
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
ch04/phi.py         công thức phí, phí kịch bản tham chiếu theo bậc, 246 giao dịch mạng chính (đọc qua Koios)
ch04/sts.py         sổ cái thu nhỏ: quy tắc MEMPOOL, LEDGER, UTXOW, UTXO bằng Python
ch04/loi.py         dựng giao dịch từ byte, gây từng lỗi của quy tắc sổ cái (mạng cục bộ)
ch04/phi_kich_ban.py  phí kịch bản tham chiếu do nút đòi, so với công thức (mạng cục bộ)
ch04/bao_toan.py    các ngăn ADA trước và sau giao dịch, qua ranh giới epoch (mạng cục bộ)
ch04/bo_nho_cho.py  mempool: chuỗi giao dịch phụ thuộc, slot kiểm, đầy dung lượng (mạng cục bộ)
ch04/khoa_coc.py    tập khóa phải ký và tiền cọc của các chuỗi chứng chỉ (mạng cục bộ)
ch04/cat_khoi.py    các khối đầy theo số byte kịch bản tham chiếu, thứ tự giao dịch trong khối (mạng cục bộ)
                    cat_khoi_lan_2.txt là kết quả của một lần chạy khác, khối đầu được tạo sớm hơn
ch04/bien_phi.py    phí sát ngưỡng mã hóa, tách giao dịch, chi phí làm đầy một khối (thuần Python)
ch04/lan_theo.py    ngăn xếp Haskell của nút theo cây quy tắc LEDGER (gdb)
ch05/uplc.py        đọc, in hạng Untyped Plutus Core; mã hóa và giải mã flat
ch05/cek.py         máy CEK, 52 hàm dựng sẵn của lô 1 và 2, mô hình chi phí, rút gọn từng bước
ch05/mo_hinh.py     mô hình chi phí của mạng chính (đọc qua Koios), lưu ở mo_hinh_v3.json
ch05/vi_du.py       chạy từng bước, thứ tự tính, đệ quy, giới hạn giao dịch
ch05/hop_chuan.py   đối chiếu với bộ kiểm hợp chuẩn của kho plutus
ch05/chi_phi.py     chi phí các cách viết cùng một phép tính, so với aiken
ch05/nut.py         đối chiếu chi phí và lỗi với một nút thật (mạng cục bộ)
ch05/mang_chinh.py  kịch bản và đơn vị thực thi trong 30 khối mạng chính (đọc qua Koios)
ch05/bo_sung.py     Y và Z, phép thế so với môi trường, kích thước đối số, phép chia, gán biến, byte flat
ch05/moi_truong.py  môi trường dạng danh sách nhị phân lệch: đếm nút khi tra biến trong 32 kịch bản mạng chính
ch05/nut_them.py    hàm thiếu tham số chi phí, giới hạn số nguyên, byte thừa, chỉ số ghi dài trên nút thật
ch05/lan_theo.py    ngăn xếp Haskell của nút khi chạy một kịch bản (gdb)
ch06/kich-ban/      kịch bản Aiken "căn bậc hai", dùng cho cả tiêu và đúc
ch06/the_chap.py    kịch bản hỏng và mất thế chấp; từng điều kiện của thế chấp (mạng cục bộ)
ch06/loi_pha_1.py   lỗi về datum, redeemer, mã toàn vẹn, ngữ cảnh, khoảng hiệu lực (mạng cục bộ)
ch06/ngu_canh.py    dựng ScriptContext V1, V2, V3 từ byte, so với ngữ cảnh của nút (mạng cục bộ)
ch06/tu_xa.py       gửi giao dịch bằng giao thức nút--nút, xem nút sửa cờ hợp lệ (mạng cục bộ)
ch06/dem_chay.py, dem_gdb.py  đếm số lần nút chạy kịch bản của một giao dịch (gdb)
ch06/lan_theo.py    ngăn xếp Haskell của nút qua hai pha (gdb)
ch06/muc_dich.py    một giao dịch có đủ sáu mục đích: khóa redeemer, scriptInfo, chỉ số sai (mạng cục bộ)
ch06/phien_ban.py   cùng một giao dịch ở phiên bản giao thức 9, 10 và 11 (ba mạng cục bộ)
ch06/tham_chieu.py  phí của bốn cách đưa kịch bản và datum, đọc chung, datum kèm thêm (mạng cục bộ)
ch06/khoi.py        byte của một khối có hai giao dịch hỏng, mã băm thân, tiền thu (mạng cục bộ)
ch06/mang_chinh.py  thế chấp trong 1000 khối mạng chính (đọc qua Koios)
ch06/bai_toan.py    các con số tính tay của chương
ch06/chung.py       phần dùng chung của các chương trình trên
ch07/ky-quy/        dự án Aiken: ký quỹ ba bên, chợ, kiểm gộp bằng rút thưởng 0, bộ kiểm thử
ch07/bien_the.py    kiểm thử đột biến: 15 bản hợp đồng bị sửa một phép kiểm (aiken)
ch07/kiem_thu.py    chạy bộ kiểm thử, phản ví dụ của các biến thể (aiken)
ch07/rut_gon.py     bộ sinh ngẫu nhiên và phép rút gọn phản ví dụ của Aiken bằng Python
ch07/vong_doi.py    vòng đời một đơn hàng, đơn vị thực thi và phí (mạng cục bộ)
ch07/may.py         máy trạng thái bằng Python, khả năng thoát, đối chiếu 48 tổ hợp (mạng cục bộ)
ch07/tan_cong.py    bảy giao dịch tấn công và ghép hai hợp đồng (mạng cục bộ)
ch07/datum_hong.py  datum và redeemer sai khuôn dạng (mạng cục bộ)
ch07/gom_chi_phi.py kiểm từng đầu vào so với kiểm gộp (mạng cục bộ)
ch07/them/         hợp đồng bổ sung: đơn có token chứng nhận, kiểm gộp bằng hai kịch bản, tám ca thử ở biên thời gian
ch07/them.py       biên dịch them/, dịch ky_quy ở ba mức vết, đột biến ở biên (aiken)
ch07/chung_nhan.py đơn có token chứng nhận: mở đơn sai, đơn giả, biến thể không đốt token (mạng cục bộ)
ch07/gom_tach.py   kiểm gộp bằng hai kịch bản: chi phí tuyến tính, tấn công, ghép hợp đồng (mạng cục bộ)
ch07/vet.py        nhật ký của kịch bản dịch có vết và không có vết (mạng cục bộ)
ch07/lan_theo.py    ngăn xếp Rust của trình biên dịch Aiken (gdb)
ch07/mang_chinh.py  dấu hiệu của các mẫu thiết kế trong 1000 khối mạng chính (đọc qua Koios)
ch07/bai_toan.py    các con số tính tay của chương
ch07/nen.py         phần dùng chung của các chương trình trên
ch08/nguong.py      hàm trúng quyền, phép so ngưỡng bằng số 34 chữ số thập phân
ch08/xau.py         liệt kê phân nhánh nhỏ, kiểm truy hồi, bổ đề rút gọn và slot rào cản
ch08/chot.py        xác suất một khối chưa chốt, đối chiếu bảng của bài báo
ch08/mo_phong.py    tăng trưởng dưới độ trễ, hai nhánh cân bằng, mật độ rào cản
ch08/ba_pool.py     bốc thăm thật của ba pool, khối bị loại (mạng cục bộ)
ch08/rao_can.py     rào cản, khoảng cách tới rào cản, chuỗi riêng, chất lượng chuỗi, tính sống, số xác nhận
ch08/toi_uu.py      đối thủ tối ưu A*, so với công thức truy hồi trên mọi xâu dài tới 8
ch08/tre.py         khối bị loại khi liên kết có trễ (bốn mạng cục bộ chạy cùng lúc)
ch08/tre_mo_hinh.py mô phỏng ba pool với độ trễ trọn slot, để so với tre.py
ch08/doi_chung.py   cắt mạng, so (k, N) = (5, 3), (5, 7), (40, 7); hai_k: genesis Byron và Shelley ghi k khác nhau
ch08/chi_hai_lan.py chi hai lần trên mạng bị cắt, người bán chờ 3 và 6 xác nhận (mạng cục bộ)
ch08/gui_lai.py     lặp thí nghiệm trên ở nhiều mạng, xem giao dịch gửi lại có ở lại trên chuỗi không (mạng cục bộ)
ch08/chia_cat.py    bản thử đầu: hai lần cắt trên cùng một mạng với k = 5 (sách dùng doi_chung.py)
ch08/lan_theo.py    ngăn xếp Haskell của phép bốc thăm (gdb)
ch08/mang_chinh.py  phân bố cổ phần và số khối mỗi epoch của mạng chính (đọc qua Koios)
ch08/bai_toan.py    các con số tính tay của chương
ch08/cay.py, duong_truyen.py  dựng cây khối từ nhật ký nút; bộ chuyển tiếp TCP có trễ
ch09/nonce.py       tính lại năm nonce của giao thức từ header, so với nút (mạng cục bộ)
ch09/boc_tham.py    tính trước lịch tạo khối của epoch sau (mạng cục bộ)
ch09/kiem_dau.py    kiểm header thật, mười tám header giả và lỗi tương ứng
ch09/chung_chi.py   chứng chỉ vận hành hết hạn, sai bộ đếm, chưa tới chu kỳ (mạng cục bộ)
ch09/so_chuoi.py    luật phân xử, ví dụ mất tính bắc cầu, đối chiếu nhật ký chương 8
ch09/hoa.py         nối lại hai đỉnh cùng số khối (sáu mạng cục bộ chạy cùng lúc); hoa_lan2.txt là lần chạy lại
ch09/chon_chuoi.py  mô hình ChainDB thu nhỏ
ch09/lan_theo.py    ngăn xếp Haskell khi kiểm header và tạo khối (gdb)
ch09/mang_chinh.py  khoảng cách khối, bộ đếm chứng chỉ của 10000 khối mạng chính (đọc qua Koios)
ch09/bai_toan.py    các con số tính tay của chương
ch09/nhip.py        các mốc thời gian của một khối trong slot, từ nhật ký mức Debug (mạng cục bộ)
ch09/nghien.py      thử mọi cách giữ khối cuối trước lúc nonce đóng băng và đếm slot trúng (mạng cục bộ)
ch09/bai_toan_nonce.py  số nonce đối thủ chọn được khi giữ khối và khi dùng nhánh riêng
ch09/dau.py         đọc header từ kho của nút, khóa KES
ch10/nut.py          chạy trực tiếp một cardano-node: dừng, mở lại, đổi cấu hình, đổi kỷ nguyên
ch10/dinh_dang.py    giải mã chunk, hai chỉ mục và kho tạm; đối chiếu db-analyser
ch10/chuyen_kho.py   đo việc chép và dọn khối giữa hai kho (khoảng 4 phút)
ch10/phuc_hoi.py     làm hỏng kho theo tám kịch bản và mở lại nút
ch10/anh_chup.py     ảnh chụp trạng thái theo kích thước tập UTXO; thử V2LSM
ch10/hieu.py         hiệu UTXO của từng khối, so hai ảnh chụp; đo bằng db-analyser
ch10/ky_nguyen.py    nâng Babbage sang Conway bằng đề xuất thật, đọc bản tóm tắt lịch sử
ch10/chan_troi.py    mép của tầm dự báo khi pool duy nhất nghỉ
ch10/lan_theo.py     ngăn xếp Haskell khi chép khối và chuyển kỷ nguyên (gdb)
ch10/moc_mainnet.py  sáu mốc kỷ nguyên của mạng chính, đối chiếu Koios
ch10/bai_toan.py     các con số tính tay của chương
ch10/cay.py          số nút mới của cây bền; mô phỏng lượng ghi của cây LSM
ch10/doc_dai.py      nút thứ hai đồng bộ: mỗi dải khối được đọc từ kho nào
ch10/giet.py         32 lần SIGKILL ngẫu nhiên trên tám nút và mở lại
ch10/tat_dinh.py     so ảnh chụp của nút với ảnh db-analyser dựng lại; thời gian mở kho theo số khối
ch10/sau_ky_nguyen.py  một mạng đi qua sáu kỷ nguyên Shelley tới Conway
ch11/giao_thuc.py    ghép kênh, bắt tay và bảng bản tin nút--nút bằng Python thuần
ch11/chuoi.py        máy khách chain-sync và block-fetch; đo gửi dồn
ch11/tre_khoi.py     thời điểm header và thân khối tới máy khách theo độ trễ đường truyền
ch11/sai.py          mười bốn cách vi phạm giao thức và phản ứng của nút
ch11/giao_dich.py    đóng vai bên có giao dịch trong tx-submission
ch11/ngang_hang.py   sáu máy chủ giả làm nút thượng nguồn; thay nút nóng bị mất
ch11/mang_chinh.py   trọng số chọn nút theo stake của mạng chính (Koios)
ch11/lui.py          chỉ thị lùi khi ba pool rẽ nhánh: máy khách hỏi liên tục và máy khách hỏi thưa
ch11/chon_tai.py     nút chọn đường nào để tải thân khối; ước lượng độ trễ từ KeepAlive
ch11/hai_chieu.py    dùng lại một kết nối theo hai chiều, hạn 5 giây khi rỗi, PeerSharing
ch11/lan_mang.py     mô phỏng lan khối trên đồ thị ngẫu nhiên 3000 nút
ch11/lan_theo.py     đường đi của từng bản tin qua các luồng của nút (nhật ký Debug)
ch11/bai_toan.py     các con số tính tay của chương
ch12/thuong.py       công thức thưởng bằng phân số chính xác, làm tròn đúng chỗ như mã Haskell
ch12/mang_thuong.py  tính lại bản cập nhật thưởng của mạng ba nút, bốn pool và so với nút
ch12/vong_doi_pool.py  lỗi của quy tắc DELEG, POOL và phép rút thưởng; pool nghỉ hưu và hoàn cọc
ch12/nhip.py         số tài khoản còn phải tính sau từng khối trong cửa sổ tính thưởng
ch12/can_bang.py     mô phỏng người ủy thác chuyển pool; kiểm chiến lược hoàn hảo bằng số
ch12/mang_chinh.py   tính lại thưởng của một pool, dòng tiền và dự trữ của mạng chính (Koios)
ch12/xep_hang.py     ước lượng hiệu suất để xếp hạng pool: phần tính tay, và so từng bit với nút khi có tham số thư mục
ch12/hoi_nut.py      gửi một câu hỏi LocalStateQuery thẳng tới socket của nút
ch12/don.py          dừng nút giữa cửa sổ tính thưởng, xem khối nào tính nốt
ch12/dao_dong.py     dao động số khối, phí cố định trung bình, lịch sử một pool trên mạng chính (Koios)
ch12/tach_pool.py    cam kết tối thiểu để chiếm nửa số pool, kiểm với bảng của đặc tả
ch12/lan_theo.py     ngăn xếp gdb của phần tính và áp dụng thưởng
ch12/bai_toan.py     các con số tính tay của chương
ch13/chung.py        dựng đề xuất, phiếu, chứng chỉ quản trị và mạng thử của chương
ch13/phe_chuan.py    RATIFY, ENACT và phép cập nhật tập đề xuất viết lại bằng Python
ch13/phan_quyet.py   mười lăm đề xuất qua chín epoch, so kết quả tự tính với nút
ch13/doi_tham_so.py  đổi một tham số qua bỏ phiếu bằng cardano-cli
ch13/loi.py          các lỗi của quy tắc nhận đề xuất, phiếu và chứng chỉ quản trị
ch13/drep_han.py     hạn hoạt động của DRep và bộ đếm epoch ngủ
ch13/hang_rao.py     kịch bản hàng rào bằng Aiken trong hiến pháp của mạng thử
ch13/mang_chinh.py   kết cục các đề xuất và đếm lại phiếu của lần nâng lên giao thức 11 (Koios)
ch13/uy_ban.py       khóa nóng dùng chung, đổi khóa, hết nhiệm kỳ, từ chức; so với nút ở tám epoch
ch13/nguong_luot.py  đề xuất đổi ngưỡng tác dụng ngay trong lượt phê chuẩn
ch13/ngan_kho.py     số dư ngân khố qua từng ranh giới: chi, hoàn cọc, tài khoản đã hủy
ch13/huy_drep.py     đăng ký, bỏ phiếu, hủy và đăng ký lại một DRep
ch13/chuoi_goc.py    bốn chuỗi gốc, ủy ban dựng lại từ genesis, chi ngân khố của mạng chính (Koios)
ch13/lan_theo.py     ngăn xếp gdb của phần nhận phiếu và phê chuẩn
ch13/bai_toan.py     các con số tính tay của chương
ch14/chung.py       mạng Dijkstra, dựng giao dịch con, guard và đọc ngữ cảnh PlutusV4
ch14/long.py        lô có giao dịch con: chuyển token không trả phí, phí theo lô, các lỗi (mạng cục bộ)
ch14/tai_khoan.py   gửi thẳng, rút một phần, khoảng số dư (mạng cục bộ)
ch14/kich_ban.py    kịch bản PlutusV4 trong lô, guard, chế độ cũ (mạng cục bộ)
ch14/chuyen.py      chuyển từ Conway sang Dijkstra bằng đề xuất và phiếu (mạng cục bộ)
ch14/lan_theo.py    ngăn xếp gdb của các quy tắc Dijkstra, ủy ban Leios, trọng số Peras
ch14/peras.py       trọng số chuỗi, luật bỏ phiếu, thời gian nghỉ, xác suất nhánh riêng
ch14/leios.py       khoảng cách chứng nhận, thông lượng trần, ủy ban trên phân bố mạng chính
ch14/mithril.py     hàm bốc thăm, xác suất lập chứng chỉ, chuỗi chứng chỉ thu nhỏ
ch14/hydra.py       đóng, phản đối, phân phát của một kênh ba bên
ch14/bai_toan.py    các con số tính tay của chương
thuvien/plutus.py   mã băm kịch bản, mã toàn vẹn, dựng giao dịch có kịch bản
thuvien/gd.py       dựng, ký giao dịch và tìm phí từ byte CBOR
thuvien/mang.py     mở, dùng và đóng mạng cục bộ từ Python
thuvien/            Ed25519 và ECVRF, KES, CBOR, Bech32 bằng Python thuần
mang/mang.sh        mạng cục bộ ở kỷ nguyên Conway, giao thức 11 (biến KES, TIENHOA, NUT, HESO, K, KBYRON, CONG, THAMSO, CONWAY, DIJKSTRA, NHATKY)
phuluc/chay_lai.py  chạy lại các chương trình trong một bản sao, so kết quả với ket-qua/ (Phụ lục A)
phuluc/tra_haskell.py  chỉ mục định nghĩa và lời nhắc tên của các kho Haskell (Phụ lục C)
phuluc/nhat_ky.py   bật nhật ký Debug cho vài nhánh sự kiện quanh một giao dịch (mạng cục bộ)
phuluc/vet.py       tìm ký hiệu của hàm Haskell và in ngăn xếp ở lần chạy đầu (gdb)
phuluc/sua_luat.py  cùng một giao dịch trên hai mạng chỉ khác maxTxSize (mạng cục bộ)
phuluc/tham_so.py, bang_loi.py  bảng tham số giao thức và bảng mã lỗi (Phụ lục D)
phuluc/tranguoc.py  bảng tra từ tệp mã nguồn về mục của sách (Phụ lục E)
phuluc/bang_lenh.py bảng lệnh và tùy chọn cardano-cli đã dùng (Phụ lục F)
phuluc/kho.py, nguonma.py, kiemtrich.py, kiemalg.py, muiten.py, caugoi.py  công cụ kiểm mã trích của sách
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

Các chương trình mạng của `ch03/`, `ch04/`, `ch05/`, `ch06/`, `ch07/`, `ch08/`, `ch09/`, `ch10/`, `ch11/`, `ch12/`, `ch13/` và `ch14/` tự mở và đóng mạng; tham số là thư mục chưa tồn tại, có đường dẫn ngắn.
`bo_dem.py` cần `aiken` 1.1.24 và chạy `aiken build` trong `ch03/bo-dem/` trước; bản dịch của `ch06/kich-ban/` đã có sẵn trong `plutus.json`. `ch04/sts.py` đọc `ch04/ket-qua/loi.txt` để đối chiếu thứ tự lỗi với nút.
Tham số của `ch06/phien_ban.py` là tiền tố: chương trình tạo ba thư mục có đuôi 9, 10 và 11.
Với `ch07/`, chạy `bien_the.py` và `them.py` (cần `aiken`) trước `chung_nhan.py`, `gom_tach.py`, `vet.py`, `may.py`, `vong_doi.py`, `tan_cong.py`, `datum_hong.py` và `gom_chi_phi.py`; `ky-quy/plutus.json` đã có sẵn.
`ch05/hop_chuan.py` cần kho `plutus` tải về theo `VERSIONS.md`, đường dẫn đặt ở biến `KHO_PLUTUS`; `ch05/chi_phi.py` cần `aiken`.

Trong `ch08/`, `nguong.py` đọc `du-lieu/mang_chinh.json` do `mang_chinh.py` tải; `lan_theo.py` cần `gdb` có Python.
Trong `ch09/`, `nghien_lan2.txt`, `nhip_lan2.txt` và `chung_chi_lan2.txt` là kết quả lần chạy lại của `nghien.py`, `nhip.py` và `chung_chi.py` (tệp cuối có thêm phần trích nhật ký các lần ngắt, nối và đổi nhánh); với `nhip.py`, nếu số khối có header ở nút nhận nhỏ hơn nhiều so với số khối đã tạo thì hai nút đã tách nhau lúc khởi động (nhật ký có `NoMoreIntersection`), cần chạy lại; `nonce.py` mở mạng khác (thư mục thêm đuôi -1, -2...) khi chuỗi ngừng; `kiem_dau.py` đọc dữ liệu và thư mục mạng do `boc_tham.py` để lại; `lan_theo.py` cần `gdb` có Python.
Trong `ch10/`, tham số của `anh_chup.py`, `chan_troi.py`, `doc_dai.py` và `giet.py` là tiền tố thư mục; `tat_dinh.py` cần thêm `db-synthesizer`; `dinh_dang.py` và `hieu.py` cần `db-analyser`; `lan_theo.py` cần `gdb` có Python.
Trong `ch11/`, `sai.py` nhận thêm tham số `lau`, `ngang_hang.py` nhận thêm tham số `xacdinh`; `mang_chinh.py`, `lan_mang.py` và `bai_toan.py` không cần nút.
Trong `ch12/`, `chung.py` đặt tham số giao thức của mạng thử qua biến `THAMSO`; `lan_theo.py` cần `gdb` có Python; `can_bang.py`, `mang_chinh.py`, `dao_dong.py`, `tach_pool.py` và `bai_toan.py` không cần nút; `xep_hang.py` không có tham số chỉ chạy phần tính tay; tham số của `don.py` là tiền tố của hai thư mục mạng; `xep_hang_tach.txt` là kết quả hai lần chạy khác của `xep_hang.py`, khi các nút tách chuỗi sớm.
Trong `ch13/`, `chung.py` đặt genesis Conway của mạng thử qua biến `CONWAY`; `hang_rao.py` dùng `hang-rao/plutus.json` đã có sẵn; `lan_theo.py` cần `gdb` có Python; `mang_chinh.py`, `chuoi_goc.py` và `bai_toan.py` không cần nút.
Trong `ch14/`, `chung.py` chọn kỷ nguyên của mạng thử qua biến `DIJKSTRA`; `lan_theo.py` cần `gdb` có Python; `peras.py`, `leios.py`, `mithril.py` và `hydra.py` không cần nút; `leios.py` đọc `ch08/du-lieu/mang_chinh.json`.

Chạy lại toàn bộ ví dụ (khoảng 14 phút với 14 chương song song trên máy 96 lõi), hoặc một phần:

```bash
SONG=14 python3 phuluc/chay_lai.py /tmp/cl1        # mọi nhóm: tinh, koios, mang, gdb
python3 phuluc/chay_lai.py /tmp/cl2 tinh ch02     # chọn nhóm và chương
```

Ba script `nhat_ky.py`, `vet.py`, `sua_luat.py` chỉ cần kho này và cardano-node; `vet.py` cần thêm `gdb` có Python và `nm`.
Các script còn lại trong `phuluc/` chạy từ thư mục gốc của sách, với các kho mã tải về theo
`VERSIONS.md`; `tra_haskell.py` cần gói `tree-sitter` và `tree-sitter-haskell`.

## Giấy phép

MIT, xem `LICENSE`.
