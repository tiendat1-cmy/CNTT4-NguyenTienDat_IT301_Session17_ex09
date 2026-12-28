# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

Trước mọi kiểm tra và tra cứu, `code` được đưa qua `normalize`. Thông báo luôn in mã đã chuẩn hoá.

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, rating)` | `code: str`, `rating: float` (hoặc `int`) | `str`: `Đã thêm SL101: 4.6 sao` | Kiểm tra theo thứ tự mã → điểm → trùng: `Mã không hợp lệ: SL1A4`; `Điểm không hợp lệ: 5.3`; `Shop đã có: SL101`. Bảng không đổi. |
| `update(code, rating)` | `code: str`, `rating: float` (hoặc `int`) | `str`: `Đã cập nhật SL105: 3.8 -> 4.95 sao` | Kiểm tra điểm trước, rồi mới tra shop: `Điểm không hợp lệ: 7`; `Không có shop SL999`. Bảng không đổi. |
| `top(k)` | `k: int` | `list[str]`: `["1. SL102 4.9 sao", ...]` | `k <= 0` → `[]`; `k` lớn hơn số shop → cả bảng. |
| `rank_of(code)` | `code: str` | `str`: `SL103 đứng thứ 2/4` | `Không có shop SL777` (gồm cả mã sai dạng). |

Đối chiếu 5 bẫy:

| Bẫy | Kết quả cần có |
|---|---|
| 1. Mã viết khác kiểu | `" sl103 "` và `"SL103"` là một shop. `SL10`, `SL1A4`, `SL1001` bị từ chối. |
| 2. Cùng điểm | Mã nhỏ hơn (so sánh chuỗi) đứng trước, không phụ thuộc thứ tự thêm. |
| 3. Điểm ngoài khoảng | `rating < 0` hoặc `rating > 5` bị từ chối ở cả `add` và `update`. |
| 4. Đổi điểm làm đổi hạng | Shop nằm đúng hạng mới, chỉ xuất hiện một lần, số shop không đổi. |
| 5. Dữ liệu lớn | 1.000 shop, 2.000 lần cập nhật xong trong 3 giây, bảng đúng thứ tự. |

## 2. Thiết kế dữ liệu và hàm so sánh

Lưu hai cấu trúc và luôn cập nhật cả hai cùng lúc:

| Thuộc tính | Kiểu | Vai trò |
|---|---|---|
| `_board` | `list[tuple[str, float]]`, mỗi phần tử là `(code, rating)` | Bảng luôn ở trạng thái đã xếp; `top` chỉ cần cắt phần đầu. |
| `_ratings` | `dict[str, float]`, `code -> rating` | Kiểm tra "shop đã có" và lấy điểm cũ trong O(1) trung bình. |

Bất biến: mỗi mã trong `_ratings` xuất hiện đúng một lần trong `_board`, với cùng điểm.

**Hàm so sánh bằng lời.** Cặp `a` đứng trước cặp `b` khi điểm của `a` cao hơn. Nếu hai điểm bằng nhau thì `a` đứng trước khi mã của `a` nhỏ hơn mã của `b`.

**Mã giả:**

```
HÀM dung_truoc(a, b):
    NẾU a.diem != b.diem:
        TRẢ VỀ a.diem > b.diem
    TRẢ VỀ a.ma < b.ma
```

## 3. Giải thuật update từng bước và lưu đồ

- **B1.** Chuẩn hoá mã.
- **B2.** Nếu điểm nằm ngoài [0, 5] thì trả về `Điểm không hợp lệ` và dừng.
- **B3.** Nếu mã không có trong `_ratings` thì trả về `Không có shop` và dừng.
- **B4.** Ghi nhớ điểm cũ.
- **B5.** Tìm vị trí của shop trong `_board`, dời các phần tử phía sau lên một ô, rồi bỏ ô cuối.
- **B6.** Thêm một ô ở cuối bảng.
- **B7.** Đi từ cuối lên: chừng nào shop mới còn đứng trước phần tử ngay trên, dời phần tử đó xuống một ô.
- **B8.** Đặt shop mới vào ô trống, ghi điểm mới vào `_ratings`, trả về thông báo.

```mermaid
flowchart TD
    A([update code, rating]) --> B[code = normalize code]
    B --> C{0 <= rating <= 5?}
    C -- Không --> C1([Điểm không hợp lệ])
    C -- Có --> D{code có trong _ratings?}
    D -- Không --> D1([Không có shop])
    D -- Có --> E[old = điểm cũ]
    E --> F[Bỏ shop khỏi _board, dồn phần tử lên]
    F --> G[Thêm ô trống cuối bảng, i = ô cuối]
    G --> H{i > 0 và shop mới đứng trước ô i-1?}
    H -- Có --> I[Dời ô i-1 xuống ô i, i = i - 1]
    I --> H
    H -- Không --> J[Đặt shop mới vào ô i, cập nhật _ratings]
    J --> K([Đã cập nhật code: old -> rating sao])
