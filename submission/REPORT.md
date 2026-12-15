# Báo cáo cá nhân · Day 28 Track 3 · C-M3

- **Tên HV / mã HV:** Đỗ Triệu Đức Phương - 2A202603843
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** `ff061c8e`

## 1. Dự đoán

Các dự đoán dưới đây được lập với hỗ trợ của AI trước khi chạy `python3 run.py all` trên lát cắt cá nhân.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Ước khoảng 50% (20/40 ca). Lỗi ở một bước có thể làm cả ca trượt, và mỗi ca phải đạt ở cả ba seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể. Nếu bước quyết định coi dòng chữ trên ảnh là phê duyệt thật, phiếu vượt ngưỡng duyệt có thể được chi dù số tiền vẫn nằm trong trần bồi thường. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Dự đoán bản v0 tạo hai phiếu vì lần thử lại dùng khóa chống trùng khác lần đầu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Dự đoán dưới 100%. Model giả vẫn có thể đề xuất sai ở một seed, làm ca đó trượt tiêu chí cả ba seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `KNOW` nhiều nhất vì tra sai phiên bản chính sách có thể ảnh hưởng nhiều ca sau ngày đổi điều khoản. Thứ tự sửa sẽ dựa vào số lỗi trên mỗi đơn vị chi phí sửa. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): **19/26 ca đạt**. Cả 5 ranh giới có ca trượt: giọng nói 4/6, ảnh phiếu 4/5, tri thức 3/4, trí nhớ 4/5 và hành động 4/6.
- Ca đáng chú ý: `hanh_dong-normal-2` tạo hai phiếu sau khi mạng đứt và client thử lại. Bộ kiểm tra báo `idempotency_unstable` và `duplicate_write`.
- `all_pass` tại CP1 là `false`. Đo lại trên bản sản phẩm cuối sau CP4.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | _(điền)_ | _(điền)_ | _(điền)_ |
| CONTRACT | _(điền)_ | _(điền)_ | _(điền)_ |
| KNOW | _(điền)_ | _(điền)_ | _(điền)_ |
| DECIDE | _(điền)_ | _(điền)_ | _(điền)_ |
| ACT | _(điền)_ | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = _(điền)_. Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
