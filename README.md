# Chess Game (Cờ Tướng)

Ứng dụng đánh cờ tướng với Python (Flask web app)

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
python app.py
```

## Cấu trúc thư mục

- `game/` - Logic game, bàn cờ, luật chơi
- `ai/` - Công cụ AI cho máy tính
- `static/` - CSS, JavaScript
- 'templates/' - HTML
- `app.py` - Điểm vào ứng dụng


## Cách chơi

1. Bàn cờ 10x9
2. Bạn luôn chơi với máy tính, không còn chế độ hai người.
3. Máy tính có thể chơi quân Đen hoặc Đỏ, bạn chọn trước khi bắt đầu.
4. Nhập nước đi theo định dạng: `from_row from_col to_row to_col`
5. Ví dụ: `9 0 7 1` - Di chuyển xe đỏ từ (9,0) đến (7,1)

## Các quân cờ

- Tốt (T): Di chuyển 1 bước
- Sĩ (S): Di chuyển chéo trong cung
- Tượng (E): Di chuyển 2 bước chéo
- Mã (H): Di chuyển hình chữ L
- Xe (C): Di chuyển theo hàng/cột
- Pháo (P): Như xe nhưng chụp phải nhảy
- Vua (K): Di chuyển 1 bước trong cung
