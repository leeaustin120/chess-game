"""
Chess piece definitions: NullPiece, Piece base class, and all six piece types.
Tile and CastlingRights live here too to avoid circular imports.
"""


class NullPiece:
    """Represents an empty square."""
    def layout(self):
        return '-'

    def calculateLegalMoves(self, board):
        return []

    def move(self, dest, board):
        pass


NULL_PIECE = NullPiece()


class Tile:
    def __init__(self, coordinate, piece):
        self.coordinate = coordinate
        self.piece = piece


class CastlingRights:
    def __init__(self):
        self.white_king_moved       = False
        self.black_king_moved       = False
        self.white_rook_left_moved  = False  # a1 rook, square 56
        self.white_rook_right_moved = False  # h1 rook, square 63
        self.black_rook_left_moved  = False  # a8 rook, square 0
        self.black_rook_right_moved = False  # h8 rook, square 7

    def copy(self):
        c = CastlingRights()
        c.white_king_moved       = self.white_king_moved
        c.black_king_moved       = self.black_king_moved
        c.white_rook_left_moved  = self.white_rook_left_moved
        c.white_rook_right_moved = self.white_rook_right_moved
        c.black_rook_left_moved  = self.black_rook_left_moved
        c.black_rook_right_moved = self.black_rook_right_moved
        return c


class Piece:
    # Board geometry: columns[i] = all squares in column i (0 = a-file)
    COLUMNS = [[c + r * 8 for r in range(8)] for c in range(8)]
    ROWS    = [list(range(r * 8, r * 8 + 8)) for r in range(8)]

    # Diagonals going top-left → bottom-right (step +9)
    DOWN_DIAGONALS = [
        [7], [6, 15], [5, 14, 23], [4, 13, 22, 31], [3, 12, 21, 30, 39],
        [2, 11, 20, 29, 38, 47], [1, 10, 19, 28, 37, 46, 55],
        [0, 9, 18, 27, 36, 45, 54, 63], [8, 17, 26, 35, 44, 53, 62],
        [16, 25, 34, 43, 52, 61], [24, 33, 42, 51, 60],
        [32, 41, 50, 59], [40, 49, 58], [48, 57], [56],
    ]
    # Diagonals going top-right → bottom-left (step +7)
    UP_DIAGONALS = [
        [0], [8, 1], [16, 9, 2], [24, 17, 10, 3], [32, 25, 18, 11, 4],
        [40, 33, 26, 19, 12, 5], [48, 41, 34, 27, 20, 13, 6],
        [56, 49, 42, 35, 28, 21, 14, 7], [57, 50, 43, 36, 29, 22, 15],
        [58, 51, 44, 37, 30, 23], [59, 52, 45, 38, 31],
        [60, 53, 46, 39], [61, 54, 47], [62, 55], [63],
    ]

    VERTICAL_DOWN_STEPS = [8, 16, 24, 32, 40, 48, 56]
    VERTICAL_UP_STEPS   = [-8, -16, -24, -32, -40, -48, -56]

    def __init__(self, pos, color):
        self.pos   = pos
        self.color = color

    # ── movement validators ──────────────────────────────────────────────────

    def empty_or_enemy(self, board, dest):
        sym = board.tiles[dest].piece.layout()
        if sym == '-':
            return True
        return sym.islower() if self.color == 'B' else sym.isupper()

    def same_row(self, dest):
        return self.pos // 8 == dest // 8

    def same_down_diagonal(self, dest):
        return any(self.pos in d and dest in d for d in self.DOWN_DIAGONALS)

    def same_up_diagonal(self, dest):
        return any(self.pos in d and dest in d for d in self.UP_DIAGONALS)

    def right_horizontal_clear(self, board, dest):
        return all(board.tiles[s].piece.layout() == '-' for s in range(self.pos + 1, dest))

    def left_horizontal_clear(self, board, dest):
        return all(board.tiles[s].piece.layout() == '-' for s in range(dest + 1, self.pos))

    def down_vertical_clear(self, board, dest):
        col = self.pos % 8
        return all(
            board.tiles[s].piece.layout() == '-' or s % 8 != col
            for s in range(self.pos + 8, dest)
        )

    def up_vertical_clear(self, board, dest):
        col = self.pos % 8
        return all(
            board.tiles[s].piece.layout() == '-' or s % 8 != col
            for s in range(dest + 8, self.pos)
        )

    def _diag_clear(self, board, squares, diagonals):
        for s in squares:
            if board.tiles[s].piece.layout() != '-':
                if any(self.pos in d and s in d for d in diagonals):
                    return False
        return True

    def se_diagonal_clear(self, board, dest):
        return self._diag_clear(board, range(self.pos + 9, dest), self.DOWN_DIAGONALS)

    def nw_diagonal_clear(self, board, dest):
        return self._diag_clear(board, range(dest + 9, self.pos), self.DOWN_DIAGONALS)

    def sw_diagonal_clear(self, board, dest):
        return self._diag_clear(board, range(self.pos + 7, dest), self.UP_DIAGONALS)

    def ne_diagonal_clear(self, board, dest):
        return self._diag_clear(board, range(dest + 7, self.pos), self.UP_DIAGONALS)


