# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `add(code, rating)` | `code`: `str`, `rating`: `int` hoặc `float` | Chuẩn hóa `code = normalize(code)`, chèn giữ đúng thứ tự bảng xếp hạng; trả `"Đã thêm <MÃ>: <rating> sao"` | Mã không đúng dạng `SL` + 3 chữ số → `"Mã không hợp lệ: <MÃ>"`; shop đã có (kể cả khác hoa thường/khoảng trắng) → `"Shop đã có: <MÃ>"`; `rating` là `bool`, không phải số hoặc ngoài `[0, 5]` → `"Điểm không hợp lệ: <rating>"` |
| `update(code, rating)` | `code`: `str`, `rating`: `int` hoặc `float` | Cập nhật điểm và dịch shop về đúng vị trí mới trên bảng; trả `"Đã cập nhật <MÃ>: <cũ> -> <mới> sao"` | Shop chưa có trong bảng → `"Không có shop <MÃ>"`; điểm không hợp lệ → `"Điểm không hợp lệ: <rating>"` |
| `top(k)` | `k`: `int` | `list[str]` gồm tối đa `k` dòng đầu bảng dạng `"<i>. <MÃ> <rating> sao"` | `k <= 0` hoặc bảng rỗng → `[]`; `k > len(_board)` → trả toàn bộ bảng hiện có |
| `rank_of(code)` | `code`: `str` | `"<MÃ> đứng thứ <hạng>/<tổng>"` (hạng tính từ `1`, tra qua `_pos` trong $O(1)$) | Shop không có trong bảng → `"Không có shop <MÃ>"` |

## 2. Thiết kế dữ liệu và hàm so sánh

Không dùng `sort()` hay `sorted()`, `SellerRanking` duy trì hai cấu trúc đồng bộ:
- `self._board: list[tuple[str, int | float]]` — lưu danh sách `(code, rating)` luôn ở trạng thái **đã sắp xếp đúng thứ tự xếp hạng**.
- `self._pos: dict[str, int]` — ánh xạ `code -> chỉ số 0-based` hiện tại của shop trong `self._board`, giúp kiểm tra trùng lặp, tìm vị trí trong `update()` và trả thứ hạng trong `rank_of()` ở $O(1)$ trung bình.

Hàm so sánh `_comes_before(a, b)`:
```python
def _comes_before(a, b):
    return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])
```
- Shop điểm **cao hơn** đứng trước (`a[1] > b[1]`).
- Nếu bằng điểm (`a[1] == b[1]`), shop có **mã nhỏ hơn** theo thứ tự từ điển đứng trước (`a[0] < b[0]`).

## 3. Giải thuật update từng bước và lưu đồ

Các bước của `update(code, rating)`:
1. Chuẩn hóa `code = normalize(code)`.
2. Nếu `code not in self._pos` → trả `"Không có shop <MÃ>"`.
3. Nếu không phải điểm hợp lệ trong `[0, 5]` (hoặc là `bool`) → trả `"Điểm không hợp lệ: <rating>"`.
4. Lấy `idx = self._pos[code]`, `old_rating = self._board[idx][1]`, tạo `entry = (code, rating)`.
5. Dịch **sang trái** (thăng hạng): khi `idx > 0` và `_comes_before(entry, self._board[idx - 1])`, kéo phần tử trái sang `idx`, cập nhật `_pos` cho phần tử vừa dịch và giảm `idx -= 1`.
6. Dịch **sang phải** (hạ hạng): khi `idx + 1 < len(_board)` và `_comes_before(self._board[idx + 1], entry)`, kéo phần tử phải sang `idx`, cập nhật `_pos` cho phần tử vừa dịch và tăng `idx += 1`.
7. Đặt `self._board[idx] = entry`, cập nhật `self._pos[code] = idx` và trả `"Đã cập nhật <MÃ>: <old_rating> -> <rating> sao"`.

```text
[Bắt đầu update(code, rating)]
              │
              ▼
  Chuẩn hóa code; kiểm tra tồn tại & rating ∈ [0, 5]
              │
      (Sai) ──┴──► Trả thông báo lỗi
              │ (Hợp lệ)
              ▼
  idx = _pos[code]; entry = (code, rating)
              │
              ▼
  Khi idx > 0 và _comes_before(entry, _board[idx - 1]):
      dịch phần tử (idx - 1) -> idx, cập nhật _pos, idx -= 1
              │
              ▼
  Khi idx + 1 < n và _comes_before(_board[idx + 1], entry):
      dịch phần tử (idx + 1) -> idx, cập nhật _pos, idx += 1
              │
              ▼
  _board[idx] = entry; _pos[code] = idx
  Trả "Đã cập nhật code: old -> new sao"
```

