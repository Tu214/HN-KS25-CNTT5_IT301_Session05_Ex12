"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    # Kỹ thuật hai con trỏ đọc/ghi một lượt O(n) tại chỗ, không dùng remove/pop/insert
    write_idx = 0
    for read_idx in range(len(orders)):
        order = orders[read_idx]
        if not is_cancelled(order[1]):
            orders[write_idx] = order
            write_idx += 1

    removed_count = len(orders) - write_idx
    # Cắt phần đuôi thừa một lần duy nhất O(removed_count) để giữ đúng list gốc
    del orders[write_idx:]
    return removed_count


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    total = len(orders)
    if k <= 0:
        removed_count = total
        del orders[:]
        return removed_count
    if k >= total:
        return 0

    removed_count = total - k
    # Dời k đơn cuối từ [removed_count:] lên đầu [0:k] theo thứ tự tăng dần để không ghi đè dữ liệu chưa đọc
    for offset in range(k):
        orders[offset] = orders[removed_count + offset]
    del orders[k:]
    return removed_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    deleted_cancelled = remove_cancelled(orders)
    dropped_old = keep_last(orders, k)
    return f"Đã xóa {deleted_cancelled} đơn hủy, bỏ {dropped_old} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])