# ── Piece subclasses ─────────────────────────────────────────────────────────

class Rook(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)

    def layout(self):
        return 'R' if self.color == 'B' else 'r'

    def calculateLegalMoves(self, board):
        legal = []
        right_steps = list(range(1, 8))
        left_steps  = list(range(-7, 0))
        all_steps   = right_steps + left_steps + self.VERTICAL_DOWN_STEPS + self.VERTICAL_UP_STEPS

        for index in all_steps:
            dest = self.pos + index
            if not 0 <= dest <= 63:
                continue
            if index in right_steps:
                if self.same_row(dest) and self.empty_or_enemy(board, dest) and self.right_horizontal_clear(board, dest):
                    legal.append(dest)
            elif index in left_steps:
                if self.same_row(dest) and self.empty_or_enemy(board, dest) and self.left_horizontal_clear(board, dest):
                    legal.append(dest)
            elif index in self.VERTICAL_DOWN_STEPS:
                if self.empty_or_enemy(board, dest) and self.down_vertical_clear(board, dest):
                    legal.append(dest)
            elif index in self.VERTICAL_UP_STEPS:
                if self.empty_or_enemy(board, dest) and self.up_vertical_clear(board, dest):
                    legal.append(dest)
        return legal

    def move(self, dest, board):
        cr = board.castling
        if   self.pos == 0:  cr.black_rook_left_moved  = True
        elif self.pos == 7:  cr.black_rook_right_moved = True
        elif self.pos == 56: cr.white_rook_left_moved  = True
        elif self.pos == 63: cr.white_rook_right_moved = True

        board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
        board.tiles[dest]     = Tile(dest, Rook(dest, self.color))


class Knight(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)

    def layout(self):
        return 'N' if self.color == 'B' else 'n'

    def calculateLegalMoves(self, board):
        legal = []
        col, row = self.pos % 8, self.pos // 8
        candidates = [
            (17,  col < 7 and row < 6),
            (15,  col > 0 and row < 6),
            (-17, col > 0 and row > 1),
            (-15, col < 7 and row > 1),
            (10,  col < 6 and row < 7),
            (-6,  col < 6 and row > 0),
            (6,   col > 1 and row < 7),
            (-10, col > 1 and row > 0),
        ]
        for index, in_bounds in candidates:
            dest = self.pos + index
            if in_bounds and 0 <= dest <= 63 and self.empty_or_enemy(board, dest):
                legal.append(dest)
        return legal

    def move(self, dest, board):
        board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
        board.tiles[dest]     = Tile(dest, Knight(dest, self.color))


class Bishop(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)

    def layout(self):
        return 'B' if self.color == 'B' else 'b'

    def calculateLegalMoves(self, board):
        legal = []
        se_steps = [9,  18, 27, 36, 45, 54, 63]
        nw_steps = [-9, -18, -27, -36, -45, -54, -63]
        sw_steps = [7,  14, 21, 28, 35, 42, 49]
        ne_steps = [-7, -14, -21, -28, -35, -42, -49]

        for index in se_steps + nw_steps + sw_steps + ne_steps:
            dest = self.pos + index
            if not 0 <= dest <= 63:
                continue
            if index in se_steps:
                if self.empty_or_enemy(board, dest) and self.se_diagonal_clear(board, dest) and self.same_down_diagonal(dest):
                    legal.append(dest)
            elif index in nw_steps:
                if self.empty_or_enemy(board, dest) and self.nw_diagonal_clear(board, dest) and self.same_down_diagonal(dest):
                    legal.append(dest)
            elif index in sw_steps:
                if self.empty_or_enemy(board, dest) and self.sw_diagonal_clear(board, dest) and self.same_up_diagonal(dest):
                    legal.append(dest)
            elif index in ne_steps:
                if self.empty_or_enemy(board, dest) and self.ne_diagonal_clear(board, dest) and self.same_up_diagonal(dest):
                    legal.append(dest)
        return legal

    def move(self, dest, board):
        board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
        board.tiles[dest]     = Tile(dest, Bishop(dest, self.color))


class Queen(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)

    def layout(self):
        return 'Q' if self.color == 'B' else 'q'

    def calculateLegalMoves(self, board):
        # Queen combines rook and bishop moves.
        rook_moves   = Rook(self.pos, self.color).calculateLegalMoves(board)
        bishop_moves = Bishop(self.pos, self.color).calculateLegalMoves(board)
        return list(set(rook_moves + bishop_moves))

    def move(self, dest, board):
        board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
        board.tiles[dest]     = Tile(dest, Queen(dest, self.color))


