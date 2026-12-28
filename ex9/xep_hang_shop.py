"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def is_valid_rating(rating):
    """Điểm hợp lệ nằm trong đoạn từ 0 đến 5."""
    return 0 <= rating <= 5


def ranks_before(first, second):
    """Cặp (mã, điểm) first có đứng trước second không."""
    first_code, first_rating = first
    second_code, second_rating = second
    if first_rating != second_rating:
        return first_rating > second_rating
    return first_code < second_code


class SellerRanking:
    def __init__(self):
        # Tự chọn các thuộc tính lưu bảng xếp hạng (không dùng sort(), sorted()).
        self._board = []    # list (mã, điểm), luôn ở trạng thái đã xếp
        self._ratings = {}  # mã -> điểm, kiểm tra "đã có" trong O(1) trung bình

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        if not is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if code in self._ratings:
            return f"Shop đã có: {code}"
        self._place(code, rating)
        return f"Đã thêm {code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        code = normalize(code)
        if not is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if code not in self._ratings:
            return f"Không có shop {code}"
        old_rating = self._ratings[code]
        # Bỏ bản cũ trước khi chèn lại để shop không xuất hiện hai lần.
        self._remove(code)
        self._place(code, rating)
        return f"Đã cập nhật {code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        # Bảng đã xếp sẵn nên chỉ đọc tối đa k dòng đầu: O(min(k, n)).
        return [
            f"{position}. {code} {rating} sao"
            for position, (code, rating) in enumerate(self._board[:max(k, 0)], start=1)
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        code = normalize(code)
        if code not in self._ratings:
            return f"Không có shop {code}"
        return f"{code} đứng thứ {self._index_of(code) + 1}/{len(self._board)}"

    def _index_of(self, code):
        """Vị trí (từ 0) của một shop chắc chắn đang có trong bảng: O(n)."""
        for index, (board_code, _) in enumerate(self._board):
            if board_code == code:
                return index

    def _place(self, code, rating):
        """Một lượt Insertion sort: chèn shop chưa có vào đúng chỗ, O(n)."""
        entry = (code, rating)
        self._board.append(entry)
        index = len(self._board) - 1
        # Chỉ dời những shop đứng sau shop mới, không xếp lại cả bảng.
        while index > 0 and ranks_before(entry, self._board[index - 1]):
            self._board[index] = self._board[index - 1]
            index -= 1
        self._board[index] = entry
        self._ratings[code] = rating

    def _remove(self, code):
        """Bỏ shop khỏi bảng, dồn các shop phía sau lên một ô: O(n)."""
        for index in range(self._index_of(code), len(self._board) - 1):
            self._board[index] = self._board[index + 1]
        self._board.pop()
        del self._ratings[code]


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