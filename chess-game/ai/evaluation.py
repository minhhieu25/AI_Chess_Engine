"""
Hàm đánh giá vị trí trò chơi cờ tướng
"""
from game.piece import PieceType, PieceColor

class Evaluator:
    """Đánh giá vị trí bàn cờ"""
    
    # Điểm giá trị các quân cờ
    PIECE_VALUES = {
        PieceType.SOLDIER: 2,
        PieceType.ADVISOR: 2,
        PieceType.ELEPHANT: 2,
        PieceType.HORSE: 3,
        PieceType.CHARIOT: 5,
        PieceType.CANNON: 4.5,
        PieceType.KING: 1000  
    }
    
    # Bảng vị trí (position table) - thưởng/phạt dựa trên vị trí
    POSITION_TABLES = {
        PieceType.SOLDIER: [
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 1, 1, 0, 0, 0],
            [0, 0, 0, 2, 2, 2, 0, 0, 0],
            [0, 1, 1, 2, 2, 2, 1, 1, 0],
            [0, 2, 2, 2, 2, 2, 2, 2, 0],
            [0, 2, 2, 2, 2, 2, 2, 2, 0],
            [0, 2, 2, 2, 2, 2, 2, 2, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
        ],
        PieceType.ADVISOR: [
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 2, 0, 2, 0, 0, 0],
            [0, 0, 0, 0, 2, 0, 0, 0, 0],
            [0, 0, 0, 2, 0, 2, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 2, 0, 2, 0, 0, 0],
            [0, 0, 0, 0, 2, 0, 0, 0, 0],
            [0, 0, 0, 2, 0, 2, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
        ],
        PieceType.ELEPHANT: [
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
            [0, 0, 0, 0, 2, 0, 0, 0, 0],
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
            [0, 0, 0, 0, 2, 0, 0, 0, 0],
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 2, 0, 0, 0, 2, 0, 0],
        ],
        PieceType.HORSE: [
            [1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 3, 3, 3, 3, 3, 2, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1],
        ],
        PieceType.CHARIOT: [
            [9, 9, 9, 9, 9, 9, 9, 9, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 8, 8, 8, 8, 8, 8, 8, 9],
            [9, 9, 9, 9, 9, 9, 9, 9, 9],
        ],
        PieceType.CANNON: [
            [2, 2, 2, 2, 2, 2, 2, 2, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 3, 3, 3, 3, 3, 3, 3, 2],
            [2, 2, 2, 2, 2, 2, 2, 2, 2],
        ],
        PieceType.KING: [
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 2, 2, 2, 0, 0, 0],
            [0, 0, 0, 2, 3, 2, 0, 0, 0],
            [0, 0, 0, 2, 2, 2, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0],
        ],
    }
    
    @staticmethod
    def evaluate(board):
        """
        Đánh giá vị trí bàn cờ
        Dương: Quân đỏ có lợi
        Âm: Quân đen có lợi
        """
        score = 0
        
        for row in range(10):
            for col in range(9):
                piece = board.get_piece(row, col)
                if piece:
                    # Điểm cơ bản
                    piece_value = Evaluator.PIECE_VALUES.get(piece.type, 0)
                    
                    # Bonus vị trí
                    position_table = Evaluator.POSITION_TABLES.get(piece.type, [[0]*9]*10)
                    position_bonus = position_table[row][col]
                    
                    total_value = piece_value + position_bonus
                    
                    # Cộng hoặc trừ tùy thuộc vào màu
                    if piece.color == PieceColor.RED:
                        score += total_value
                    else:
                        score -= total_value
        
        return score
    
    @staticmethod
    def get_piece_material_value(board):
        """Tính tổng giá trị vật chất trên bàn cờ"""
        red_value = 0
        black_value = 0
        
        for row in range(10):
            for col in range(9):
                piece = board.get_piece(row, col)
                if piece:
                    value = Evaluator.PIECE_VALUES.get(piece.type, 0)
                    if piece.color == PieceColor.RED:
                        red_value += value
                    else:
                        black_value += value
        
        return red_value, black_value
