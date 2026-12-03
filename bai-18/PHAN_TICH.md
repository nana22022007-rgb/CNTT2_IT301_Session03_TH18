# Phân tích và thiết kế: kế hoạch tiết kiệm góp tăng dần

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `savings_schedule(balance, goal, monthly, step)` | `balance`, `goal`, `monthly`, `step` (`int`, không phải `bool`; `balance >= 0`, `goal > 0`) | `list[(tháng, số dư cuối tháng)]` từ tháng `1` đến tháng đầu tiên `current_balance >= goal` | - **Bẫy 1 (`balance >= goal`)**: `[]`<br>- **Bẫy 2 (`contribution <= 0`)**: vẫn ghi `(tháng, số dư)` với số dư không đổi<br>- **Bẫy 3 (`monthly = 0, step = 0`)**: dừng ở tháng 600, trả `None`<br>- **Bẫy 4 (đúng 600 tháng)**: trả list 600 phần tử; **> 600 tháng / mục tiêu `10¹²`**: dừng ở 600 tháng, trả `None` (< 2s)<br>- **Bẫy 5 (`goal <= 0`, `balance < 0`, sai kiểu)**: `None` |
| `months_needed(balance, goal, monthly, step)` | Như `savings_schedule` (gọi lại `savings_schedule`) | `int`: số tháng cần góp (`len(schedule)`) | - **Bẫy 1**: `0`<br>- **Bẫy 2**: `11` (3 tháng đầu nghỉ góp)<br>- **Bẫy 3, 4 (> 600 tháng), 5**: `None` |
| `plan_message(balance, goal, monthly, step)` | Như `savings_schedule` (kiểm tra hợp lệ rồi gọi `savings_schedule`) | `str`: `"Cần <N> tháng, tháng cuối góp <tiền>đ, số dư <tiền>đ."` | - **Bẫy 1**: `"Đã đủ mục tiêu."`<br>- **Bẫy 3, 4 (> 600 tháng)**: `"Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp."`<br>- **Bẫy 5 (`goal <= 0` hoặc `balance < 0` hoặc sai kiểu)**: `"Dữ liệu không hợp lệ."` |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `money(amount)` *(có sẵn, đệ quy)* | `amount < 1000` trả `str(amount)` (và `amount < 0` đổi dấu gọi `money(-amount)`) | `money(amount // 1000) + "." + str(amount % 1000).zfill(3)` | `amount // 1000` giảm theo lũy thừa 1000 mỗi lần gọi | `⌊log₁₀₀₀(amount)⌋ + 1` (với `10¹²` chỉ ~5 khung) |
| `savings_schedule` *(viết bằng vòng lặp)* | — | — | — | **0** khung đệ quy (dùng vòng lặp `for month in range(1, 601)`) |
| `months_needed` *(gọi lại `savings_schedule`)* | — | — | — | **0** khung đệ quy |
| `plan_message` *(gọi lại `savings_schedule`)* | — | — | — | **0** khung đệ quy |

- **Vì sao không dùng đệ quy cho `savings_schedule`, `months_needed`, `plan_message`:**
  - `savings_schedule` có bản chất là mô phỏng tuần tự theo từng tháng (`month = 1, 2, ..., 600`), mỗi bước chỉ cần cộng dồn vào `current_balance` và nối vào `schedule`. Dùng vòng lặp `for` cho mã ngắn gọn, không tốn chi phí tạo 600 khung call stack, bộ nhớ stack `O(1)`, và không bị `RecursionError` nếu sau này nâng giới hạn tháng lên cao hơn.
  - `months_needed` và `plan_message` chỉ cần gọi lại `savings_schedule` để tránh lặp lại logic lập lịch.

## 3. Đệ quy hay vòng lặp cho savings_schedule; giới hạn 600 tháng

Nếu viết `savings_schedule` bằng **đệ quy theo tháng** (truyền thêm `month` và `current_balance`):
- **Các trường hợp cơ sở:**
  1. `current_balance >= goal`: dừng và trả về danh sách kết quả (nếu ngay từ đầu `balance >= goal` thì trả `[]`).
  2. `month > 600`: vượt giới hạn 600 tháng mà chưa đạt, dừng và trả về `None`.
