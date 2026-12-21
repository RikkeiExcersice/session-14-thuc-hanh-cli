"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    cleaned = text.replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or not (9 <= len(cleaned) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return cleaned


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    # Dùng set để tra cứu thành viên O(1) trung bình thay vì duyệt list O(n)
    return {normalize_account(acc) for acc in accounts}


def _parse_amount(amount_text):
    s = amount_text.strip()
    if not s or not s.isdigit():
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    amount = int(s)
    if amount < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    return amount


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    amount = _parse_amount(amount_text)
    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    parts = batch_text.split(",")
    blocked_list = []
    total = 0
    for raw in parts:
        account = normalize_account(raw)
        total += 1
        # Tra cứu set O(1) trung bình cho lô lớn
        if account in index:
            blocked_list.append(account)
    return len(blocked_list), total, blocked_list


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    rows = []
    for n in sizes:
        # Dựng dữ liệu ngoài phần tính giờ: danh sách n số và tập truy vấn xấu (chủ yếu không khớp để ép duyệt hết list)
        target_list = [f"{100000000 + i}" for i in range(n)]
        target_set = set(target_list)
        sample_queries = [f"{900000000 + i}" for i in range(queries)]

        list_sec = timeit.timeit(
            lambda: sum(1 for q in sample_queries if q in target_list),
            number=1,
        )
        set_sec = timeit.timeit(
            lambda: sum(1 for q in sample_queries if q in target_set),
            number=1,
        )
        rows.append((n, round(list_sec * 1000, 2), round(set_sec * 1000, 2)))
    return rows

