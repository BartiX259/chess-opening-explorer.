import chess
from dataclasses import dataclass

@dataclass
class RenderSquare:
    x : int
    y : int
    is_piece : bool
    def __init__(self, name, is_piece) -> None:
        self.x = ord(name[0])-97
        self.y = 8-int(name[1])
        self.is_piece = is_piece

@dataclass
class RenderMove:
    origin_sq : int
    target_sq : int

class BoardInteraction:
    padding = (0, 0)

    selected_sq = -1
    target_sq = -1
    cur_move_preview : RenderMove = None
    promotion_flag = ''
    is_holding_selected = False
    last_selected_sq = -1
    is_requesting_promotion = False
    selected_piece_legal_moves = []
    make_move : callable


    render_legal_squares : list[RenderSquare]
    render_preview_moves : list[RenderMove] = []

    def is_piece_selected(self):
        return self.selected_sq != -1

    def sq_to_str(self, sq):
        return chr(sq%8+97)+str(8-sq//8)

    def deselect(self):
        self.selected_sq = -1
        self.target_sq = -1
        self.promotion_flag = ''
        self.is_holding_selected = False
        self.is_requesting_promotion = False
        self.selected_piece_legal_moves = []
        self.render_legal_squares = []
    
    def clear_previews(self):
        self.render_preview_moves = []
        self.cur_move_preview = None
    
    def try_move(self):
        move = self.sq_to_str(self.selected_sq) + self.sq_to_str(self.target_sq) + self.promotion_flag
        legal_moves = self.selected_piece_legal_moves
        if move in legal_moves:
            self.make_move(move)
            self.deselect()
        elif len(legal_moves) > 0 and len(legal_moves[0]) == 5:
            if move + 'q' in legal_moves:
                self.is_requesting_promotion = True
        else:
            self.deselect()

    def promotion_click(self, click_col, click_row):
        self.last_selected_sq = -1
        promotion_col = self.target_sq % 8
        promotion_row = self.target_sq // 8
        if click_col != promotion_col:
            self.deselect()
            return
        dist = abs(click_row - promotion_row)
        if dist > 3:
            self.deselect()
            return
        match dist:
            case 0: self.promotion_flag = 'q'
            case 1: self.promotion_flag = 'n'
            case 2: self.promotion_flag = 'r'
            case 3: self.promotion_flag = 'b'
        self.try_move()
    
    def lmb_down(self, event, board):
        self.clear_previews()
        x = (event.pos[0] - self.padding[0]) // 100
        y = (event.pos[1] - self.padding[1]) // 100
        if x < 0 or x > 7 or y < 0 or y > 7:
            self.last_selected_sq = -1
            self.deselect()
            return
        
        if self.is_requesting_promotion:
            self.promotion_click(x, y)
            return
        
        clicked_sq = x + 8 * y
        if self.selected_sq != -1:
            self.target_sq = clicked_sq
            self.try_move()
            if self.is_requesting_promotion:
                return
        
        clicked_sq_str = self.sq_to_str(clicked_sq)
        clicked_chess_sq = chess.parse_square(clicked_sq_str)
        if board.piece_at(clicked_chess_sq) == None or board.color_at(clicked_chess_sq) != board.turn:
            self.deselect()
            self.last_selected_sq = -1
            return
        
        self.deselect()
        self.selected_sq = clicked_sq
        self.is_holding_selected = True
        for m in board.legal_moves:
            if chess.square_name(m.from_square) == clicked_sq_str:
                self.selected_piece_legal_moves.append(m.uci())
                rsq = RenderSquare(chess.square_name(m.to_square), board.piece_at(m.to_square))
                self.render_legal_squares.append(rsq)
    
    def lmb_up(self, event):
        if not self.is_holding_selected: return
        self.is_holding_selected = False

        x = (event.pos[0] - self.padding[0]) // 100
        y = (event.pos[1] - self.padding[1]) // 100
        if x < 0 or x > 7 or y < 0 or y > 7:
            self.deselect()
            return
        
        released_at_sq = x + 8 * y
        if released_at_sq == self.selected_sq:
            if self.last_selected_sq == released_at_sq:
                self.deselect()
                self.last_selected_sq = -1
            else:
                self.last_selected_sq = released_at_sq
            return
        
        self.target_sq = released_at_sq
        self.try_move()
    
    def rmb_down(self, event):
        self.deselect()
        x = (event.pos[0] - self.padding[0]) // 100
        y = (event.pos[1] - self.padding[1]) // 100
        if x < 0 or x > 7 or y < 0 or y > 7:
            return
        clicked_sq = x + 8 * y
        self.cur_move_preview = RenderMove(clicked_sq, clicked_sq)
    
    def rmb_up(self, event):
        x = (event.pos[0] - self.padding[0]) // 100
        y = (event.pos[1] - self.padding[1]) // 100
        if x < 0 or x > 7 or y < 0 or y > 7:
            self.highlighted_sq = -1
            self.cur_move_preview = None
            return
        move = self.cur_move_preview
        self.cur_move_preview = None
        if move == None: return
        if move in self.render_preview_moves:
            self.render_preview_moves.remove(move)
        else:
            self.render_preview_moves.append(move)
    
    def mouse_motion(self, event):
        if self.cur_move_preview == None: return
        x = (event.pos[0] - self.padding[0]) // 100
        y = (event.pos[1] - self.padding[1]) // 100

        if x < 0 or x > 7 or y < 0 or y > 7:
            self.cur_move_preview.target_sq = -1
            return

        self.cur_move_preview.target_sq = x + 8 * y


