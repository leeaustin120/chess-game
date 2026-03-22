"""
Engine: drives the game loop, handles turn management, and detects check.
"""
from board import Board
from pieces import Pawn


class Engine:
    def is_checkmate(self):
        return False  # TODO: implement checkmate detection

    @staticmethod
    def white_king_in_check(board):
        """Return True if any black piece can capture the white king."""
        for i in range(64):
            piece = board.tiles[i].piece
            if piece.layout().isupper():  # black piece
                if any(board.tiles[d].piece.layout() == 'k'
                       for d in piece.calculateLegalMoves(board)):
                    return True
        return False

    @staticmethod
    def black_king_in_check(board):
        """Return True if any white piece can capture the black king."""
        for i in range(64):
            piece = board.tiles[i].piece
            if piece.layout().islower():  # white piece
                if any(board.tiles[d].piece.layout() == 'K'
                       for d in piece.calculateLegalMoves(board)):
                    return True
        return False

    def _get_int(self, prompt):
        while True:
            try:
                return int(input(prompt))
            except ValueError:
                print("Please enter a number.")

    def play(self):
        turn  = 1   # 1 = white's turn, -1 = black's turn
        count = 0
        board = Board()
        board.create()

        while not self.is_checkmate():
            board.print()
            side = "White" if turn == 1 else "Black"
            print(f"--- {side}'s turn (move {count + 1}) ---")

            # ── Select piece ─────────────────────────────────────────────────
            piece = None
            while piece is None:
                tile = self._get_int("Select tile of piece to move (0-63): ")
                if not 0 <= tile <= 63:
                    print("Tile must be between 0 and 63.")
                    continue
                sym = board.tiles[tile].piece.layout()
                if sym == '-':
                    print("No piece on that tile. Try again.")
                    continue
                if turn == 1 and sym.isupper():
                    print("It's white's turn. Please select a white piece.")
                    continue
                if turn == -1 and sym.islower():
                    print("It's black's turn. Please select a black piece.")
                    continue
                piece = board.tiles[tile].piece

            legal = piece.calculateLegalMoves(board)
            print(f"Legal moves: {legal}")

            # ── Select destination ───────────────────────────────────────────
            dest = None
            while dest is None:
                candidate = self._get_int("Select destination tile (0-63): ")
                if candidate not in legal:
                    print("Illegal move. Please choose from the legal moves listed.")
                    continue
                dest = candidate

            # ── Validate: move must not leave own king in check ──────────────
            trial = board.copy()
            piece.move(dest, trial)

            if turn == 1 and self.white_king_in_check(trial):
                print("That move leaves your king in check. Choose a different move.")
                continue
            if turn == -1 and self.black_king_in_check(trial):
                print("That move leaves your king in check. Choose a different move.")
                continue

            # ── Apply move ───────────────────────────────────────────────────
            piece.move(dest, board)
            if isinstance(piece, Pawn):
                piece.promotion(dest, board)

            turn  *= -1
            count += 1
