"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def _comes_before(a, b):
    """Trả True nếu shop a đứng trước shop b (điểm cao hơn; bằng điểm thì mã nhỏ hơn)."""
    return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])


def _is_valid_rating(rating):
    """Kiểm tra điểm là số thực/nguyên (không phải bool) nằm trong [0, 5]."""
    return not isinstance(rating, bool) and isinstance(rating, (int, float)) and 0 <= rating <= 5


class SellerRanking:
    def __init__(self):
        self._board = []
        self._pos = {}

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        if code in self._pos:
            return f"Shop đã có: {code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"

        entry = (code, rating)
        idx = len(self._board)
        self._board.append(entry)
        while idx > 0 and _comes_before(entry, self._board[idx - 1]):
            shifted = self._board[idx - 1]
            self._board[idx] = shifted
            self._pos[shifted[0]] = idx
            idx -= 1
        self._board[idx] = entry
        self._pos[code] = idx
        return f"Đã thêm {code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        code = normalize(code)
        if code not in self._pos:
            return f"Không có shop {code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"

        idx = self._pos[code]
        old_rating = self._board[idx][1]
        entry = (code, rating)

        while idx > 0 and _comes_before(entry, self._board[idx - 1]):
            shifted = self._board[idx - 1]
            self._board[idx] = shifted
            self._pos[shifted[0]] = idx
            idx -= 1
        while idx + 1 < len(self._board) and _comes_before(self._board[idx + 1], entry):
            shifted = self._board[idx + 1]
            self._board[idx] = shifted
            self._pos[shifted[0]] = idx
            idx += 1

        self._board[idx] = entry
        self._pos[code] = idx
        return f"Đã cập nhật {code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        return [f"{i + 1}. {code} {rating} sao" for i, (code, rating) in enumerate(self._board[:k])]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        code = normalize(code)
        if code not in self._pos:
            return f"Không có shop {code}"
        return f"{code} đứng thứ {self._pos[code] + 1}/{len(self._board)}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