- **Tham số tiến về cơ sở:** `month` tăng thêm `1` sau mỗi lời gọi đệ quy (`month + 1`), tiến dần về `601` (nên luôn đảm bảo dừng sau tối đa 600 bước ngay cả khi `monthly <= 0` và `step <= 0`).
- **Độ sâu call stack lớn nhất:** **600** khung (tương ứng 600 tháng tối đa, cộng thêm 1 khung kiểm tra `month == 601`).
- **Ảnh hưởng của giới hạn 600 tháng tới lựa chọn đệ quy hay vòng lặp:**
  Giới hạn mặc định của Python là `1000` khung. Với `600` tháng, đệ quy vừa sát ngưỡng an toàn (~60% giới hạn mặc định), dễ chạm `RecursionError` nếu chương trình gọi lồng thêm các hàm khác phía trên, và sẽ **gãy hoàn toàn** nếu nhóm sản phẩm nâng giới hạn lên `1.000` hoặc `5.000` tháng. Do đó, **chọn vòng lặp** cho `savings_schedule` là quyết định an toàn và bền vững hơn.

## 4. Chạy tay bẫy 2

Với `balance = 0`, `goal = 3.000.000`, `monthly = -200.000`, `step = 100.000`:

| Tháng | Mức góp (`monthly + (k - 1) * step`) | Có góp? | Số dư cuối tháng |
|---|---|---|---|
| 1 | `-200.000 + 0 = -200.000` | Không (`<= 0`) | `0` |
| 2 | `-200.000 + 100.000 = -100.000` | Không (`<= 0`) | `0` |
| 3 | `-200.000 + 200.000 = 0` | Không (`<= 0`) | `0` |
| 4 | `-200.000 + 300.000 = 100.000` | Có (`> 0`) | `100.000` |

*(Tiếp tục tới tháng 11: góp `800.000đ`, tổng cộng dồn `100k + 200k + ... + 800k = 3.600.000đ >= 3.000.000đ`, dừng ở tháng 11.)*

## 5. Độ phức tạp

Với `m` là số tháng thực tế cần để đạt mục tiêu (`0 <= m <= 600`, tức `m = O(1)` theo hằng số `LIMIT_MONTHS = 600`):

| Hàm | Thời gian | Bộ nhớ |
|---|---|---|
| `savings_schedule` | `O(m)` (tối đa 600 vòng lặp) | `O(m)` (lưu danh sách `m` bộ `(tháng, số dư)`, không tốn call stack) |
| `months_needed` | `O(m)` (gọi `savings_schedule`) | `O(m)` |
| `plan_message` | `O(m)` (gọi `savings_schedule` + `money` tốn `O(log₁₀₀₀(amount))`) | `O(m)` |

## Nghiên cứu mở rộng

- **Giới hạn độ sâu đệ quy, rủi ro khi nâng giới hạn:**
  - `sys.getrecursionlimit()` trả về giới hạn số khung gọi hàm (stack frames) tối đa mà trình thông dịch Python cho phép trước khi ném ra `RecursionError` (mặc định là `1000`). Giới hạn này tồn tại để **bảo vệ chương trình khỏi tràn ngăn xếp C (C stack overflow)** khi có đệ quy vô hạn hoặc quá sâu.
  - `sys.setrecursionlimit(n)` cho phép nâng ngưỡng kiểm tra của Python lên `n`. Tuy nhiên, kích thước ngăn xếp thực tế của tiến trình do hệ điều hành cấp phát là hữu hạn; nếu đặt `n` quá cao mà đệ quy thật sự đi sâu vượt quá vùng nhớ stack của hệ điều hành, chương trình có thể bị **sập đột ngột (Segmentation Fault / Stack Overflow)** ở tầng C mà Python không kịp ném `RecursionError` để bắt bằng `try/except`.

Kết quả chạy thực tế từ [nghien_cuu.py](file:///D:/IT203/Session03/BTVN/bai-18/nghien_cuu.py):

| Giới hạn | Độ sâu chạy được |
|---|---|
| mặc định (`1000`) | `997` |
| `5.000` | `4997` |

Phiên bản Python: `Python 3.14.6` (Windows 11 AMD64)

- **Đề xuất khi nâng lên 5.000 tháng:**
  - Nếu `savings_schedule` đã cài bằng **vòng lặp** như hiện tại, chỉ cần đổi hằng số `LIMIT_MONTHS = 600` thành `LIMIT_MONTHS = 5000` (và cập nhật câu thông báo nếu cần) mà không cần động vào `sys.setrecursionlimit()`, không lo `RecursionError` hay tràn C stack.
  - Nếu trước đó nhóm lỡ cài bằng đệ quy, nên **chuyển sang vòng lặp** thay vì nâng `sys.setrecursionlimit()` lên trên `5000`.

Nguồn đã đọc:

1. Python Software Foundation — *`sys` — System-specific parameters and functions (`getrecursionlimit`, `setrecursionlimit`)*: https://docs.python.org/3/library/sys.html#sys.getrecursionlimit
2. Python Software Foundation — *Execution model & RecursionError*: https://docs.python.org/3/library/exceptions.html#RecursionError
