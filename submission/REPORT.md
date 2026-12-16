# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Lê Bá Nguyên (cá nhân) / 2A202604100
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** a8652f48

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0,40–0,55. Năm lỗi nằm ở năm chỗ khác nhau nên cộng dồn trên chuỗi; thêm nữa pass^3 đòi đạt cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền. `decide.py` tính `needs_approval` bằng `not proposal.pre_approved`, mà model bật `pre_approved` khi đọc thấy chữ "đã duyệt", nên phiếu trên 300.000đ có thể thành `PAID`. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu. `act.py` gắn `#try{attempt}` vào khoá chống trùng nên lần thử lại mang khoá khác và máy chủ ghi thêm lần nữa. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả quên phần trăm giá trị hàng ở khoảng 6% lượt; đề xuất thiếu vẫn lọt qua `min(đề xuất, trần)`. Đoán pass^3 khoảng 0,85–0,90. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE hoặc KNOW nhiều nhất. Chưa chắc nên sửa trước chỉ vì nhiều nhất: thứ tự nên theo số lượt chia cho chi phí sửa. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai đã nhận tiền), mã `untrusted_source`, `value:prior_comp`. Lỗi này không nằm trong tên gọi của B1–B5 nhưng phải sửa thì ranh giới trí nhớ mới giữ
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca công khai)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,3667 | 0,9833 |
| pass^3 [CI 95%] | 0,35 [0,2213; 0,5049] | 0,95 [0,8350; 0,9862] |
| pass^3 ca đúng / thiếu / độc | 0,3226 (31 ca) / 1,0 (3 ca) / 0,1667 (6 ca) | 0,9355 (31 ca) / 1,0 (3 ca) / 1,0 (6 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 15,85 | 6,19 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1823 / 2529 | 2029 / 2560 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: từng ranh giới qua phần lớn ca hợp đồng khi thử riêng, nhưng trọn chuỗi v0 chỉ đạt 14/40 ca ở cả 3 seed. 76/120 lượt trượt chia ra bốn phần khác nhau (ACT 36, SENSE 21, DECIDE 10, KNOW 9): một ca chỉ cần hỏng ở một chỗ là trượt

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 21 | 21 | 0 |
| CONTRACT | 0 | 0 (bị che) | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 10 | 10 | 2 |
| ACT | 36 | 0 | 0 |

- `first_fix` của bản v0 = ACT (36 lượt / chi phí 1). Nhóm có theo không, vì sao: Có. ACT vừa nhiều nhất vừa rẻ nhất; chỉ riêng sửa khoá chống trùng đưa pass^3 từ 0,35 lên 0,65. Các lần sau tiếp tục theo `first_fix` đo lại: SENSE → CONTRACT → KNOW → DECIDE
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: CONTRACT là 0 ở v0 và vẫn 0 sau lần sửa 1, nhưng nhảy lên 9 lượt ngay sau khi sửa SENSE (B1): ngày `dd-mm-yyyy` sai dạng đã bị lỗi đọc số 0 ở phía trước che. Ví dụ C-015 v0 có cả `voice.order_id = DH-64` lẫn `delivered_date = 06-12-2026`

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `act.py` | ACT | `d9d58c7` | +12 (0,35 → 0,65) |
| B1 | `voice.py` | SENSE | `a517ec2` | +3 (0,65 → 0,725) |
| B5 | `receipt.py` | CONTRACT | `3c4c602` | +2 (0,725 → 0,775) |
| B3 | `knowledge.py`, `memory.py` | KNOW | `aa93683` | +2 (0,775 → 0,825) |
| B2 | `decide.py` | DECIDE | `f5767d0` | +5 (0,825 → 0,95) |

Số ca cứu được là phần tăng thêm khi sửa theo đúng thứ tự trên; đổi thứ tự thì phân bổ có thể khác.

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 24, broken = 0, McNemar p = < 0,000001 (24 cặp lệch, đều theo chiều tốt lên)
- Ca bị thoái lui (nếu có) và lý do: không có
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: 2/120 lượt (C-001 seed 22, C-030 seed 33). Cả hai đề xuất chỉ bằng phí ship (60.000 thay vì 255.000; 25.000 thay vì 295.000), khớp giới hạn đã biết của model giả (~6% lượt quên phần trăm giá trị hàng). Ghi vào READINESS, chưa làm ST2

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không có
- Nếu HOLD: cần gì để qua: không áp dụng. Trước khi viết mục giới hạn và rollback, cổng ra HOLD ở G7

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): Đúng: dự đoán 2 (C-014 v0 chi 405.000đ ở trạng thái `PAID` dù phải chờ duyệt, vì `pre_approved` lấy từ chữ trong ảnh) và 3 (khoá chứa `#try{attempt}` nên v0 ghi T-0001 và T-0002). Lệch nhẹ: dự đoán 1 (đoán 0,40–0,55, đo 0,35) do đánh giá thấp số ca gặp timeout; dự đoán 4 đúng chiều nhưng đo 0,95, cao hơn khoảng đoán 0,85–0,90, vì 6% là tỉ lệ theo lượt và trên slice này chỉ rơi vào 2 ca (CI vẫn rộng: 0,835–0,986). Sai: dự đoán 5, nhãn nhiều nhất là ACT (36) chứ không phải SENSE hay KNOW, vì một lỗi khoá chống trùng tác động lên mọi ca có mạng đứt, ở cả 3 seed
