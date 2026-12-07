## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra / trả về khi hợp lệ | Kết quả trong các bẫy |
|---|---|---|---|
| `remove_cancelled(orders)` | `orders`: `list[tuple[str, str]]` | Sửa tại chỗ `orders`, trả về `int` (số đơn đã xóa) | Đơn hủy liền nhau (`GF2`, `GF3`): không bỏ sót, xóa đủ<br>Không có đơn hủy: trả `0`, giữ nguyên list<br>Toàn bộ đều hủy / list rỗng: list thành `[]`, trả số đơn hủy (`0` nếu rỗng)<br>200.000 đơn: xong `< 1s` bằng hai con trỏ, không gọi `remove`/`pop`/`insert` |
| `keep_last(orders, k)` | `orders`: `list`, `k`: `int` | Sửa tại chỗ chỉ giữ `k` phần tử cuối, trả về `int` (số đơn đã bỏ) | `k >= len(orders)`: trả `0`, giữ nguyên<br>`k == 0` hoặc `k < 0`: list thành `[]`, trả `len(orders)` ban đầu<br>200.000 đơn: dời trực tiếp và cắt đuôi, xong `< 1s` |
| `cleanup_message(orders, k)` | `orders`: `list[tuple[str, str]]`, `k`: `int` | Chuỗi `Đã xóa <x> đơn hủy, bỏ <y> đơn cũ, còn <z> đơn.` | Áp dụng đầy đủ các bẫy trên cả hai bước và giữ nguyên tham chiếu `is` của `orders` |

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

- **Vì sao bỏ sót đơn hủy liền nhau:** Khi duyệt theo chỉ số `i` từ `0` đến `len(orders) - 1` và gọi `orders.remove(...)` (hoặc `pop(i)`), phần tử phía sau bị dồn sang trái 1 vị trí. Ở vòng lặp kế tiếp, `i` tăng thêm `1` nên phần tử vừa dồn vào đúng vị trí `i` cũ bị **nhảy qua**, dẫn tới bỏ sót đơn hủy đứng liền nhau.
- **Số tham chiếu phải dịch:** Với `n` đơn và giả sử có `m` đơn hủy ở các vị trí khác nhau, mỗi lần xóa giữa/đầu danh sách có thể phải dịch chuyển tối đa `O(n)` phần tử, tổng số lần dịch/duyệt trong trường hợp xấu nhất là `O(n^2)` (với 200.000 đơn sẽ rất chậm).

## 3. Cách dọn một lượt; chạy tay ví dụ

- **Cách làm:** Dùng hai con trỏ `read_idx` và `write_idx` (đều khởi tạo `0`). `read_idx` duyệt từng phần tử một lần từ trái sang phải; nếu đơn không bị hủy thì gán `orders[write_idx] = orders[read_idx]` và tăng `write_idx += 1`. Sau vòng lặp, cắt bỏ phần thừa bằng `del orders[write_idx:]`.

Chạy tay `remove_cancelled` trên 7 đơn mẫu `[("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"), ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]`:

| Bước | Chỉ số đọc (`read_idx`) | Chỉ số ghi (`write_idx`) | List (`orders`) sau bước |
|---|---|---|---|
| 1 | `0` (`GF1`, `DONE`) | `0 -> 1` | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 2 | `1` (`GF2`, `CANCELLED`) | `1` (bỏ qua) | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 3 | `2` (`GF3`, ` cancelled `) | `1` (bỏ qua) | `[GF1, GF2, GF3, GF4, GF5, GF6, GF7]` |
| 4 | `3` (`GF4`, `DONE`) | `1 -> 2` | `[GF1, GF4, GF3, GF4, GF5, GF6, GF7]` |
| 5 | `4` (`GF5`, `PENDING`) | `2 -> 3` | `[GF1, GF4, GF5, GF4, GF5, GF6, GF7]` |
| 6 | `5` (`GF6`, `Cancelled`) | `3` (bỏ qua) | `[GF1, GF4, GF5, GF4, GF5, GF6, GF7]` |
| 7 | `6` (`GF7`, `DONE`) | `3 -> 4` | `[GF1, GF4, GF5, GF7, GF5, GF6, GF7]` |
| Cắt đuôi (`del orders[4:]`) | — | `4` | `[GF1, GF4, GF5, GF7]` (xóa `3` đơn hủy) |

## 4. keep_last có ghi đè không

- **Không bị ghi đè đơn chưa kịp dời:** Gọi `removed_count = total - k` (với `0 < k < total`). Các phần tử cần giữ nằm ở vùng chỉ số `[removed_count, total - 1]`, còn vùng đích là `[0, k - 1]`. Vì `removed_count >= k` (hoặc khi `k > total // 2` thì `removed_count < k`), nếu ghi từ trái sang phải (`offset = 0` đến `k - 1`), tại thời điểm ghi vào `orders[offset]`, phần tử gốc ở vị trí `offset` (nếu nằm trong vùng cần giữ) đã được đọc hoặc không còn nằm trong đoạn `[removed_count:]` cần giữ; sau khi chép xong `k` phần tử, `del orders[k:]` cắt bỏ toàn bộ phần dư phía sau.
- **Kiểm chứng `orders = [o for o in orders if not is_cancelled(o[1])]`:** Cách này **không** sửa tại chỗ đúng nghĩa vì biểu thức comprehension tạo một **đối tượng `list` mới** rồi gán lại tên biến cục bộ `orders` trỏ sang list mới đó; các biến bên ngoài từng tham chiếu tới list gốc (`same is orders` ban đầu) sẽ vẫn giữ list cũ chưa bị dọn.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Đơn hủy liền nhau (`GF2`, `GF3` trong 7 đơn mẫu) | Xóa `3`, còn `GF1, GF4, GF5, GF7` | Xóa `3`, còn `GF1, GF4, GF5, GF7` |
| Không có đơn hủy `[("A", "DONE")]` | Trả `0`, giữ `[("A", "DONE")]` | Trả `0`, giữ `[("A", "DONE")]` |
| Toàn bộ đơn hủy `[("A", "CANCELLED"), ("B", "cancelled")]` | Trả `2`, list thành `[]` | Trả `2`, list thành `[]` |
| `keep_last([1, 2, 3], 5)` và `keep_last([1, 2, 3], 0)` | Trả `0` giữ `[1, 2, 3]`; trả `3` thành `[]` | Trả `0` giữ `[1, 2, 3]`; trả `3` thành `[]` |
| Kiểm tra tham chiếu `same is orders` | `True` sau cả hai hàm dọn | `True` |
| 200.000 đơn, `cleanup_message(big, 1000)` | `Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn.`, đầu `GF198500` | `Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn.`, đầu `GF198500` |

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ | Vì sao không đổi Big-O khi cắt đuôi |
|---|---|---|---|
| Bản cũ | `O(n^2)` | `O(1)` | Lệnh `del orders[write_idx:]` chỉ thao tác trên `m <= n` phần tử ở đuôi list một lần duy nhất, tốn tối đa `O(n)` nên không làm tăng bậc độ phức tạp chung `O(n)` của cả hàm. |
| `remove_cancelled` | `O(n)` | `O(1)` | Chỉ duyệt `n` phần tử một lần và cắt phần đuôi `O(n)` một lần. |
| `keep_last` | `O(n)` (hoặc `O(k)` phần dời + cắt) | `O(1)` | Chỉ dời tối đa `k` phần tử và cắt đuôi một lần, không cấp phát thêm cấu trúc phụ theo `n`. |