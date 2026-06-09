// ===== GLOBAL STATE =====
let gameId = null;
let gameState = null;
let selectedSquare = null;
let validMoves = [];
let aiEnabled = false;
let aiColor = null;
let isProcessingAI = false;

// ===== INIT =====
document.addEventListener('DOMContentLoaded', () => {
    // Không tự động tạo game, hiển thị modal chọn chế độ
});

// ===== GAME FUNCTIONS =====
async function startGame(aiColorValue = 'BLACK') {
    // always play against AI
    aiEnabled = true;
    aiColor = aiColorValue;
    
    // hide modal
    document.getElementById('mode-modal').style.display = 'none';
    
    try {
        const response = await fetch('/api/game/new', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                ai_enabled: true,
                ai_color: aiColorValue
            })
        });
        const data = await response.json();
        
        if (data.status === 'success') {
            gameId = data.game_id;
            gameState = data.data;
            renderBoard();
            updateUI();
            
            // Nếu AI đi trước, yêu cầu nước đi AI
            if (data.data.waiting_for_ai) {
                setTimeout(() => {
                    getAIMove();
                }, 500);
            }
        }
    } catch (error) {
        console.error('Error creating new game:', error);
        alert('Lỗi khi tạo game mới!');
    }
}

async function newGame() {
    // show modal to choose ai color again
    document.getElementById('mode-modal').style.display = 'flex';
}

async function resetGame() {
    if (!gameId) return;
    
    try {
        const response = await fetch(`/api/game/${gameId}/reset`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data;
            selectedSquare = null;
            validMoves = [];
            isProcessingAI = false;
            renderBoard();
            updateUI();
            
            // Nếu AI đi trước sau reset
            if (data.data.waiting_for_ai) {
                setTimeout(() => {
                    getAIMove();
                }, 500);
            }
        }
    } catch (error) {
        console.error('Error resetting game:', error);
        alert('Lỗi khi làm lại game!');
    }
}

function changeMode() {
    // reopen modal to pick computer color
    newGame();
}

async function makeMove(fromRow, fromCol, toRow, toCol) {
    if (!gameId || isProcessingAI || (gameState && gameState.game_over)) return;
    
    try {
        const response = await fetch(`/api/game/${gameId}/move`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                from_row: fromRow,
                from_col: fromCol,
                to_row: toRow,
                to_col: toCol
            })
        });
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data;
            selectedSquare = null;
            validMoves = [];
            renderBoard();
            updateUI();
            
            // If AI turn next, request move
            if (data.data.waiting_for_ai) {
                setTimeout(() => {
                    getAIMove();
                }, 500);
            }
        } else {
            alert('Nước đi không hợp lệ: ' + data.message);
        }
    } catch (error) {
        console.error('Error making move:', error);
        alert('Lỗi khi thực hiện nước đi!');
    }
}

async function getAIMove() {
    if (!gameId || !aiEnabled || isProcessingAI) return;
    
    isProcessingAI = true;
    updateAIStatus(true);
    
    try {
        const response = await fetch(`/api/game/${gameId}/ai-move`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.status === 'success') {
            gameState = data.data;
            selectedSquare = null;
            validMoves = [];
            renderBoard();
            updateUI();
            isProcessingAI = false;
            updateAIStatus(false);
        } else {
            console.error('AI Error:', data.message);
            isProcessingAI = false;
            updateAIStatus(false);
        }
    } catch (error) {
        console.error('Error getting AI move:', error);
        isProcessingAI = false;
        updateAIStatus(false);
    }
}

// ===== UI FUNCTIONS =====
function renderBoard() {
    const boardElement = document.getElementById('board');
    boardElement.innerHTML = '';
    
    if (!gameState) return;
    
    for (let row = 0; row < 10; row++) {
        for (let col = 0; col < 9; col++) {
            const square = document.createElement('div');
            square.className = 'square';
            square.id = `square-${row}-${col}`;
            
            const piece = gameState.board[row][col];
            
            if (piece) {
                const pieceElement = document.createElement('div');
                pieceElement.className = `piece ${piece.color === 'RED' ? 'red' : 'black'}`;
                pieceElement.textContent = piece.display;
                pieceElement.draggable = true;
                
                pieceElement.addEventListener('dragstart', async (e) => {
                    selectedSquare = [row, col];
                    pieceElement.classList.add('dragging');
                    e.dataTransfer.effectAllowed = 'move';
                    // Fetch and show valid moves when starting a drag
                    validMoves = await generateValidMoves(row, col);
                    renderBoard();
                });
                
                pieceElement.addEventListener('dragend', (e) => {
                    pieceElement.classList.remove('dragging');
                    clearValidMoves();
                });
                
                pieceElement.addEventListener('click', (e) => {
                    e.stopPropagation();
                    selectPiece(row, col, piece);
                });
                
                square.appendChild(pieceElement);
            }
            
            // Highlight selected square
            if (selectedSquare && selectedSquare[0] === row && selectedSquare[1] === col) {
                square.classList.add('selected');
            }
            
            // Highlight valid moves
            if (validMoves.some(move => move[0] === row && move[1] === col)) {
                square.classList.add('valid-move');
            }
            
            square.addEventListener('click', () => {
                if (selectedSquare) {
                    makeMove(selectedSquare[0], selectedSquare[1], row, col);
                }
            });
            
            square.addEventListener('dragover', (e) => {
                e.preventDefault();
                e.dataTransfer.dropEffect = 'move';
            });
            
            square.addEventListener('drop', (e) => {
                e.preventDefault();
                if (selectedSquare) {
                    makeMove(selectedSquare[0], selectedSquare[1], row, col);
                }
            });

            // Nếu đây là hàng ngay phía trên sông (giữa hàng 4 và 5), vẽ đường kẻ
            // Sông nằm giữa hàng 4 và 5 (0-based index). Thêm chỉ một lớp river-sep
            if (row === 4) {
                square.classList.add('river-sep');
            }

            boardElement.appendChild(square);
        }
    }
}

