"""
Board: owns the tile grid and castling state, and knows how to print itself.
"""
from pieces import (
    NULL_PIECE, Tile, CastlingRights,
    Rook, Knight, Bishop, Queen, King, Pawn,
)


class Board:
    def __init__(self):
        self.tiles    = {}
        self.castling = CastlingRights()

    def copy(self):
        """Shallow-copy tiles dict and deep-copy castling rights."""
        b          = Board()
        b.tiles    = self.tiles.copy()
        b.castling = self.castling.copy()
        return b

    def create(self):
        for i in range(64):
            self.tiles[i] = Tile(i, NULL_PIECE)

        # Black back rank (row 0, squares 0-7)
        self.tiles[0] = Tile(0, Rook(0,   'B'))
        self.tiles[1] = Tile(1, Knight(1, 'B'))
        self.tiles[2] = Tile(2, Bishop(2, 'B'))
        self.tiles[3] = Tile(3, Queen(3,  'B'))
        self.tiles[4] = Tile(4, King(4,   'B'))
        self.tiles[5] = Tile(5, Bishop(5, 'B'))
        self.tiles[6] = Tile(6, Knight(6, 'B'))
        self.tiles[7] = Tile(7, Rook(7,   'B'))
        for i in range(8, 16):
            self.tiles[i] = Tile(i, Pawn(i, 'B'))

        # White back rank (row 7, squares 56-63)
        for i in range(48, 56):
            self.tiles[i] = Tile(i, Pawn(i, 'W'))
        self.tiles[56] = Tile(56, Rook(56,   'W'))
        self.tiles[57] = Tile(57, Knight(57, 'W'))
        self.tiles[58] = Tile(58, Bishop(58, 'W'))
        self.tiles[59] = Tile(59, Queen(59,  'W'))
        self.tiles[60] = Tile(60, King(60,   'W'))
        self.tiles[61] = Tile(61, Bishop(61, 'W'))
        self.tiles[62] = Tile(62, Knight(62, 'W'))
        self.tiles[63] = Tile(63, Rook(63,   'W'))

    def print(self):
        print()
        for i in range(64):
            print('|', end='')
            print(self.tiles[i].piece.layout(), end='')
            if (i + 1) % 8 == 0:
                print('|')
        print()
