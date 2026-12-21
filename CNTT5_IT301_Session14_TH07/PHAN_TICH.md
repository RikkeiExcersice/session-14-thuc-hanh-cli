# PHÂN TÍCH – Vexere Route Search CLI

## 1. Bài toán và dữ liệu

Mỗi chuyến gồm mã chuyến, điểm đi, điểm đến và số chỗ còn lại. Khóa tuyến được chuẩn hóa bằng cách bỏ khoảng trắng ở hai đầu và chuyển về chữ thường; do đó ` Hà Nội ` và `hà nội` là cùng một điểm. Tuyến có hướng: `(hà nội, sa pa)` khác `(sa pa, hà nội)`.

Quầy mẫu có sáu chuyến:

| Mã | Điểm đi | Điểm đến | Chỗ ban đầu |
|---|---|---|---:|
| VX101 | Hà Nội | Sa Pa | 4 |
| VX102 | Hà Nội | Hải Phòng | 20 |
| VX103 | Hà Nội | Sa Pa | 0 |
| VX104 | Hà Nội | Sa Pa | 12 |
| VX105 | Sa Pa | Hà Nội | 9 |
| VX106 | Hà Nội | Ninh Bình | 2 |

## 2. Input/Output và xử lý lỗi

### Chức năng 1 – Tìm chuyến còn chỗ
- Input: điểm đi, điểm đến.
- Output thường: danh sách mã chuyến và số chỗ còn, giữ nguyên thứ tự dữ liệu.
- Không có kết quả: `Không có chuyến còn chỗ từ <đi> đến <đến>`.
- Bẫy: chuyến hết chỗ như VX103 không xuất hiện; tìm chiều Sa Pa → Hà Nội không trả về các chuyến Hà Nội → Sa Pa; tên điểm được chuẩn hóa trước khi so sánh.

### Chức năng 2 – Giữ chỗ
- Input: mã chuyến và số vé.
- Output thành công: mã chuyến chuẩn hóa và số chỗ còn lại.
- Số vé không phải số nguyên hoặc ngoài 1–5: `Số vé phải từ 1 đến 5`.
- Mã không tồn tại: `Không có chuyến <MÃ>`.
- Không đủ chỗ: `Chuyến <MÃ> chỉ còn <k> chỗ`; dữ liệu không bị thay đổi.
- Mã chuyến không phân biệt hoa thường và bỏ khoảng trắng hai đầu.

### Chức năng 3 – Chọn giải pháp
- Input: lựa chọn SearchV1 hoặc SearchV2 trong menu phụ.
- Output: thông báo giải pháp đang dùng hoặc `Lựa chọn không hợp lệ.`
- Khi đổi giải pháp, tạo cấu trúc lưu trữ mới từ `snapshot()` nên số chỗ đã giữ được bảo toàn.

### Chức năng 4 – Đo
- Input: kích thước cố định 2.000, 4.000, 8.000.
- Output: bảng thời gian mili giây của cùng workload trên hai giải pháp.
- Mỗi workload tạo n chuyến, n//10 tuyến, sau đó thực hiện n lần tìm và n lần giữ chỗ.

### Chức năng 5 – Thoát
- Input: lựa chọn `5`.
- Output: `Đã đóng quầy bán vé. Tạm biệt!` và kết thúc vòng lặp.

Mọi lỗi nhập liệu được bắt tại lớp giao diện; chương trình tiếp tục hiển thị menu, không làm dừng chương trình.

## 3. Hai giải pháp

### Giải pháp 1 – Duyệt danh sách (SearchV1)

**Ý tưởng:** lưu tất cả chuyến trong một list theo đúng thứ tự nhập. Tìm tuyến bằng cách kiểm tra từng chuyến. Giữ chỗ bằng cách tìm mã chuyến trong list rồi cập nhật số chỗ.

**Hình dữ liệu sau khi tạo quầy mẫu:**

```text
_trips = [
  ["VX101", ("hà nội", "sa pa"), 4],
  ["VX102", ("hà nội", "hải phòng"), 20],
  ["VX103", ("hà nội", "sa pa"), 0],
  ["VX104", ("hà nội", "sa pa"), 12],
  ["VX105", ("sa pa", "hà nội"), 9],
  ["VX106", ("hà nội", "ninh bình"), 2]
]
```

**Mã giả tìm:** duyệt lần lượt từng chuyến; nếu khóa tuyến trùng và số chỗ > 0 thì thêm vào kết quả.

**Mã giả giữ:** kiểm tra số vé; duyệt list tìm mã; nếu đủ chỗ thì trừ số vé và trả số còn lại; nếu không đủ hoặc không có mã thì báo lỗi.

- Số chuyến bị xét mỗi lần tìm: tối đa n.
- Số chuyến bị xét mỗi lần giữ chỗ: tối đa n.
- Độ phức tạp: tìm O(n + k) với k kết quả; giữ chỗ O(n); bộ nhớ O(n).

