# game_logic.py
import copy

class Piece:
    """Base class for all chess pieces"""
    def __init__(self, owner, char_type):
        self.owner = owner  # 'user' or 'ai'
        self.char_type = char_type  # 'K' (User King), 'B' (User Boat), 'k' (AI King)

    def get_valid_moves(self, board, pos):
        """Must be implemented by subclasses"""
        pass

    def to_dict(self):
        return {"owner": self.owner, "type": self.char_type}

class King(Piece): 
    """King: moves 1 step in all 8 directions"""
    def __init__(self, owner, char_type):
        super().__init__(owner, char_type)

    def get_valid_moves(self, board, pos):
        moves = []
        r, c = pos
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            ( 0, -1),          ( 0, 1),
            ( 1, -1), ( 1, 0), ( 1, 1)
        ]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                target = board[nr][nc]
                if target is None or target.owner != self.owner:
                    moves.append((nr, nc))
        return moves

class Boat(Piece):
    """Boat: moves straight (horizontal/vertical) like a rook; no jumping"""
    def __init__(self, owner, char_type):
        super().__init__(owner, char_type)

    def get_valid_moves(self, board, pos):
        moves = []
        r, c = pos
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] # Straight directions
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                target = board[nr][nc]
                if target is None:
                    moves.append((nr, nc))
                elif target.owner != self.owner:
                    moves.append((nr, nc))  # Can capture opponent
                    break
                else:
                    break  # Blocked by own piece
                nr += dr
                nc += dc
        return moves

class GameState:
    """Handles the state and logic for the simplified chess game"""
    def __init__(self, diff_level="Easy"):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        # Initial piece setup
        # User (bottom)
        self.board[7][4] = King('user', 'K')
        self.board[7][0] = Boat('user', 'B')
        # AI (top)
        self.board[0][4] = King('ai', 'k')
        
        self.score = 1000
        self.turn = 'user'
        self.level = diff_level
        self.winner = None

    def get_all_moves(self, owner):
        """Retrieve all legal moves for a specific player"""
        moves = []
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.owner == owner:
                    valid = piece.get_valid_moves(self.board, (r, c))
                    for move in valid:
                        moves.append(((r, c), move))
        return moves

    def make_move(self, start, end):
        """Execute move and update game state/score"""
        if self.winner: return
        
        sr, sc = start
        er, ec = end
        piece = self.board[sr][sc]
        target = self.board[er][ec]

        # Scoring Logic for User Movements
        if piece.owner == 'user':
            if piece.char_type == 'K':
                self.score -= 10
            elif piece.char_type == 'B':
                self.score -= 20
        
        # Kill logic
        if target:
            if target.char_type == 'k': # User killed AI King
                self.score += 100
                self.winner = 'user'
            elif target.char_type == 'K': # AI killed User King
                self.score -= 100
                self.winner = 'ai'

        # Move execution
        self.board[er][ec] = piece
        self.board[sr][sc] = None
        
        if not self.winner:
            self.turn = 'ai' if self.turn == 'user' else 'user'

    def serialize(self):
        """Serialize board to JSON-compatible list"""
        res = []
        for r in range(8):
            row = []
            for c in range(8):
                p = self.board[r][c]
                row.append(p.to_dict() if p else None)
            res.append(row)
        return {
            "board": res,
            "score": self.score,
            "turn": self.turn,
            "level": self.level,
            "winner": self.winner
        }

    def clone(self):
        """Deep copy of state for AI simulations"""
        new_state = GameState(self.level)
        new_state.score = self.score
        new_state.turn = self.turn
        new_state.winner = self.winner
        new_state.board = [[None for _ in range(8)] for _ in range(8)]
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p:
                    if p.char_type == 'K' or p.char_type == 'k':
                        new_state.board[r][c] = King(p.owner, p.char_type)
                    elif p.char_type == 'B':
                        new_state.board[r][c] = Boat(p.owner, p.char_type)
        return new_state

    @staticmethod
    def deserialize(data):
        """Recreate GameState from JSON-like data"""
        state = GameState(data.get('level', 'Easy'))
        state.score = data.get('score', 1000)
        state.turn = data.get('turn', 'user')
        state.winner = data.get('winner', None)
        
        board_data = data.get('board')
        state.board = [[None for _ in range(8)] for _ in range(8)]
        for r in range(8):
            for c in range(8):
                p_data = board_data[r][c]
                if p_data:
                    if p_data['type'] in ['K', 'k']:
                        state.board[r][c] = King(p_data['owner'], p_data['type'])
                    elif p_data['type'] == 'B':
                        state.board[r][c] = Boat(p_data['owner'], p_data['type'])
        return state
