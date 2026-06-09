"""
AI Engine cho cờ tướng sử dụng Minimax với Alpha-Beta pruning
"""
from game.board import Board
from game.rules import GameRules
from game.piece import PieceColor, PieceType
from ai.evaluation import Evaluator 
import copy

class AIEngine:
    """AI Engine cho cờ tướng"""
    
    def __init__(self, max_depth=3, color=PieceColor.BLACK):
        self.max_depth = max_depth
        self.color = color  # Màu mà AI chơi
        self.evaluator = Evaluator()
        self.nodes_evaluated = 0
    
    def get_best_move(self, board, current_player):
        """Tìm nước đi tốt nhất"""
        self.nodes_evaluated = 0
        moves = self._get_all_valid_moves(board, current_player)
        
        if not moves:
            return None
        
        if len(moves) == 1:
            return moves[0]
        
        best_move = None
        best_score = float('-inf') if self.color == PieceColor.RED else float('inf')
        
        for move in moves:
            # Tạo bản sao bàn cờ
            board_copy = self._copy_board(board)
            board_copy.move_piece(move[0], move[1], move[2], move[3])
            
            # Đánh giá nước đi này
            next_player = PieceColor.BLACK if current_player == PieceColor.RED else PieceColor.RED
            score = self._minimax(board_copy, self.max_depth - 1, float('-inf'), float('inf'), False, next_player)
            
            if self.color == PieceColor.RED:
                if score > best_score:
                    best_score = score
                    best_move = move
            else:
                if score < best_score:
                    best_score = score
                    best_move = move

        return best_move
    
    def _minimax(self, board, depth, alpha, beta, is_maximizing, current_player):
        """Thuật toán Minimax với Alpha-Beta pruning"""
        self.nodes_evaluated += 1
        
        # Điều kiện dừng
        if depth == 0:
            return self.evaluator.evaluate(board)
        
        moves = self._get_all_valid_moves(board, current_player)
        
        if not moves:
            # Không có nước đi hợp lệ - có thể là bị tướng hoặc hết nước
            return self.evaluator.evaluate(board)
        
        if is_maximizing:  # Tối đa hóa (AI chơi) - Lượt AI
            max_eval = float('-inf')
            for move in moves:
                board_copy = self._copy_board(board)
                board_copy.move_piece(move[0], move[1], move[2], move[3])
                
                next_player = PieceColor.BLACK if current_player == PieceColor.RED else PieceColor.RED
                eval_score = self._minimax(board_copy, depth - 1, alpha, beta, False, next_player)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                
                if beta <= alpha:
                    break  # Beta cutoff
                
            return max_eval
        
        else:  # Tối thiểu hóa (Đối thủ chơi) - lượt của đối thủ 
            min_eval = float('inf')
            for move in moves:
                board_copy = self._copy_board(board)
                
                board_copy.move_piece(move[0], move[1], move[2], move[3])
                
                next_player = PieceColor.BLACK if current_player == PieceColor.RED else PieceColor.RED
                eval_score = self._minimax(board_copy, depth - 1, alpha, beta, True, next_player)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                
                if beta <= alpha:
                    break  # Alpha cutoff
            
            return min_eval
    
    def _get_all_valid_moves(self, board, player_color):
        """Lấy tất cả nước đi hợp lệ của một người chơi"""
        rules = GameRules(board)
        valid_moves = []
        
        for from_row in range(10):
            for from_col in range(9):
                piece = board.get_piece(from_row, from_col)
                if piece and piece.color == player_color:
                    # Kiểm tra tất cả các ô đích có thể
                    for to_row in range(10):
                        for to_col in range(9):
                            if rules.is_valid_move(from_row, from_col, to_row, to_col):
                                valid_moves.append((from_row, from_col, to_row, to_col))
        
        return valid_moves
    
    @staticmethod
    def _copy_board(board):
        """Tạo bản sao của bàn cờ"""
        new_board = Board.__new__(Board)
        new_board.rows = board.rows
        new_board.cols = board.cols
        new_board.board = [[None for _ in range(board.cols)] for _ in range(board.rows)]
        
        for row in range(board.rows):
            for col in range(board.cols):
                piece = board.get_piece(row, col)
                if piece:
                    # Tạo bản sao piece
                    new_piece = copy.copy(piece)
                    new_board.board[row][col] = new_piece
        
        return new_board