## 4. Chạy tay bảy lệnh add

| Lệnh | Thông báo | Bảng sau lệnh |
| --- | --- | --- |
| `add("SL101", 4.6)` | `"Đã thêm SL101: 4.6 sao"` | `[(SL101, 4.6)]` |
| `add("SL102", 4.9)` | `"Đã thêm SL102: 4.9 sao"` | `[(SL102, 4.9), (SL101, 4.6)]` |
| `add(" sl103 ", 4.6)` | `"Đã thêm SL103: 4.6 sao"` | `[(SL102, 4.9), (SL101, 4.6), (SL103, 4.6)]` |
| `add("SL1A4", 4.0)` | `"Mã không hợp lệ: SL1A4"` | `[(SL102, 4.9), (SL101, 4.6), (SL103, 4.6)]` |
| `add("SL104", 5.3)` | `"Điểm không hợp lệ: 5.3"` | `[(SL102, 4.9), (SL101, 4.6), (SL103, 4.6)]` |
| `add("SL101", 3.0)` | `"Shop đã có: SL101"` | `[(SL102, 4.9), (SL101, 4.6), (SL103, 4.6)]` |
| `add("SL105", 3.8)` | `"Đã thêm SL105: 3.8 sao"` | `[(SL102, 4.9), (SL101, 4.6), (SL103, 4.6), (SL105, 3.8)]` |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
| --- | --- | --- |
| Thêm `SL101 (4.6)`, `SL102 (4.9)` rồi `top(2)` | `["1. SL102 4.9 sao", "2. SL101 4.6 sao"]` | `test_thong_bao_va_thu_tu` PASSED |
| Thêm trùng `" sl101 "`, mã sai `SL1A4`/`SL10`, điểm sai `5.3`/`-1` | Báo đúng lỗi và giữ nguyên bảng | `test_ma_va_diem_khong_hop_le_trung` PASSED |
| `SL109 (4.6)`, `SL101 (4.6)`, `SL105 (4.6)` | Thứ tự `SL101`, `SL105`, `SL109` | `test_cung_diem_ma_nho_truoc` PASSED |
| `update` tăng/giảm điểm, shop không tồn tại, điểm `7` | Cập nhật đúng vị trí & `_pos`; báo lỗi đúng | `test_cap_nhat_doi_vi_tri` PASSED |
| `top(0)`, `top(-3)`, bảng rỗng `top(5)`, `rank_of("SL777")` | `[]`, `[]`, `[]`, `"Không có shop SL777"` | `test_k_bien` PASSED |
| `1.000` shop và `2.000` lần `update` ngẫu nhiên | Xong `< 3s`, khớp `sorted(..., key=(-r, c))[:5]` | `test_2000_shop_va_2000_cap_nhat` PASSED (cả 6 test `pytest` chạy trong `0.56s`) |
| Kịch bản `__main__` (`python xep_hang_shop.py`) | Đúng thông báo, `top(3)`, `rank_of`, `[] 4` | Khớp hoàn toàn |

## 6. Độ phức tạp

Gọi $n$ là số shop hiện có trong bảng xếp hạng:

| Phương thức | Thời gian | Bộ nhớ phụ |
| --- | --- | --- |
| `add(code, rating)` | $O(n)$ trường hợp xấu nhất (chèn đầu bảng theo kiểu insertion sort); tốt nhất $O(1)$ khi chèn cuối | $O(1)$ cho mỗi lần gọi (tổng lưu trữ `O(n)`) |
| `update(code, rating)` | $O(n)$ trường hợp xấu nhất (dịch tối đa $n - 1$ ô và cập nhật `_pos`); $O(1)$ nếu hạng không đổi | $O(1)$ |
| `top(k)` | $O(\min(k, n))$ | $O(\min(k, n))$ để tạo list kết quả |
| `rank_of(code)` | $O(1)$ trung bình (tra `dict` `_pos`) | $O(1)$ |
