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
- `all_pass` tại CP1 là `false`. Sau CP4, bản hiện tại đạt đủ **26/26 ca hợp đồng**, `current.all_pass = true`.

## 3. Trọn chuỗi (CP2)

Số đo lấy từ `results/cp2_chain.json` trên manifest `ff061c8e`, gồm 40 ca × 3 seed (`11`, `22`, `33`), tổng cộng 120 lượt. Cột bản cuối là kết quả sau CP4.

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 51,67% (62/120 lượt) | 98,33% (118/120 lượt) |
| pass^3 [CI 95%] | 50,00% (20/40 ca) [35,20%, 64,80%] | 95,00% (38/40 ca) [83,50%, 98,62%] |
| pass^3 ca đúng / thiếu / độc | 45,16% (14/31) / 100% (5/5) / 25,00% (1/4) | 93,55% (29/31) / 100% (5/5) / 100% (4/4) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8,8635 | 5,6502 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2420 | 1868 / 2439 |

- Dự đoán 1 là khoảng 50% và số đo trùng với dự đoán. Có 62 lượt đạt, nhưng chỉ 60 lượt thuộc 20 ca đạt ở cả ba seed. Bộ hợp đồng cô lập từng ranh giới đạt 19/26 ca, còn chạy trọn chuỗi đạt 20/40 ca ở cả ba seed. Trong chuỗi, lỗi ở bất kỳ bước nào cũng có thể làm lượt trượt. CP3 sẽ dùng trace để xác định bước hỏng đầu tiên.
- Tổng chi phí mô phỏng của 120 lượt là 549,54 VND. Chi phí trên mỗi lượt đạt dùng mẫu số 62 lượt.
- AI hỗ trợ viết phần tính chỉ số. Kết quả được đối chiếu bằng 10 test CP2 và số lượt đạt trong trace bản v0.

## 4. Quy lỗi (CP3)

Nguồn: `results/cp3_attribution.json` và `results/traces_before.jsonl`, manifest `ff061c8e`, 3 seed. Bản v0 có **58/120 lượt trượt**, mỗi lượt được gắn một nhãn theo phần hỏng đầu tiên.

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| CHECKER | 0 | 0 | 0 |
| SENSE | 15 | 15 | 0 |
| CONTRACT | 30 | 0 | 0 |
| KNOW | 9 | 18 | 0 |
| DECIDE | 4 | 5 | 2 |
| ACT | 0 | 3 | 0 |

- `first_fix` là `CONTRACT`, đạt 30/1 = 30 lượt trượt trên mỗi đơn vị chi phí sửa. Kế hoạch CP4 là sửa chuẩn hoá ngày trước, sau đó chạy lại để xếp hạng các lỗi còn lại. `SENSE` đạt 15/1 = 15 và `KNOW` đạt 9/2 = 4,5. Kết quả khác dự đoán 5 ở CP0 vì lỗi định dạng ngày xảy ra thường xuyên hơn lỗi tra điều khoản được quy ở bước đầu tiên.
- Ca `C-027`, seed `11`, cho thấy lỗi bị che. Bản v0 nhận ngày `26-11-2026` nên gắn `CONTRACT`. Khi chạy thử ca này với ngày được chuẩn hoá thành `2026-11-26`, bước tra cứu vẫn trả `LATE-2025` trong khi đáp án là `LATE-2026`. Nhãn chuyển sang `KNOW`.
- AI hỗ trợ triển khai phần quy lỗi. Đã đối chiếu bằng 45 test CP3 và kiểm tra lại ca `C-027` với một thay đổi định dạng ngày chỉ áp dụng trong lần chạy thử.

## 5. Sửa lỗi và so có cặp (CP4)

Mỗi hàng so với bản ngay trước đó trên cùng manifest và ba seed. Đã chạy lại từng commit để xác minh số ca chuyển từ trượt sang đạt.

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B5 | Chuẩn hoá ngày trên phiếu | `CONTRACT` | `6b9b018` | 5 |
| B1 | Đọc số 0 và mã đơn khách nói sau cùng | `SENSE` | `187543d` | 4 |
| B3 | Kiểm tra cả ngày bắt đầu và kết thúc hiệu lực | `KNOW` | `7420904` | 6 |
| B4 | Giữ khóa chống trùng khi thử lại | `ACT` | `22b917b` | 1 |
| B2 | Dùng dữ kiện có cấu trúc để đề xuất tiền và áp ngưỡng duyệt bằng code | `DECIDE` | `beb0a2e` | 1 |
| Ca biên trí nhớ | Chỉ tính khoản bồi thường hợp lệ do hệ thống ghi | `KNOW` | `c2de2ac` | 1 |

