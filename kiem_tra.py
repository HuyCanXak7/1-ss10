"""Kiểm tra các chức năng chính và chạy thử menu."""
import subprocess
import sys
from soan_tin import ArrayStack, Draft, type_word, delete_word, undo, redo


def check_stack():
    stack = ArrayStack()
    assert stack.is_empty() and stack.size() == 0
    for item in ["A", "B", "C"]:
        stack.push(item)
    assert stack.peek() == "C" and stack.peek() == "C" and stack.size() == 3
    assert [stack.pop(), stack.pop(), stack.pop()] == ["C", "B", "A"]
    try:
        stack.pop()
    except IndexError as error:
        assert str(error) == "ngăn xếp rỗng"
    else:
        raise AssertionError("pop rỗng phải báo lỗi")


def check_type_delete():
    draft = Draft()
    assert type_word(draft, " Chào ") == "Chào"
    for bad in ["", "   ", "hai từ", "x" * 21]:
        try:
            type_word(draft, bad)
        except ValueError as error:
            assert str(error) == "Mỗi lần gõ một từ, 1 đến 20 ký tự"
        else:
            raise AssertionError("Dữ liệu sai phải bị từ chối")
    assert delete_word(draft) == "Chào"
    try:
        delete_word(draft)
    except ValueError as error:
        assert str(error) == "Tin nhắn đang trống"
    else:
        raise AssertionError("Xóa khi rỗng phải báo lỗi")


def check_undo_redo():
    draft = Draft()
    draft.words = ["Chào", "anh", "Hùng"]
    assert delete_word(draft) == "Hùng"
    assert undo(draft) == ("xóa", "Hùng") and draft.text() == "Chào anh Hùng"
    assert redo(draft) == ("xóa", "Hùng") and draft.text() == "Chào anh"
    undo(draft)
    type_word(draft, "Lan")
    try:
        redo(draft)
    except ValueError as error:
        assert str(error) == "Không có thao tác để làm lại"
    else:
        raise AssertionError("Thao tác mới phải xóa lịch sử redo")
    while not draft.undo_stack.is_empty():
        undo(draft)
    assert draft.text() == "Chào anh Hùng"
    try:
        undo(draft)
    except ValueError as error:
        assert str(error) == "Không có thao tác để hoàn tác"
    else:
        raise AssertionError("Undo rỗng phải báo lỗi")


def check_cli():
    keys = ["1", "3", "2", "Lan", "4", "4", "5", "2", "ơi", "5",
            "2", "hai từ", "4", "4", "4", "4", "4", "4", "5", "x", "6"]
    result = subprocess.run([sys.executable, "main.py"], input="\n".join(keys) + "\n",
                            capture_output=True, text=True, encoding="utf-8", timeout=10)
    output = result.stdout
    required = [
        "Tin nhắn: Chào anh Hùng",
        'Đã xóa "Hùng". Tin nhắn: Chào anh',
        "Tin nhắn: Chào anh Lan",
        'Đã hoàn tác (gõ "Lan"). Tin nhắn: Chào anh',
        'Đã hoàn tác (xóa "Hùng"). Tin nhắn: Chào anh Hùng',
        'Đã làm lại (xóa "Hùng"). Tin nhắn: Chào anh',
        "Tin nhắn: Chào anh ơi",
        "Lỗi: Không có thao tác để làm lại",
        "Lỗi: Mỗi lần gõ một từ, 1 đến 20 ký tự",
        "Lỗi: Không có thao tác để hoàn tác",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.",
        "Đã lưu bản nháp. Tạm biệt!",
    ]
    position = 0
    for line in required:
        found = output.find(line, position)
        assert found >= 0, f"Thiếu hoặc sai thứ tự thông báo: {line}"
        position = found + len(line)


if __name__ == "__main__":
    checks = [check_stack, check_type_delete, check_undo_redo, check_cli]
    passed = 0
    for check in checks:
        try:
            check()
            print("ĐẠT |", check.__name__)
            passed += 1
        except Exception as error:
            print("CHƯA ĐẠT |", check.__name__, "-", error)
    print(f"Kết quả: {passed}/{len(checks)} mục đạt")