### Giải pháp 2 – Chỉ mục tuyến và bảng mã chuyến (SearchV2)

**Ý tưởng:** không quét toàn bộ danh sách trong thao tác. Tạo hai dict:
1. `_route_index`: khóa tuyến → list mã chuyến theo thứ tự gốc.
2. `_trip_by_id`: mã chuyến → khóa tuyến và số chỗ còn lại.

**Hình dữ liệu sau khi tạo quầy mẫu:**

```text
_route_index = {
  ("hà nội", "sa pa"): ["VX101", "VX103", "VX104"],
  ("hà nội", "hải phòng"): ["VX102"],
  ("sa pa", "hà nội"): ["VX105"],
  ("hà nội", "ninh bình"): ["VX106"]
}

_trip_by_id = {
  "VX101": [("hà nội", "sa pa"), 4],
  "VX102": [("hà nội", "hải phòng"), 20],
  "VX103": [("hà nội", "sa pa"), 0],
  "VX104": [("hà nội", "sa pa"), 12],
  "VX105": [("sa pa", "hà nội"), 9],
  "VX106": [("hà nội", "ninh bình"), 2]
}
```

**Mã giả tìm:** chuẩn hóa tuyến; lấy trực tiếp list mã từ `_route_index`; tra số chỗ từng mã trong `_trip_by_id`; chỉ duyệt các chuyến thuộc tuyến đó và lọc số chỗ > 0.

**Mã giả giữ:** kiểm tra số vé; tra trực tiếp mã trong `_trip_by_id`; kiểm tra số chỗ rồi cập nhật tại chỗ.

- Số chuyến bị xét mỗi lần tìm: chỉ k chuyến thuộc tuyến cần tìm (không phải toàn bộ n chuyến).
- Số chuyến bị xét mỗi lần giữ chỗ: 1 lần tra dict trung bình O(1).
- Độ phức tạp: tìm O(k), giữ chỗ trung bình O(1); bộ nhớ O(n + số tuyến).

## 4. So sánh

| Tiêu chí | SearchV1 | SearchV2 |
|---|---|---|
| Tốc độ | Chậm dần khi n tăng; mỗi thao tác có thể quét n chuyến | Nhanh; tìm theo nhóm tuyến, giữ chỗ tra dict |
| Bộ nhớ | Thấp, một list | Cao hơn do có thêm chỉ mục |
| Độ dễ đọc | Rất dễ hiểu, phù hợp học thuật nhập môn | Cần hiểu dict và chỉ mục |
| Dễ bảo trì | Dễ với dữ liệu nhỏ; logic quét đơn giản | Tốt khi hệ thống lớn nếu luôn cập nhật đồng bộ hai dict |
| Phù hợp bối cảnh | Dữ liệu nhỏ, ít truy vấn | Hệ thống nhiều chuyến và lượng tìm/giữ chỗ lớn |

### Số đo benchmark

Chạy `python main.py`, chọn chức năng 4 để đo trên máy đang chạy. Bảng in ra từ chương trình là số đo thực tế, không nên dùng số liệu minh họa của đề làm kết quả máy cá nhân.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 2.000 | 164.2 | 6.2 |
| 4.000 | 662.2 | 12.9 |
| 8.000 | 2867.2 | 28.8 |

**Môi trường đo trong phiên thực thi:** Python 3.13; thời gian có thể khác tùy CPU, tải hệ thống và phiên bản Python.

**Kết luận:** chọn SearchV2 cho vận hành thực tế vì khối lượng tìm và giữ chỗ lớn. SearchV1 vẫn được giữ làm phương án đối chứng, cùng giao diện và cùng kết quả nghiệp vụ để benchmark công bằng.

## 5. Luồng chương trình

1. Tạo quầy mẫu bằng `make_station(SearchV1)`.
2. In menu chính và đọc lựa chọn.
3. Với tìm kiếm, đọc hai điểm và gọi `find_message()`.
4. Với giữ chỗ, đọc mã và số vé, gọi `book_ticket()`; bắt `ValueError` và in tiền tố `Lỗi:`.
5. Với đổi giải pháp, hiện menu phụ; gọi `switch()` để chuyển dữ liệu từ `snapshot()` sang lớp được chọn.
6. Với đo, gọi `benchmark((2000, 4000, 8000))` và in bảng.
7. Với thoát, in lời chào tạm biệt và kết thúc.

## 6. Kiểm thử và chạy

```powershell
python kiem_tra.py
python main.py
```

Bộ kiểm tra gồm năm nhóm: nghiệp vụ và thông báo lỗi; so sánh kết quả trên dữ liệu ngẫu nhiên; đổi giải pháp không mất số chỗ; workload 100.000 chuyến trong 2 giây và kiểm tra không quét list ở `SearchV2.find/book`; chạy CLI với chuỗi nhập gồm cả dữ liệu sai.
