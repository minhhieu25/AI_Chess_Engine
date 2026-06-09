"""
Lớp quản lý bàn cờ tướng
"""
from game.piece import Piece, PieceType, PieceColor

class Board:
    """Bàn cờ tướng 10x9"""
    
    def __init__(self):
        self.rows = 10  # Hàng
        self.cols = 9   # Cột
        self.board = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        self.setup_pieces()
    
    def setup_pieces(self):
        """Sắp xếp các quân cờ vị trí ban đầu"""
        # Sắp xếp quân đỏ (hàng dưới, từ hàng 7-9)
        # Xe - Mã - Tượng - Sĩ - Vua - Sĩ - Tượng - Mã - Xe
        self.board[9][0] = Piece(PieceType.CHARIOT, PieceColor.RED)
        self.board[9][1] = Piece(PieceType.HORSE, PieceColor.RED)
        self.board[9][2] = Piece(PieceType.ELEPHANT, PieceColor.RED)
        self.board[9][3] = Piece(PieceType.ADVISOR, PieceColor.RED)
        self.board[9][4] = Piece(PieceType.KING, PieceColor.RED)
        self.board[9][5] = Piece(PieceType.ADVISOR, PieceColor.RED)
        self.board[9][6] = Piece(PieceType.ELEPHANT, PieceColor.RED)
        self.board[9][7] = Piece(PieceType.HORSE, PieceColor.RED)
        self.board[9][8] = Piece(PieceType.CHARIOT, PieceColor.RED)
        
        # Pháo đỏ
        self.board[7][1] = Piece(PieceType.CANNON, PieceColor.RED)
        self.board[7][7] = Piece(PieceType.CANNON, PieceColor.RED)
        
        # Tốt đỏ
        self.board[6][0] = Piece(PieceType.SOLDIER, PieceColor.RED)
        self.board[6][2] = Piece(PieceType.SOLDIER, PieceColor.RED)
        self.board[6][4] = Piece(PieceType.SOLDIER, PieceColor.RED)
        self.board[6][6] = Piece(PieceType.SOLDIER, PieceColor.RED)
        self.board[6][8] = Piece(PieceType.SOLDIER, PieceColor.RED)
        
        # Sắp xếp quân đen (hàng trên, từ hàng 0-2)
        # Xe - Mã - Tượng - Sĩ - Vua - Sĩ - Tượng - Mã - Xe
        self.board[0][0] = Piece(PieceType.CHARIOT, PieceColor.BLACK)
        self.board[0][1] = Piece(PieceType.HORSE, PieceColor.BLACK)
        self.board[0][2] = Piece(PieceType.ELEPHANT, PieceColor.BLACK)
        self.board[0][3] = Piece(PieceType.ADVISOR, PieceColor.BLACK)
        self.board[0][4] = Piece(PieceType.KING, PieceColor.BLACK)
        self.board[0][5] = Piece(PieceType.ADVISOR, PieceColor.BLACK)
        self.board[0][6] = Piece(PieceType.ELEPHANT, PieceColor.BLACK)
        self.board[0][7] = Piece(PieceType.HORSE, PieceColor.BLACK)
        self.board[0][8] = Piece(PieceType.CHARIOT, PieceColor.BLACK)
        
        # Pháo đen
        self.board[2][1] = Piece(PieceType.CANNON, PieceColor.BLACK)
        self.board[2][7] = Piece(PieceType.CANNON, PieceColor.BLACK)
        
        # Tốt đen
        self.board[3][0] = Piece(PieceType.SOLDIER, PieceColor.BLACK)
        self.board[3][2] = Piece(PieceType.SOLDIER, PieceColor.BLACK)
        self.board[3][4] = Piece(PieceType.SOLDIER, PieceColor.BLACK)
        self.board[3][6] = Piece(PieceType.SOLDIER, PieceColor.BLACK)
        self.board[3][8] = Piece(PieceType.SOLDIER, PieceColor.BLACK)
    
    def get_piece(self, row: int, col: int) -> Piece:
        """Lấy quân cờ tại vị trí (row, col)"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.board[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Piece):
        """Đặt quân cờ tại vị trí (row, col)"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.board[row][col] = piece
    
    def move_piece(self, from_row: int, from_col: int, to_row: int, to_col: int) -> bool:
        """Di chuyển quân cờ"""
        piece = self.get_piece(from_row, from_col)
        if piece:
            self.board[to_row][to_col] = piece
            self.board[from_row][from_col] = None
            piece.moved = True
            return True
        return False
    
    def display(self):
        """Hiển thị bàn cờ"""
        print("  0 1 2 3 4 5 6 7 8")
        for i, row in enumerate(self.board):
            print(f"{i} ", end="")
            for piece in row:
                if piece:
                    print(f"{str(piece):2}", end=" ")
                else:
                    print(" .", end=" ")
            print()