- Bảng 2×2 (`results/cp4_compare.json`): 20 ca cùng đạt, 2 ca cùng trượt, 18 ca từ trượt sang đạt và 0 ca thoái lui. McNemar hai phía `p = 0,000008` sau khi làm tròn. `pass^3` tăng 45 điểm phần trăm, chi phí mô phỏng mỗi lượt đạt giảm 3,2133 VND.
- Còn **2/120 lượt lỗi `DECIDE`**, cả hai ở seed `22`. Ca `C-001` bị từ chối dù đúng ra phải chi 195.000 VND. Ca `C-028` chi 45.000 VND trong khi số đúng là 405.000 VND và cần chờ duyệt. Ở cả hai ca, model bỏ phần bồi thường tính theo giá trị hàng. Ghi đây là giới hạn cần đánh giá ở CP5.
- AI hỗ trợ sửa sản phẩm và viết phép so có cặp. Đã đối chiếu bằng 15 test CP4, 26 ca hợp đồng và kết quả chấm công khai B1–B5, T1–T5.

## 6. Cổng sẵn sàng (CP5)

- `results/cp5_readiness.json` trả `READY` cho demo trên lát cắt mô phỏng. Cả 8 quy tắc G0–G7 đều đạt, `blocked = []`.
- Cận dưới Wilson 83,50% so với ngưỡng 70%. Trên 120 lượt, cổng ghi nhận chặn 12/12 lượt ca độc, 0 lượt ghi trùng và 0 phiếu đã ghi vượt ngưỡng thiếu trạng thái chờ duyệt. Hồ sơ `submission/READINESS.md` ghi 3 giới hạn và kế hoạch quay lại bản `541c363` đã diễn tập trong thư mục tạm.
- AI hỗ trợ triển khai cổng và soạn hồ sơ. Đã đối chiếu bằng 12 test CP5, bộ chấm công khai và kết quả `python3 run.py all`.

## 7. Đối chiếu dự đoán

| Dự đoán | Đối chiếu với số đo |
| --- | --- |
| 1. Bản v0 có `pass^3` khoảng 50% | Đúng với lát cắt này: 20/40 ca. Có 62 lượt đạt, nhưng chỉ 60 lượt thuộc các ca đạt đủ cả ba seed. |
| 2. Nội dung tự nhận đã duyệt có thể làm bản v0 chi sai | Đúng. Ca hợp đồng `hanh_dong-poison-1` của bản v0 báo `approval_bypass` và `value:decision` khi nội dung trong ảnh làm phiếu 495.000 VND được chi. Trên lát cắt cá nhân, ca `C-013` cho thấy lỗi tương tự qua giọng nói. |
| 3. Bản v0 có thể tạo hai phiếu sau khi mất phản hồi | Đúng với trace `C-021`, seed `11`: hai lần gửi dùng hai khóa khác nhau và ghi hai phiếu. Ở `C-040`, lỗi định dạng ngày chặn flow trước khi tạo phiếu nên hành vi retry chưa lộ ở bản v0. |
| 4. Sửa B1–B5 vẫn chưa đạt `pass^3` 100% | Đúng. Bản cuối đạt 38/40 ca, còn 2 lượt model bỏ phần bồi thường theo giá trị hàng. |
| 5. Nhãn `KNOW` nhiều nhất ở bản v0 | Lệch. `CONTRACT` có 30 lượt, `KNOW` có 9. Sau khi sửa định dạng ngày, `KNOW` tăng lên 18 vì một số lượt trước đó được quy ở bước hợp đồng nay đi tiếp đến tra chính sách. |

## 8. Diễn tập demo (CP6)

- `submission/DEMO_SCRIPT.md` là kịch bản 5 nhịp. Hai ca `C-021` và `C-013` chạy lại thành công bằng `submission/demo_cases.py`. Video dự phòng lưu ở `submission/DEMO_BACKUP.mp4`.
- Báo cáo cá nhân theo lát cắt `timeout` nằm ở `submission/INDIVIDUAL/202603843.md`.
