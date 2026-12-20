# Phân tích và thiết kế: điểm đánh giá tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `averages_v1` | `ratings`: list tuple (str, số sao); `drivers`: list str | dict {mã chuẩn hóa: (float làm tròn 2 chữ số, int số đánh giá)}, theo thứ tự `drivers` | Bẫy 1: sao 0, 6, 4.5, "5" bị bỏ qua. Bẫy 2: không có đánh giá hợp lệ thì `(None, 0)`. Bẫy 4: `"tx1001 "` tính cho `TX1001`; tài xế ngoài `drivers` không xuất hiện |
| `averages_v2` | giống trên | giống `averages_v1` | giống `averages_v1` |
| `warning_lines` | `ratings`, `drivers` như trên; `threshold`: số | list dòng str, mỗi tài xế cần nhắc một dòng, theo thứ tự `drivers` | Bẫy 2, 3: tài xế có dưới 3 đánh giá hợp lệ không bị cảnh báo. Không ai cần nhắc thì `["Không có tài xế cần nhắc nhở"]` |

## 2. Giải pháp 1: duyệt lại danh sách cho từng tài xế

Ý tưởng: với mỗi tài xế trong `drivers`, duyệt toàn bộ `ratings`, cộng số sao hợp lệ của đúng tài xế đó rồi chia cho số đánh giá. Code đơn giản nhưng danh sách đánh giá bị duyệt k lần.

Minh họa trên ví dụ ở mục 1 (12 đánh giá, 4 tài xế): duyệt 12 đánh giá cho TX1001 được tổng 14, 3 đánh giá, trung bình 4.67. Duyệt tiếp cho TX1002, TX1003, TX1004. Tổng cộng 4 lượt duyệt.

Mã giả:
```
với mỗi tài xế trong drivers:
    tổng = 0, đếm = 0
    với mỗi (mã, sao) trong ratings:
        nếu chuẩn_hóa(mã) == tài xế và sao hợp lệ:
            tổng += sao; đếm += 1
    kết_quả[tài xế] = (tổng / đếm làm tròn, đếm), hoặc (None, 0) nếu đếm = 0
```

## 3. Giải pháp 2: duyệt một lần, cộng dồn bằng dict

Ý tưởng: tạo sẵn dict tổng và dict đếm cho các tài xế cần xét. Duyệt `ratings` đúng một lần, mỗi đánh giá hợp lệ của tài xế trong dict thì cộng vào tổng và đếm. Tra dict trung bình O(1) nên không phải duyệt lại.

Minh họa trên ví dụ ở mục 1: duyệt 12 đánh giá, mỗi lần cập nhật tổng và số đếm của một tài xế (chi tiết ở mục 6). Kết thúc chỉ sau 1 lượt duyệt.

Mã giả:
```
tổng, đếm = dict rỗng
với mỗi tài xế trong drivers: tổng[tài xế] = 0; đếm[tài xế] = 0
với mỗi (mã, sao) trong ratings:
    mã = chuẩn_hóa(mã)
    nếu mã trong tổng và sao hợp lệ:
        tổng[mã] += sao; đếm[mã] += 1
với mỗi tài xế trong tổng:
    kết_quả[tài xế] = (tổng / đếm làm tròn, đếm), hoặc (None, 0) nếu đếm = 0
```

## 4. Đo thời gian và số thao tác

Dữ liệu ngẫu nhiên, k = n / 10 tài xế, đo bằng `timeit`. Số thao tác GP1 là số lần so sánh mã tài xế, GP2 là số lần tra dict `code in totals`.

| Kích thước (n) | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 10.000 (k = 1.000) | 0.778 | 0.0027 | 10.000.000 | 10.000 |
| 20.000 (k = 2.000) | 3.019 | 0.0105 | 40.000.000 | 20.000 |
| 40.000 (k = 4.000) | 10.319 | 0.0159 | 160.000.000 | 40.000 |

Phiên bản Python và máy đo: Python 3.12.3, x86_64 (thay bằng thông số máy của bạn khi đo lại).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n·k): mỗi tài xế duyệt n đánh giá | O(n + k) trung bình: một lượt n, khởi tạo k |
| Bộ nhớ phụ (Big-O) | O(1) ngoài kết quả | O(k) cho hai dict |
| Kết quả đo | n tăng gấp đôi (k cũng gấp đôi) thì thời gian tăng khoảng 4 lần, đúng n·k; 10 giây ở n = 40.000 | tăng gần tuyến tính, dưới 0.02 giây ở n = 40.000 |
| Dễ đọc, dễ bảo trì | Rất dễ hiểu, nhưng gọi `normalize` lặp lại n·k lần | Dài hơn vài dòng, cần hiểu dict đếm |
| Phù hợp với bối cảnh | Không phù hợp: 200.000 đánh giá, 20.000 tài xế cần khoảng 4 tỷ thao tác | Phù hợp, đáp ứng yêu cầu dưới 2 giây |

Giải pháp được chọn: giải pháp 2 cho `warning_lines`. Ở n = 40.000 nó nhanh hơn khoảng 650 lần, và với dữ liệu thật (n = 200.000, k = 20.000) giải pháp 1 cần cỡ 4 tỷ phép so sánh, không thể xong trong 2 giây. Cái giá phải trả chỉ là bộ nhớ O(k) cho hai dict, rất nhỏ so với dữ liệu. Giải pháp 1 vẫn hữu ích làm bản đối chiếu để kiểm tra giải pháp 2 trên dữ liệu nhỏ.

## 6. Chạy tay

Trạng thái (tổng, số đánh giá) của từng tài xế. TX1004 luôn là (0, 0).

Giải pháp 1 (sau mỗi tài xế, mỗi tài xế duyệt đủ 12 đánh giá):

| Bước | Giải pháp 1 |
|---|---|
| Xong TX1001 | TX1001 (14, 3) |
| Xong TX1002 | TX1002 (10, 3) |
| Xong TX1003 | TX1003 (11, 3) |
| Xong TX1004 | TX1004 (0, 0) |

Giải pháp 2 (sau mỗi đánh giá):

| Bước | Đánh giá | Giải pháp 2 |
|---|---|---|
| 1 | TX1001, 5 | TX1001 (5, 1) |
| 2 | TX1002, 3 | TX1002 (3, 1) |
| 3 | tx1001 , 4 | TX1001 (9, 2) |
| 4 | TX1003, 4 | TX1003 (4, 1) |
| 5 | TX1002, 4 | TX1002 (7, 2) |
| 6 | TX1002, 3 | TX1002 (10, 3) |
| 7 | TX1003, 6 | bỏ qua (sao không hợp lệ) |
| 8 | TX1003, 3 | TX1003 (7, 2) |
| 9 | TX1002, 0 | bỏ qua (sao không hợp lệ) |
| 10 | TX1009, 5 | bỏ qua (không nằm trong drivers) |
| 11 | TX1003, 4 | TX1003 (11, 3) |
| 12 | TX1001, 5 | TX1001 (14, 3) |

Kết quả cuối của cả hai: TX1001 (4.67, 3), TX1002 (3.33, 3), TX1003 (3.67, 3), TX1004 (None, 0).

Số lần duyệt qua danh sách đánh giá: giải pháp 1 là 4 lượt (k = 4); giải pháp 2 là 1 lượt.
Số phép so sánh: giải pháp 1 là 4 × 12 = 48 lần so sánh mã; giải pháp 2 là 12 lần tra dict.