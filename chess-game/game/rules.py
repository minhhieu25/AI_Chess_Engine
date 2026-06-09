"""
Các luật chơi cờ tướng
"""
from game.piece import PieceType, PieceColor
from game.board import Board

class GameRules:
    """Kiểm tra các nước đi hợp lệ theo luật cờ tướng"""
    
    def __init__(self, board: Board):
        self.board = board
    
    def is_valid_move(self, from_row: int, from_col: int, to_row: int, to_col: int, ignore_self_check: bool = False) -> bool:
        """Kiểm tra nước đi có hợp lệ không.

        Nếu `ignore_self_check` là True thì không kiểm tra xem nước đi có khiến
        tướng bên thực hiện bị chiếu hay không (dùng cho việc phát hiện chiếu).
        """
        
        # Kiểm tra vị trí có trong bàn cờ
        if not (0 <= from_row < 10 and 0 <= from_col < 9 and 
                0 <= to_row < 10 and 0 <= to_col < 9):
            return False
        
        # Kiểm tra có quân cờ tại vị trí xuất phát
        piece = self.board.get_piece(from_row, from_col)
        if piece is None:
            return False
        
        # Không thể chụp quân của chính mình
        target = self.board.get_piece(to_row, to_col)
        if target and target.color == piece.color:
            return False
        
        # Kiểm tra theo loại quân cờ
        if piece.type == PieceType.SOLDIER:
            return self._is_valid_soldier_move(piece, from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.ADVISOR:
            return self._is_valid_advisor_move(piece, from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.ELEPHANT:
            return self._is_valid_elephant_move(from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.HORSE:
            return self._is_valid_horse_move(from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.CHARIOT:
            return self._is_valid_chariot_move(from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.CANNON:
            return self._is_valid_cannon_move(from_row, from_col, to_row, to_col)
        elif piece.type == PieceType.KING:
            valid = self._is_valid_king_move(piece, from_row, from_col, to_row, to_col)
        else:
            return False
        
        # Nếu nước đi hợp lệ theo từng loại quân, còn cần đảm bảo không tự chiếu tướng
        if valid and not ignore_self_check:
            if self._would_cause_self_check(from_row, from_col, to_row, to_col, piece.color):
                return False
        return valid
    
    def _is_valid_soldier_move(self, piece, from_row: int, from_col: int, 
                              to_row: int, to_col: int) -> bool:
        """Tốt: Trước khi qua sông di chuyển 1 bước về phía trước"""
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Tốt chỉ di chuyển 1 bước
        if row_diff + col_diff != 1:
            return False
        
        if piece.color == PieceColor.RED:
            # Tốt đỏ: chưa qua sông (row < 5), chỉ đi lên
            if from_row < 5:
                return to_row == from_row - 1 and to_col == from_col
            # Tốt đỏ: đã qua sông, đi lên, trái, phải
            else:
                return (to_row == from_row - 1 or 
                       (to_row == from_row and abs(to_col - from_col) == 1))
        else:
            # Tốt đen: chưa qua sông (row > 4), chỉ đi xuống
            if from_row > 4:
                return to_row == from_row + 1 and to_col == from_col
            # Tốt đen: đã qua sông, đi xuống, trái, phải
            else:
                return (to_row == from_row + 1 or 
                       (to_row == from_row and abs(to_col - from_col) == 1))
    
    def _is_valid_advisor_move(self, piece, from_row: int, from_col: int, 
                              to_row: int, to_col: int) -> bool:
        """Sĩ: Di chuyển 1 bước theo đường chéo, phải ở trong cung"""
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Sĩ di chuyển chéo 1 bước
        if row_diff != 1 or col_diff != 1:
            return False
        
        # Kiểm tra cung
        if piece.color == PieceColor.RED:
            # Cung đỏ: 7-9, 3-5
            return (7 <= to_row <= 9 and 3 <= to_col <= 5)
        else:
            # Cung đen: 0-2, 3-5
            return (0 <= to_row <= 2 and 3 <= to_col <= 5)
    
    def _is_valid_elephant_move(self, from_row: int, from_col: int, 
                               to_row: int, to_col: int) -> bool:
        """Tượng: Di chuyển 2 bước theo đường chéo, không qua sông"""
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Tượng di chuyển chéo 2 bước
        if row_diff != 2 or col_diff != 2:
            return False
        
        # Kiểm tra mắt tượng
        mid_row = (from_row + to_row) // 2
        mid_col = (from_col + to_col) // 2
        if self.board.get_piece(mid_row, mid_col) is not None:
            return False
        
        # Tượng không qua sông (hàng 4)
        return (from_row <= 4 and to_row <= 4) or (from_row > 4 and to_row > 4)
    
    def _is_valid_horse_move(self, from_row: int, from_col: int, 
                            to_row: int, to_col: int) -> bool:
        """Mã: Di chuyển hình chữ L, không nhảy được"""
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Hình chữ L: 2 bước theo 1 hướng, 1 bước theo hướng vuông góc
        if not ((row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)):
            return False
        
        # Kiểm tra chân mã
        if row_diff == 2:  # Mã đi theo hàng
            mid_row = (from_row + to_row) // 2
            if self.board.get_piece(mid_row, from_col) is not None:
                return False
        else:  # Mã đi theo cột
            mid_col = (from_col + to_col) // 2
            if self.board.get_piece(from_row, mid_col) is not None:
                return False
        
        return True
    
    def _is_valid_chariot_move(self, from_row: int, from_col: int, 
                              to_row: int, to_col: int) -> bool:
        """Xe: Di chuyển theo hàng hoặc cột, không vượt qua quân khác"""
        # Xe phải di chuyển theo hàng hoặc cột
        if from_row != to_row and from_col != to_col:
            return False
        
        if from_row == to_row:  # Di chuyển theo cột
            start = min(from_col, to_col) + 1
            end = max(from_col, to_col)
            for col in range(start, end):
                if self.board.get_piece(from_row, col) is not None:
                    return False
        else:  # Di chuyển theo hàng
            start = min(from_row, to_row) + 1
            end = max(from_row, to_row)
            for row in range(start, end):
                if self.board.get_piece(row, from_col) is not None:
                    return False
        
        return True
    
    def _is_valid_cannon_move(self, from_row: int, from_col: int, 
                             to_row: int, to_col: int) -> bool:
        """Pháo: Như xe nhưng chụp quân phải nhảy qua quân khác"""
        # Pháo phải di chuyển theo hàng hoặc cột
        if from_row != to_row and from_col != to_col:
            return False
        
        target = self.board.get_piece(to_row, to_col)
        pieces_between = 0
        
        if from_row == to_row:  # Di chuyển theo cột
            start = min(from_col, to_col) + 1
            end = max(from_col, to_col)
            for col in range(start, end):
                if self.board.get_piece(from_row, col) is not None:
                    pieces_between += 1
        else:  # Di chuyển theo hàng
            start = min(from_row, to_row) + 1
            end = max(from_row, to_row)
            for row in range(start, end):
                if self.board.get_piece(row, from_col) is not None:
                    pieces_between += 1
        
        # Nếu không có quân ở giữa: di chuyển tự do
        # Nếu có quân ở giữa: phải chụp quân (target != None)
        if pieces_between == 0:
            return target is None
        elif pieces_between == 1:
            return target is not None
        else:
            return False
    
    def _is_valid_king_move(self, piece, from_row: int, from_col: int, 
                           to_row: int, to_col: int) -> bool:
        """Vua: Di chuyển 1 bước, phải ở trong cung"""
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # Vua di chuyển 1 bước
        if row_diff + col_diff != 1:
            return False
        
        # Kiểm tra cung
        if piece.color == PieceColor.RED:
            # Cung đỏ: 7-9, 3-5
            return (7 <= to_row <= 9 and 3 <= to_col <= 5)
        else:
            # Cung đen: 0-2, 3-5
            return (0 <= to_row <= 2 and 3 <= to_col <= 5)

    # kiểm tra chiếu tướng 
    def is_in_check(self, color: PieceColor) -> bool:
        """Xác định xem tướng của `color` có đang bị chiếu hay không.

        Phương thức này có thể gọi từ bên ngoài; nó chỉ nhận màu và trả về
        True khi có một quân đối phương hợp lệ tấn công vị trí tướng.
        """
        return self._is_in_check(color)

    def _is_in_check(self, color: PieceColor) -> bool:
        """Nội bộ: phiên bản không public của kiểm tra chiếu."""
        # tìm tướng
        king_row = king_col = None
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                p = self.board.get_piece(r, c)
                if p and p.type == PieceType.KING and p.color == color:
                    king_row, king_col = r, c
                    break
            if king_row is not None:
                break

        if king_row is None:
            # không tìm thấy tướng (đã bị ăn), coi như không chiếu
            return False

        # kiểm tra mọi quân đối phương có thể tấn công vị trí tướng
        for r in range(self.board.rows):
            for c in range(self.board.cols):
                p = self.board.get_piece(r, c)
                if p and p.color != color:
                    # dùng phép kiểm tra di chuyển hiện có, bỏ qua kiểm tra tự chiếu
                    # (chúng ta chỉ muốn biết cấu trúc di chuyển có thể tấn công tướng)
                    if self.is_valid_move(r, c, king_row, king_col, ignore_self_check=True):
                        return True
        return False

    def _would_cause_self_check(self, from_row: int, from_col: int,
                                to_row: int, to_col: int,
                                color: PieceColor) -> bool:
        """Sau khi đi từ -> đến, tướng `color` có bị chiếu không?"""
        # lưu lại trạng thái ban đầu
        moving = self.board.get_piece(from_row, from_col)
        target = self.board.get_piece(to_row, to_col)

        # thực hiện nước đi tạm
        self.board.board[to_row][to_col] = moving
        self.board.board[from_row][from_col] = None

        in_check = self._is_in_check(color)

        # hoàn nguyên
        self.board.board[from_row][from_col] = moving
        self.board.board[to_row][to_col] = target
        return in_check
