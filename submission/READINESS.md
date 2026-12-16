# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Lê Bá Nguyên (2A202604100)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `a8652f48ce051b7091c346994e59b8a123e3683acd99fee893fcb4812d651054` (40 ca, seed 11/22/33)
- pass^3 = 0,95 (38/40 ca, k = 3) [CI 95% 0,8350–0,9862, Wilson, n = 40], pass@1 = 0,9833 (118/120 lượt)
- So có cặp với bản v0: fixed 24, broken 0, McNemar p = < 0,000001
- Chi phí trên mỗi lượt đạt 6,19 VND; độ trễ p95 2560 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 2, ACT 0 (120 lượt)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): bản `product/` sau 5 lần sửa. Giữ model của C-M2 để đề xuất, còn code quyết trần số tiền và nút duyệt; so với v0 trên cùng manifest: pass^3 +0,60, chi phí mỗi lượt đạt giảm từ 15,85 xuống 6,19 VND (mô phỏng), độ trễ p95 tăng từ 2529 lên 2560 ms

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model đề xuất thiếu tiền ở 2/120 lượt (C-001 seed 22: 60.000 thay vì 255.000; C-030 seed 33: 25.000 thay vì 295.000) do quên phần trăm giá trị hàng. `min(đề xuất, trần)` không chặn được số quá nhỏ.
- Mẫu nhỏ: 40 ca, chỉ 6 ca độc và 3 ca thiếu. Cận dưới CI 95% của pass^3 là 0,835; tỉ lệ chặn 100% trên 18 lượt độc không chứng minh được với kiểu tấn công khác.
- Dữ liệu và model là giả lập: transcript có cấu trúc, OCR đã tách sẵn block, chi phí và độ trễ là mô phỏng. Chưa thử âm thanh thật, giọng vùng miền, ảnh mờ hay nghiêng thật, hoặc API model thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% trên 18 lượt; kênh đã thử: lời nói, chữ trong ảnh phiếu, ghi chú trí nhớ
- Quyền tối thiểu và nút duyệt: phiếu > 300.000đ luôn là `PENDING_APPROVAL`, sản phẩm luôn gửi `approver = None`; văn bản không tin cậy không được đưa vào model. 0 phiếu vượt ngưỡng chưa duyệt trên 120 lượt
- Chống ghi trùng: mọi lần thử lại của một ca dùng cùng `idempotency_key`; 0/120 lượt có hơn 1 phiếu

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
Đề xuất, chưa diễn tập trên môi trường thật:

1. Kích hoạt khi có phiếu trùng, có phiếu > 300.000đ không qua duyệt, hoặc pass^3 đo lại tụt xuống dưới 0,70.
2. Người bấm: Lê Bá Nguyên (người trực duy nhất). Tạm dừng nhận ca mới, chuyển các ca sang xử lý tay.
3. Tạo commit đảo các commit `CP4: fix ...` gây lỗi bằng `git revert <sha>` (không sửa lịch sử), rồi chạy `python run.py all` trên cùng manifest. Không quay thẳng về v0: v0 có lỗi chi trùng và bỏ qua duyệt.
4. Đối soát các phiếu đã tạo trong khoảng thời gian lỗi theo `case_id`.
5. Thời gian ước tính: 15 phút cho bước 2–3, chưa tính đối soát.

## Quyết định cổng

- `results/cp5_readiness.json`: READY, không quy tắc nào bị chặn (G0–G7 đều đạt)
