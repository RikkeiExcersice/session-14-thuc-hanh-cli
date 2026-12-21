# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Đầu vào (kiểu) | Trường hợp thường | Trong các bẫy |
|---|---|---|---|
| `normalize_account(text)` | `str` | `str` (9-14 chữ số, bỏ cách/gạch) | `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")` |
| `build_index(accounts)` | iterable `str` | `set[str]` | Bỏ qua trùng lặp, chuẩn hóa từng số |
| `check_transfer(index, account_text, amount_text)` | `set`, `str`, `str` | `CHẶN: ...` hoặc `Cho phép chuyển ...đ tới ...` | `ValueError` nếu sai số TK hoặc tiền < 10000 |
| `add_to_blacklist(index, account_text)` | `set`, `str` | `str` (số đã chuẩn hóa) | `ValueError("Tài khoản đã có trong danh sách cảnh báo")` |
| `screen_batch(index, batch_text)` | `set`, `str` | `(blocked_count, total, blocked_list)` | `ValueError` nếu phần tử sai định dạng/rỗng |
| `bench(sizes, queries=2000)` | sequence `int`, `int` | list `(n, list_ms, set_ms)` | Dựng dữ liệu ngoài `timeit` |

## 2. Luồng chương trình

1. Tạo `index = build_index(make_blacklist())`.
2. Lặp menu 1-5 qua `show_menu()`.
3. `1`: đọc tài khoản, số tiền -> gọi `check_transfer`; lỗi in `Lỗi: <msg>`.
4. `2`: đọc tài khoản -> gọi `add_to_blacklist`; lỗi in `Lỗi: <msg>`.
5. `3`: đọc lô cách nhau dấu phẩy -> gọi `screen_batch`; lỗi in `Lỗi: <msg>`.
6. `4`: gọi `bench(SIZES, queries=2000)`, in bảng `n | list (ms) | set (ms)`.
7. `5`: in `Đã đóng công cụ kiểm tra. Tạm biệt!` và thoát.

## 3. Số đo trên máy của bạn

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---|---|---|---|
| 10000 | 234.66 | 0.49 | - |
| 20000 | 246.55 | 0.53 | list ~1.05x, set ~1.08x |
| 40000 | 242.43 | 0.54 | list ~0.98x, set ~1.02x |

## 4. Big-O của in trên list và set

- `in` trên `list`: O(n). Tra q số trên n số: O(q * n).
- `in` trên `set`: O(1) trung bình. Tra q số trên n số: O(q) trung bình.

## 5. Kết luận gửi ban quản lý

Khi n tăng gấp đôi, thời gian tra trên `list` tăng tuyến tính, còn `set` gần như không đổi và nhanh hơn nhiều. Cần dùng `set` cho danh sách cảnh báo.
