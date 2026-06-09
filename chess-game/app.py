"""
Flask API server cho ứng dụng cờ tướng
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from game.board import Board
from game.rules import GameRules
from game.piece import PieceColor, PieceType
from ai.engine import AIEngine
import json

app = Flask(__name__)
CORS(app)

# Lưu trữ game instances
games = {}
game_counter = 0

class GameSession:
    """Lưu trữ trạng thái game"""
    def __init__(self, ai_enabled=False, ai_color=PieceColor.BLACK):
        self.board = Board()
        self.rules = GameRules(self.board)
        self.current_player = PieceColor.RED
        self.move_history = []
        self.ai_enabled = ai_enabled
        self.ai_color = ai_color
        self.ai_engine = AIEngine(max_depth=3, color=ai_color) if ai_enabled else None
        self.game_over = False
        self.winner = None
    
    def to_dict(self):
        """Chuyển board thành dict"""
        board_state = []
        for row in self.board.board:
            row_data = []
            for piece in row:
                if piece:
                    row_data.append({
                        'type': piece.type.name,
                        'color': piece.color.name,
                        'display': str(piece)
                    })
                else:
                    row_data.append(None)
            board_state.append(row_data)
        
        return {
            'board': board_state,
            'current_player': self.current_player.name,
            'move_history': self.move_history,
            'game_over': self.game_over,
            'winner': self.winner.name if self.winner else None
        }
    
    def check_game_over(self):
        """Kiểm tra xem game đã kết thúc hay chưa"""
        # Kiểm tra xem vua quân đỏ còn trên bàn không
        red_king_alive = False
        black_king_alive = False
        
        for row in self.board.board:
            for piece in row:
                if piece and piece.type == PieceType.KING:
                    if piece.color == PieceColor.RED:
                        red_king_alive = True
                    else:
                        black_king_alive = True
        
        # Nếu một trong hai vua bị chụp, game kết thúc
        if not red_king_alive:
            self.game_over = True
            self.winner = PieceColor.BLACK
            return True
        
        if not black_king_alive:
            self.game_over = True
            self.winner = PieceColor.RED
            return True
        
        # Kiểm tra tẩu biệt: người chơi hiện tại không có nước đi hợp lệ
        if not self.has_valid_moves(self.current_player):
            self.game_over = True
            # Người chơi tiếp theo là người thắng
            self.winner = PieceColor.BLACK if self.current_player == PieceColor.RED else PieceColor.RED
            return True
        
        return False
    
    def has_valid_moves(self, color):
        """Kiểm tra xem một bên có nước đi hợp lệ nào không"""
        for row_idx in range(self.board.rows):
            for col_idx in range(self.board.cols):
                piece = self.board.get_piece(row_idx, col_idx)
                if piece and piece.color == color:
                    # Kiểm tra xem quân này có nước đi hợp lệ nào không
                    for to_row in range(self.board.rows):
                        for to_col in range(self.board.cols):
                            if self.rules.is_valid_move(row_idx, col_idx, to_row, to_col):
                                return True
        return False

@app.route('/')
def index():
    """Trang chính"""
    return render_template('index.html')

@app.route('/api/game/new', methods=['POST'])
def new_game():
    """Tạo game mới"""
    global game_counter
    game_counter += 1
    game_id = f"game_{game_counter}"
    
    data = request.json or {}
    # always play against AI; ignore ai_enabled flag from client
    ai_color = data.get('ai_color', 'BLACK')
    ai_color = PieceColor.BLACK if ai_color == 'BLACK' else PieceColor.RED
    
    games[game_id] = GameSession(ai_enabled=True, ai_color=ai_color)
    
    # AI starts if it's playing red
    game_state = games[game_id].to_dict()
    # new game cannot start with check (board is initial), but set for completeness
    game_state['in_check'] = games[game_id].rules.is_in_check(games[game_id].current_player)
    if ai_color == PieceColor.RED:
        game_state['waiting_for_ai'] = True
    
    return jsonify({
        'game_id': game_id,
        'status': 'success',
        'data': game_state
    })

@app.route('/api/game/<game_id>', methods=['GET'])
def get_game(game_id):
    """Lấy trạng thái game"""
    if game_id not in games:
        return jsonify({'status': 'error', 'message': 'Game not found'}), 404
    
    return jsonify({
        'status': 'success',
        'data': games[game_id].to_dict()
    })

@app.route('/api/game/<game_id>/move', methods=['POST'])
def make_move(game_id):
    """Thực hiện nước đi"""
    if game_id not in games:
        return jsonify({'status': 'error', 'message': 'Game not found'}), 404
    
    data = request.json
    from_row = data.get('from_row')
    from_col = data.get('from_col')
    to_row = data.get('to_row')
    to_col = data.get('to_col')
    
    game = games[game_id]
    piece = game.board.get_piece(from_row, from_col)
    
    # Kiểm tra người chơi hiện tại
    if piece is None or piece.color != game.current_player:
        return jsonify({
            'status': 'error',
            'message': 'Invalid piece or wrong player'
        })
    
    # Kiểm tra nước đi hợp lệ
    if not game.rules.is_valid_move(from_row, from_col, to_row, to_col):
        return jsonify({
            'status': 'error',
            'message': 'Invalid move'
        })
    
    # Thực hiện di chuyển
    target = game.board.get_piece(to_row, to_col)
    game.board.move_piece(from_row, from_col, to_row, to_col)
    
    # Ghi lịch sử nước đi
    move_record = {
        'from': [from_row, from_col],
        'to': [to_row, to_col],
        'piece': str(piece),
        'piece_color': piece.color.name,
        'captured': str(target) if target else None
    }
    game.move_history.append(move_record)
    
    # Chuyển lượt
    game.current_player = PieceColor.BLACK if game.current_player == PieceColor.RED else PieceColor.RED
    
    # Kiểm tra xem game đã kết thúc hay chưa
    game.check_game_over()
    
    game_state = game.to_dict()
    # thêm trạng thái chiếu cho người chơi mới
    game_state['in_check'] = game.rules.is_in_check(game.current_player)
    # báo lên phía client nếu bên mới được tới lượt đang bị chiếu
    game_state['in_check'] = game.rules.is_in_check(game.current_player)
    
    # Nếu AI bật và tới lượt AI, tính toán nước đi AI
    if game.ai_enabled and game.current_player == game.ai_color and not game.game_over:
        game_state['waiting_for_ai'] = True
    
    return jsonify({
        'status': 'success',
        'data': game_state
    })

@app.route('/api/game/<game_id>/reset', methods=['POST'])
def reset_game(game_id):
    """Reset game"""
    if game_id not in games:
        return jsonify({'status': 'error', 'message': 'Game not found'}), 404
    
    old_game = games[game_id]
    games[game_id] = GameSession(
        ai_enabled=old_game.ai_enabled,
        ai_color=old_game.ai_color
    )
    
    game_state = games[game_id].to_dict()
    game_state['in_check'] = games[game_id].rules.is_in_check(games[game_id].current_player)
    if old_game.ai_enabled and old_game.ai_color == PieceColor.RED:
        game_state['waiting_for_ai'] = True
    
    return jsonify({
        'status': 'success',
        'data': game_state
    })


@app.route('/api/game/<game_id>/valid-moves', methods=['POST'])
def valid_moves(game_id):
    """Trả về các ô hợp lệ cho quân ở (from_row, from_col)"""
    if game_id not in games:
        return jsonify({'status': 'error', 'message': 'Game not found'}), 404

    data = request.json or {}
    from_row = data.get('from_row')
    from_col = data.get('from_col')

    game = games[game_id]
    piece = game.board.get_piece(from_row, from_col)
    if piece is None:
        return jsonify({'status': 'error', 'message': 'No piece at from position'}), 400

    rules = game.rules
    moves = []
    for r in range(game.board.rows):
        for c in range(game.board.cols):
            if rules.is_valid_move(from_row, from_col, r, c):
                moves.append([r, c])

    return jsonify({
        'status': 'success',
        'piece': {'type': piece.type.name, 'color': piece.color.name},
        'moves': moves
    })

@app.route('/api/game/<game_id>/ai-move', methods=['POST'])
def ai_move(game_id):
    """Lấy nước đi từ AI"""
    if game_id not in games:
        return jsonify({'status': 'error', 'message': 'Game not found'}), 404
    
    game = games[game_id]
    
    if not game.ai_enabled or game.current_player != game.ai_color:
        return jsonify({
            'status': 'error',
            'message': 'Not AI turn'
        })
    
    # Tính toán nước đi AI
    move = game.ai_engine.get_best_move(game.board, game.current_player)
    
    if not move:
        # Không có nước đi - thua
        return jsonify({
            'status': 'error',
            'message': 'No valid moves'
        })
    
    from_row, from_col, to_row, to_col = move
    
    # Thực hiện nước đi
    piece = game.board.get_piece(from_row, from_col)
    target = game.board.get_piece(to_row, to_col)
    game.board.move_piece(from_row, from_col, to_row, to_col)
    
    # Ghi lịch sử nước đi
    move_record = {
        'from': [from_row, from_col],
        'to': [to_row, to_col],
        'piece': str(piece),
        'piece_color': piece.color.name,
        'captured': str(target) if target else None
    }
    game.move_history.append(move_record)
    
    # Chuyển lượt
    game.current_player = PieceColor.BLACK if game.current_player == PieceColor.RED else PieceColor.RED
    
    # Kiểm tra xem game đã kết thúc hay chưa
    game.check_game_over()
    
    return jsonify({
        'status': 'success',
        'data': game.to_dict(),
        'ai_move': {
            'from': [from_row, from_col],
            'to': [to_row, to_col]
        }
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