async function selectPiece(row, col, piece) {
    if (!gameState) return;
    
    const currentPlayer = gameState.current_player;
    
    // Nếu chọn quân của người chơi hiện tại
    if (piece.color === currentPlayer) {
        selectedSquare = [row, col];
        validMoves = await generateValidMoves(row, col);
        renderBoard();
    } else {
        // Nếu chọn quân không phải của người chơi, bỏ chọn
        selectedSquare = null;
        validMoves = [];
        renderBoard();
    }
}

async function generateValidMoves(row, col) {
    // If we have a server-side game, ask the backend for authoritative legal moves
    if (gameId) {
        try {
            const response = await fetch(`/api/game/${gameId}/valid-moves`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ from_row: row, from_col: col })
            });
            const data = await response.json();
            if (data.status === 'success' && Array.isArray(data.moves)) {
                return data.moves;
            }
        } catch (err) {
            console.error('Error fetching valid moves:', err);
        }
    }

    // Fallback: simple local approximation (nearby squares)
    const moves = [];
    for (let r = Math.max(0, row - 3); r <= Math.min(9, row + 3); r++) {
        for (let c = Math.max(0, col - 3); c <= Math.min(8, col + 3); c++) {
            if (r !== row || c !== col) moves.push([r, c]);
        }
    }
    return moves;
}

function clearValidMoves() {
    validMoves = [];
}

function updateUI() {
    if (!gameState) return;
    
    const currentPlayerElement = document.getElementById('current-player');
    const checkAlert = document.getElementById('check-alert');
    const playerNameClass = gameState.current_player === 'RED' ? '' : 'black';
    const playerName = gameState.current_player === 'RED' ? 'Quân Đỏ' : 'Quân Đen';
    
    currentPlayerElement.textContent = playerName;
    currentPlayerElement.className = `player-name ${playerNameClass}`;
    
    // hiển thị cảnh báo chiếu nếu có
    if (gameState.in_check) {
        checkAlert.style.display = 'block';
    } else {
        checkAlert.style.display = 'none';
    }
    
    // Kiểm tra xem game đã kết thúc hay chưa
    if (gameState.game_over && gameState.winner) {
        const gameOverDiv = document.getElementById('game-over');
        const gameOverMessage = document.getElementById('game-over-message');
        const winnerName = gameState.winner === 'RED' ? 'Quân Đỏ' : 'Quân Đen';
        
        gameOverMessage.textContent = `🎉 ${winnerName} chiến thắng! 🎉`;
        gameOverDiv.style.display = 'block';
    } else {
        document.getElementById('game-over').style.display = 'none';
    }
    
    // Cập nhật lịch sử nước đi
    updateMoveHistory();
}

function updateAIStatus(isThinking) {
    const aiStatus = document.getElementById('ai-status');
    if (aiEnabled) {
        aiStatus.style.display = isThinking ? 'block' : 'none';
    }
}

function updateMoveHistory() {
    const moveList = document.getElementById('move-list');
    moveList.innerHTML = '';
    
    if (!gameState || gameState.move_history.length === 0) {
        moveList.innerHTML = '<li class="empty">Chưa có nước đi</li>';
        return;
    }
    
    gameState.move_history.forEach((move, index) => {
        const li = document.createElement('li');
        const from = `(${move.from[0]},${move.from[1]})`;
        const to = `(${move.to[0]},${move.to[1]})`;
        const captured = move.captured ? ` - Chụp: ${move.captured}` : '';
        li.textContent = `${index + 1}. ${move.piece}: ${from} → ${to}${captured}`;
        // Color the text according to the piece color (if provided by server)
        if (move.piece_color) {
            li.style.color = move.piece_color === 'RED' ? '#c62828' : '#111';
        }
        moveList.appendChild(li);
    });
    
    // Scroll to bottom
    moveList.scrollTop = moveList.scrollHeight;
}
