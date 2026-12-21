"""Tìm và giữ chỗ vé xe khách theo tuyến cho Vexere, hai giải pháp cùng giao diện."""
import random
import timeit


def route_key(origin, dest):
    """Có sẵn. Khóa tuyến: tên điểm bỏ khoảng trắng hai đầu, chữ thường."""
    return (origin.strip().lower(), dest.strip().lower())


class SearchV1:
    """Giải pháp 1. Lỗi: "Không có chuyến <MÃ>", "Chuyến <MÃ> chỉ còn <k> chỗ", "Số vé phải từ 1 đến 5"."""
    def __init__(self, trips):
        self._trips = [[t[0], route_key(t[1], t[2]), t[3]] for t in trips]

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        key = route_key(origin, dest)
        return [(trip_id, seats) for trip_id, route, seats in self._trips
                if route == key and seats > 0]

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        if not isinstance(qty, int) or not 1 <= qty <= 5:
            raise ValueError("Số vé phải từ 1 đến 5")
        normalized_id = trip_id.strip().upper()
        for trip in self._trips:
            if trip[0] == normalized_id:
                if trip[2] < qty:
                    raise ValueError(f"Chuyến {normalized_id} chỉ còn {trip[2]} chỗ")
                trip[2] -= qty
                return trip[2]
        raise ValueError(f"Không có chuyến {normalized_id}")

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        return [(trip_id, route[0], route[1], seats)
                for trip_id, route, seats in self._trips]


class SearchV2:
    """Giải pháp 2: cùng giao diện và thông báo với SearchV1."""

    def __init__(self, trips):
        # Chỉ mục tuyến giữ thứ tự chuyến; bảng mã chuyến hỗ trợ giữ chỗ O(1).
        self._trip_by_id = {}
        self._route_index = {}
        self._order = {}
        for position, (trip_id, origin, dest, seats) in enumerate(trips):
            normalized_id = trip_id.strip().upper()
            route = route_key(origin, dest)
            self._trip_by_id[normalized_id] = [route, seats]
            self._order[normalized_id] = position
            self._route_index.setdefault(route, []).append(normalized_id)

    def find(self, origin, dest):
        """List (mã chuyến, số chỗ) còn chỗ của tuyến, theo thứ tự chuyến."""
        route_ids = self._route_index.get(route_key(origin, dest), ())
        return [(trip_id, self._trip_by_id[trip_id][1])
                for trip_id in route_ids if self._trip_by_id[trip_id][1] > 0]

    def book(self, trip_id, qty):
        """Giữ qty chỗ; trả số chỗ còn lại."""
        if not isinstance(qty, int) or not 1 <= qty <= 5:
            raise ValueError("Số vé phải từ 1 đến 5")
        normalized_id = trip_id.strip().upper()
        trip = self._trip_by_id.get(normalized_id)
        if trip is None:
            raise ValueError(f"Không có chuyến {normalized_id}")
        if trip[1] < qty:
            raise ValueError(f"Chuyến {normalized_id} chỉ còn {trip[1]} chỗ")
        trip[1] -= qty
        return trip[1]

    def snapshot(self):
        """List (mã, điểm đi, điểm đến, số chỗ) theo thứ tự chuyến (tên điểm ở dạng khóa)."""
        result = []
        for route, trip_ids in self._route_index.items():
            for trip_id in trip_ids:
                result.append((trip_id, route[0], route[1], self._trip_by_id[trip_id][1]))
        # Giữ thứ tự ban đầu toàn cục bằng chỉ số thứ tự được tạo trong bảng tuyến.
        return sorted(result, key=lambda item: self._order[item[0]]) if hasattr(self, "_order") else result


class Station:
    """Có sẵn. Quầy bán vé: đối tượng tìm kiếm đang dùng."""
    def __init__(self, search):
        self.search = search


def make_station(cls=SearchV1):
    """Có sẵn. Dữ liệu mẫu: 6 chuyến."""
    return Station(cls([("VX101", "Hà Nội", "Sa Pa", 4), ("VX102", "Hà Nội", "Hải Phòng", 20), ("VX103", "hà nội ", "Sa Pa", 0),
                        ("VX104", "Hà Nội", "Sa Pa", 12), ("VX105", "Sa Pa", "Hà Nội", 9), ("VX106", "Hà Nội", "Ninh Bình", 2)]))


def find_message(station, origin, dest):
    """Dòng kết quả tìm chuyến."""
    found = station.search.find(origin, dest)
    if not found:
        return f"Không có chuyến còn chỗ từ {origin.strip()} đến {dest.strip()}"
    return "Còn chỗ: " + ", ".join(f"{trip_id} ({seats} chỗ)" for trip_id, seats in found)


def book_ticket(station, trip_text, qty_text):
    """Giữ chỗ từ dữ liệu nhập; trả (mã chuyến, số chỗ còn)."""
    try:
        qty = int(qty_text)
    except (TypeError, ValueError):
        raise ValueError("Số vé phải từ 1 đến 5")
    if not 1 <= qty <= 5:
        raise ValueError("Số vé phải từ 1 đến 5")
    trip_id = trip_text.strip().upper()
    remaining = station.search.book(trip_id, qty)
    return trip_id, remaining


def switch(station, cls):
    """Đổi giải pháp, giữ nguyên chuyến và số chỗ."""
    current = station.search.snapshot()
    trips = [(trip_id, origin, dest, seats)
             for trip_id, origin, dest, seats in current]
    station.search = cls(trips)


def workload(cls, n):
    """Có sẵn. n chuyến trên n // 10 tuyến; n lần tìm và n lần giữ chỗ."""
    rng = random.Random(7)
    trips = [("T%06d" % i, "A%d" % (i % (n // 10)), "B", 50) for i in range(n)]
    s = cls(trips)
    for i in range(n):
        s.find("A%d" % rng.randrange(n // 10), "B")
        s.book("T%06d" % rng.randrange(n), 1)


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    results = []
    for n in sizes:
        v1_ms = timeit.timeit(lambda: workload(SearchV1, n), number=1) * 1000
        v2_ms = timeit.timeit(lambda: workload(SearchV2, n), number=1) * 1000
        results.append((n, v1_ms, v2_ms))
    return results