class King(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)

    def layout(self):
        return 'K' if self.color == 'B' else 'k'

    def calculateLegalMoves(self, board):
        legal = []
        cr    = board.castling

        for index in [1, -1, 8, -8, 7, -7, 9, -9]:
            dest = self.pos + index
            if 0 <= dest <= 63 and self.empty_or_enemy(board, dest):
                legal.append(dest)

        # Castling
        if self.color == 'W' and not cr.white_king_moved:
            if not cr.white_rook_right_moved and self.right_horizontal_clear(board, 63) and self.empty_or_enemy(board, self.pos + 2):
                legal.append(self.pos + 2)  # kingside
            if not cr.white_rook_left_moved and self.left_horizontal_clear(board, 56) and self.empty_or_enemy(board, self.pos - 2) and board.tiles[57].piece.layout() == '-':
                legal.append(self.pos - 2)  # queenside

        if self.color == 'B' and not cr.black_king_moved:
            if not cr.black_rook_right_moved and self.right_horizontal_clear(board, 7) and self.empty_or_enemy(board, self.pos + 2):
                legal.append(self.pos + 2)  # kingside
            if not cr.black_rook_left_moved and self.left_horizontal_clear(board, 0) and self.empty_or_enemy(board, self.pos - 2) and board.tiles[1].piece.layout() == '-':
                legal.append(self.pos - 2)  # queenside

        return legal

    def move(self, dest, board):
        cr = board.castling

        if abs(dest - self.pos) == 2:
            # Castling: move king and rook together
            if dest > self.pos:  # kingside
                rook_from, rook_to = dest + 1, self.pos + 1
            else:                # queenside
                rook_from, rook_to = dest - 2, self.pos - 1
            board.tiles[self.pos]  = Tile(self.pos,  NULL_PIECE)
            board.tiles[dest]      = Tile(dest,      King(dest, self.color))
            board.tiles[rook_from] = Tile(rook_from, NULL_PIECE)
            board.tiles[rook_to]   = Tile(rook_to,   Rook(rook_to, self.color))
        else:
            board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
            board.tiles[dest]     = Tile(dest,     King(dest, self.color))

        if self.color == 'W':
            cr.white_king_moved = True
        else:
            cr.black_king_moved = True


class Pawn(Piece):
    def __init__(self, pos, color):
        super().__init__(pos, color)
        self.direction = 1 if color == 'B' else -1  # B moves toward higher indices

    def layout(self):
        return 'P' if self.color == 'B' else 'p'

    def _on_start_row(self):
        return self.pos in (self.ROWS[1] if self.color == 'B' else self.ROWS[6])

    def calculateLegalMoves(self, board):
        legal = []
        d     = self.direction

        # One square forward
        fwd = self.pos + 8 * d
        if 0 <= fwd <= 63 and board.tiles[fwd].piece.layout() == '-':
            legal.append(fwd)
            # Two squares forward from starting row
            fwd2 = self.pos + 16 * d
            if self._on_start_row() and 0 <= fwd2 <= 63 and board.tiles[fwd2].piece.layout() == '-':
                legal.append(fwd2)

        # Diagonal captures (index * direction matches original allianceReverse logic)
        for raw in [7, 9]:
            cap = self.pos + raw * d
            if not 0 <= cap <= 63:
                continue
            sym = board.tiles[cap].piece.layout()
            if sym == '-':
                continue
            if raw == 7:
                if self.color == 'B' and self.empty_or_enemy(board, cap) and self.same_up_diagonal(cap):
                    legal.append(cap)
                elif self.color == 'W' and sym.isupper() and self.same_up_diagonal(cap):
                    legal.append(cap)
            else:  # raw == 9
                if self.color == 'B' and sym.islower() and self.same_down_diagonal(cap):
                    legal.append(cap)
                elif self.color == 'W' and sym.isupper() and self.same_down_diagonal(cap):
                    legal.append(cap)

        return legal

    def move(self, dest, board):
        board.tiles[self.pos] = Tile(self.pos, NULL_PIECE)
        board.tiles[dest]     = Tile(dest, Pawn(dest, self.color))

    def promotion(self, dest, board):
        on_back_rank = (
            (self.color == 'W' and dest in self.ROWS[0]) or
            (self.color == 'B' and dest in self.ROWS[7])
        )
        if not on_back_rank:
            return

        piece_map = {
            'q': Queen, 'Q': Queen,
            'n': Knight, 'N': Knight,
            'b': Bishop, 'B': Bishop,
            'r': Rook,   'R': Rook,
        }
        while True:
            choice = input("Promote pawn — enter piece (Q/N/B/R): ").strip()
            if choice in piece_map:
                board.tiles[dest] = Tile(dest, piece_map[choice](dest, self.color))
                break
            print("Please enter Q, N, B, or R.")
