"""
Định nghĩa các quân cờ tướng
"""
from enum import Enum

class PieceType(Enum):
    """Loại quân cờ"""
    SOLDIER = "Tốt"       # Tốt
    ADVISOR = "Sĩ"        # Sĩ
    ELEPHANT = "Tượng"    # Tượng
    HORSE = "Mã"          # Mã
    CHARIOT = "Xe"        # Xe
    CANNON = "Pháo"       # Pháo
    KING = "Vua"          # Vua

class PieceColor(Enum):
    """Màu quân cờ"""
    RED = "Đỏ"      # Bên Đỏ (quân)
    BLACK = "Đen"   # Bên Đen (tướng)

class Piece:
    """Lớp đại diện một quân cờ"""
    
    def __init__(self, piece_type: PieceType, color: PieceColor):
        self.type = piece_type
        self.color = color
        self.moved = False
    
    def __repr__(self):
        return f"{self.color.value} {self.type.value}"
    
    def __str__(self):
        # Chỉ hiển thị tên quân cờ
        return self.type.value