```

**Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?**

- Nếu không bỏ, bản ghi điểm cũ vẫn còn và shop hiện **hai lần**. Số shop tăng sai, các shop phía dưới bị đẩy tụt hạng.
- Lượt chèn của Insertion sort giả định phần bảng đang xét đã xếp đúng và **chưa chứa** phần tử cần chèn. Bỏ bản cũ trước thì giả định này đúng cho cả trường hợp điểm tăng lẫn điểm giảm.

## 4. Chạy tay bảy lệnh add

Đề chỉ cho thông báo đầu ra, không cho đầu vào của các lệnh lỗi. Các đầu vào đánh dấu (*) là giả định khớp với thông báo; hãy đối chiếu với đoạn chạy thử trong tệp của bạn.

| # | Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|---|
| 1 | `add("SL101", 4.6)` | Đã thêm SL101: 4.6 sao | SL101 (4.6) |
| 2 | `add("SL102", 4.9)` | Đã thêm SL102: 4.9 sao | SL102 (4.9), SL101 (4.6) |
| 3 | `add(" sl103 ", 4.6)` (*) | Đã thêm SL103: 4.6 sao | SL102 (4.9), SL101 (4.6), SL103 (4.6) |
| 4 | `add("SL1A4", 4.0)` (*) | Mã không hợp lệ: SL1A4 | Không đổi |
| 5 | `add("SL104", 5.3)` (*) | Điểm không hợp lệ: 5.3 | Không đổi |
| 6 | `add("SL101", 4.0)` (*) | Shop đã có: SL101 | Không đổi |
| 7 | `add("SL105", 3.8)` | Đã thêm SL105: 3.8 sao | SL102 (4.9), SL101 (4.6), SL103 (4.6), SL105 (3.8) |

## 5. Bộ dữ liệu thử

**Bảng gốc** = SL102 (4.9), SL101 (4.6), SL103 (4.6), SL105 (3.8).

Cột "Kết quả chạy thật" lấy từ một **bản cài đặt tạm** viết theo đề (với `normalize` và `is_valid_code` tự dựng lại), chưa phải `xep_hang_shop.py` của bài. Cần chạy lại trên bài làm trước khi nộp.

| # | Bẫy | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật (bản tạm) |
|---|---|---|---|---|
| 1 | 1 | Bảng gốc; `add(" sl103 ", 4.0)`, `rank_of(" sl103 ")` | `Shop đã có: SL103`; `SL103 đứng thứ 3/4` | Đúng như mong đợi |
| 2 | 1 | `add` lần lượt `SL10`, `SL1A4`, `SL1001` | Ba lần `Mã không hợp lệ: ...`; bảng không đổi | Đúng như mong đợi |
| 3 | 2 | Bảng rỗng; thêm SL109, SL101, SL105 cùng 4.6 | SL101, SL105, SL109 | `1. SL101`, `2. SL105`, `3. SL109` (đều 4.6 sao) |
| 4 | 3 | `add("SL106", -0.1)`, `add("SL106", 5.1)`, `update("SL101", 7)`, `update("SL101", -1)` | Bốn lần `Điểm không hợp lệ: ...`; bảng không đổi | Đúng như mong đợi |
| 5 | 4 | Bảng gốc; `update("SL105", 5.0)` (cuối lên đầu) | SL105, SL102, SL101, SL103; 4 shop | SL105, SL102, SL101, SL103; 4 shop |
| 6 | 4 | Bảng gốc; `update("SL102", 0.0)` (đầu xuống cuối) | SL101, SL103, SL105, SL102; 4 shop | SL101, SL103, SL105, SL102; 4 shop |
| 7 | 5 | 1.000 shop, 2.000 lần `update` ngẫu nhiên (seed 1) | Dưới 3 giây; đúng thứ tự; 1.000 shop, không trùng | 0,152 giây (chỉ tính 2.000 lần `update`); đúng thứ tự; 1.000 shop, không trùng |

## 6. Độ phức tạp

`n` là số shop trong bảng. Độ dài mã cố định nên mỗi lần so sánh là O(1); thao tác `dict` là O(1) trung bình.

| Phương thức | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `add` | Tốt nhất O(1), xấu nhất O(n) | O(1) (khấu hao) | Tra trùng bằng `dict`; một lượt chèn dời tối đa `n` phần tử. |
| `update` | O(n) | O(1) | Tìm và bỏ shop cũ O(n), chèn lại tối đa O(n). |
| `top` | O(m), với m = min(max(k, 0), n) | O(m) cho danh sách trả về | Bảng đã xếp sẵn, chỉ đọc `m` dòng đầu. |
| `rank_of` | O(n); O(1) nếu không có shop | O(1) | Kiểm tra bằng `dict`, rồi duyệt tìm vị trí. |

Toàn bộ dữ liệu lưu trữ (`_board` và `_ratings`) chiếm O(n).

**So với xếp lại cả bảng bằng Insertion sort sau mỗi lần cập nhật:**

| Cách làm | Một lần cập nhật |
|---|---|
| Bỏ rồi chèn lại một shop | O(n) |
| Insertion sort lại bảng đang gần đúng thứ tự (chỉ một shop lệch, sửa điểm tại chỗ) | O(n), vì chỉ có tối đa n − 1 cặp nghịch thế |
| Insertion sort lại từ dữ liệu chưa xếp (ví dụ dựng lại từ `dict`) | Trung bình và xấu nhất O(n²) |

Ưu thế O(n) so với O(n²) chỉ đúng khi so với việc xếp lại từ dữ liệu chưa xếp. Nếu bảng cũ được giữ lại, Insertion sort cũng chạy O(n), nhưng vẫn phải so sánh qua mọi cặp kề nhau dù chỉ một shop thay đổi.