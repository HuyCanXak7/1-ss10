# Phân tích và thiết kế: Zalo Draft Undo CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| Xem tin nhắn | Không có | In nội dung các từ, cách nhau bằng một dấu cách | Nếu chưa có từ: `(trống)` |
| Gõ một từ | Chuỗi từ 1–20 ký tự, không có khoảng trắng | Thêm từ vào cuối; trả về từ; lưu `("gõ", từ)` vào undo; xóa redo | Chuỗi rỗng, chỉ có khoảng trắng, chứa khoảng trắng hoặc dài hơn 20 ký tự: `ValueError("Mỗi lần gõ một từ, 1 đến 20 ký tự")`; trạng thái không đổi |
| Xóa từ cuối | Không có | Xóa và trả về từ cuối; lưu `("xóa", từ)` vào undo; xóa redo | Tin nhắn rỗng: `ValueError("Tin nhắn đang trống")` |
| Hoàn tác | Không có | Lấy thao tác gần nhất từ undo, đảo ngược nó, chuyển thao tác sang redo | Undo rỗng: `ValueError("Không có thao tác để hoàn tác")`; tin nhắn có thể trở thành `(trống)` |
| Làm lại | Không có | Lấy thao tác gần nhất từ redo, thực hiện lại, chuyển thao tác về undo | Redo rỗng: `ValueError("Không có thao tác để làm lại")` |
| Thoát | Chọn `6` | In `Đã lưu bản nháp. Tạm biệt!` và kết thúc | Lựa chọn khác `1`–`6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

`ArrayStack.pop()` và `peek()` khi ngăn xếp rỗng phát sinh `IndexError("ngăn xếp rỗng")`. `peek()` chỉ đọc phần tử đỉnh, không thay đổi kích thước.

## 2. Luồng chương trình

1. Tạo `Draft`, khởi tạo nội dung ban đầu là `Chào anh Hùng`; hai ngăn xếp bắt đầu rỗng.
2. In menu, nhận lựa chọn.
3. Với lựa chọn 1, hiển thị nội dung hiện tại.
4. Với lựa chọn 2, nhận một từ và gọi `type_word`. Hàm kiểm tra dữ liệu trước khi thay đổi nội dung; nếu hợp lệ thì thêm từ, đẩy thao tác vào undo và xóa redo.
5. Với lựa chọn 3, gọi `delete_word`. Nếu có từ thì xóa từ cuối, lưu thao tác vào undo và xóa redo.
6. Với lựa chọn 4, lấy thao tác trên đỉnh undo rồi đảo ngược: thao tác `gõ` thì bỏ từ cuối; thao tác `xóa` thì thêm lại từ. Đẩy thao tác đó sang redo.
7. Với lựa chọn 5, lấy thao tác trên đỉnh redo rồi thực hiện lại: `gõ` thì thêm từ; `xóa` thì bỏ từ cuối. Đẩy thao tác về undo.
8. Với lựa chọn 6, in lời chào và kết thúc. Các lỗi nghiệp vụ được bắt và in theo mẫu `Lỗi: ...`, chương trình tiếp tục chạy.

## 3. Hai ngăn xếp sau từng thao tác

Quy ước: phần tử bên trái là đáy, phần tử bên phải là đỉnh. Mỗi thao tác được lưu dưới dạng `(loại, từ)`. Nội dung ban đầu `Chào anh Hùng` không được đưa vào lịch sử undo.

| Thao tác | Tin nhắn | Undo (đáy → đỉnh) | Redo (đáy → đỉnh) |
|---|---|---|---|
| Bắt đầu | Chào anh Hùng | `[]` | `[]` |
| Xóa Hùng | Chào anh | `[("xóa", "Hùng")]` | `[]` |
| Gõ Lan | Chào anh Lan | `[("xóa", "Hùng"), ("gõ", "Lan")]` | `[]` |
| Hoàn tác gõ Lan | Chào anh | `[("xóa", "Hùng")]` | `[("gõ", "Lan")]` |
| Hoàn tác xóa Hùng | Chào anh Hùng | `[]` | `[("gõ", "Lan"), ("xóa", "Hùng")]` |
| Làm lại xóa Hùng | Chào anh | `[("xóa", "Hùng")]` | `[("gõ", "Lan")]` |
| Gõ ơi (thao tác mới) | Chào anh ơi | `[("xóa", "Hùng"), ("gõ", "ơi")]` | `[]` |

Khi có thao tác gõ/xóa mới, toàn bộ redo bị xóa vì lịch sử làm lại không còn phù hợp với nhánh nội dung mới.

## 4. Đỉnh ở cuối hay ở đầu list

Chọn cuối list làm đỉnh ngăn xếp:

- `append(value)` thêm vào cuối list: thời gian **O(1)** trung bình.
- `pop()` lấy phần tử cuối: thời gian **O(1)**.
- `peek()` đọc `items[-1]`: **O(1)**.

Nếu đặt đỉnh ở đầu list:

- `insert(0, value)` phải dịch chuyển các phần tử hiện có: **O(n)**.
- `pop(0)` cũng phải dịch chuyển các phần tử còn lại: **O(n)**.

Vì vậy đặt đỉnh ở cuối giúp cả `push` và `pop` hiệu quả hơn, không cần dịch chuyển các phần tử khác.
