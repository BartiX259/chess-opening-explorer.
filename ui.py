import pygame
import math
import io
import sys

class MoveList:
    moves : list
    move_num : int
    def __init__(self, moves : list, move_num : int) -> None:
        self.moves = moves
        self.move_num = move_num

class UI:
    color_bg = '#363533'
    color_white = '#EFF2EF'
    color_black = '#00100B'
    color_draw = '#8c8c8c'
    color_gray = '#444444'
    screen : pygame.Surface
    small_font : pygame.font
    font : pygame.font
    big_font = pygame.font
    top_left : tuple
    height : int
    mouse_x : int = -1
    mouse_y : int = -1
    click_time = 0
    hover_handled = True
    click_handled = True
    loading_game = False
    move_hovered = ''
    make_move : callable
    pop_move : callable
    next_move : callable
    startpos : callable
    load_fen : callable
    load_pgn : callable
    fen_position : callable
    unload_game : callable
    
    def relative(self, x, y):
        return (x + self.top_left[0], y + self.top_left[1])
    
    def mouse_in(self, x1, y1, x2, y2):
        return x1 <= self.mouse_x <= x2 and y1 <= self.mouse_y <= y2
    
    def render_lines(self, y_array):
        for y in y_array:
            pygame.draw.line(self.screen, self.color_draw, self.relative(0, y), self.relative(300, y))
    
    def render_move(self, san, uci, move_num, y):
        if not self.hover_handled and self.mouse_in(0, y-10, 300, y+30):
            self.move_hovered = uci
            self.hover_handled = True
            bg = pygame.Surface((300, 40))
            bg.fill(self.color_gray)
            self.screen.blit(bg, self.relative(0, y-10))
        move_num += 2
        move_str = str(move_num // 2) + '.'
        if move_num % 2 == 1:
            move_str += '..'
        san_label = self.font.render(san, 1, self.color_white)
        move_label = self.font.render(move_str, 1, self.color_draw)
        x = move_label.get_size()[0] + 33
        self.screen.blit(move_label, self.relative(30, y))
        self.screen.blit(san_label, self.relative(x, y))
        
    def render_bar(self, color, width, x, y):
        bar = pygame.Surface((width, 25))
        bar.fill(color)
        self.screen.blit(bar, self.relative(x, y - 2))

    def render_eval_bar(self, y, eval, is_checkmate, is_white_turn):
        eval01 = 0
        if not is_white_turn:
            eval = -eval
        if is_checkmate:
            eval01 = int(eval > 0)
            label = self.small_font.render(' #' + str(eval), 1, self.color_black if eval > 0 else self.color_white)
        else:
            eval /= 100
            eval01 = 1 / (1 + math.exp(-0.3 * eval))
            if abs(eval) < 0.1:
                label = self.small_font.render("0.0", 1, self.color_black)
            elif eval > 0:
                label = self.small_font.render("+%.1f" % eval, 1, self.color_black)
            else:
                label = self.small_font.render("%.1f" % eval, 1, self.color_white)
        self.render_bar(self.color_black, 150, 130, y)
        self.render_bar(self.color_white, eval01 * 150, 130, y)
        self.screen.blit(label, self.relative(int(eval01 < 0.5 and abs(eval) >= 0.1) * 100 + 135, y+1))
    
    def render_database_move_info(self, y, database_move):
        masters_str = str(database_move.masters_percent) + '%' if database_move.masters_percent > 0 else 'N/A'
        masters_label = self.font.render(masters_str, 1, self.color_draw)
        self.screen.blit(masters_label, self.relative(110, y))
        self.render_bar(self.color_black, 100, 175, y)
        self.render_bar(self.color_draw, database_move.peers_draw_percent + database_move.peers_white_percent, 175, y)
        self.render_bar(self.color_white, database_move.peers_white_percent, 175, y)
        if database_move.peers_white_percent > 30:
            white_label = self.small_font.render(str(database_move.peers_white_percent), 1, self.color_black)
            self.screen.blit(white_label, self.relative(180, y+1))
        if database_move.peers_draw_percent > 20:
            draw_label = self.small_font.render(str(database_move.peers_draw_percent), 1, self.color_white)
            self.screen.blit(draw_label, self.relative(215, y+1))
        black_percent = 100 - database_move.peers_white_percent - database_move.peers_draw_percent
        if black_percent > 20:
            black_label = self.small_font.render(str(black_percent), 1, self.color_white)
            self.screen.blit(black_label, self.relative(248, y+1))
    
    def render_stockfish(self, stockfish, move_list : MoveList, is_white_turn):
        y = 160
        stockfish_label = self.font.render(stockfish.name, 1, self.color_draw)
        self.screen.blit(stockfish_label, self.relative(30, y-50))
        depth_label = self.font.render('Depth ' + stockfish.depth, 1, self.color_draw)
        self.screen.blit(depth_label, self.relative(180, y-50))
        if len(move_list.moves) == 0:
            return
        lines = [y-10]
        for move in move_list.moves:
            if move.san == '':
                continue
            self.render_move(move.san, move.uci, move_list.move_num, y)
            self.render_eval_bar(y, move.eval, move.is_checkmate, is_white_turn)
            lines.append(y+30)
            y += 40
        self.render_lines(lines)
    
    def render_database(self, move_list : MoveList):
        y = 629
        database_label = self.font.render("Opening Database", 1, self.color_draw)
        self.screen.blit(database_label, self.relative(30, y-50))
        if len(move_list.moves) == 0:
            return
        lines = [y-10]
        for move in move_list.moves:
            self.render_move(move.san, move.uci, move_list.move_num, y)
            self.render_database_move_info(y, move)
            lines.append(y+30)
            y += 40
        self.render_lines(lines)
    
    def render_button(self, text, on_click, x1, y1, x2, y2):
        color = self.color_draw
        if not self.hover_handled and self.mouse_in(x1, y1, x2, y2):
            self.hover_handled = True
            color = self.color_white
            if not self.click_handled:
                on_click()
                self.click_handled = True
        label = self.font.render(text, 1, color)
        self.screen.blit(label, self.relative((x1 + x2 - label.get_size()[0]) / 2, y1 + 10))
    
    def load_game(self):
        self.loading_game = not self.loading_game
    
    def load_fen_clip(self):
        fen = pygame.scrap.get("text/plain;charset=utf-8")
        if not fen: return
        fen = fen.decode()[::2]
        if len(fen) < 5:
            return
        fen = fen[:-4]
        if self.load_fen(fen):
            self.load_game()

    def load_pgn_clip(self):
        pgn = pygame.scrap.get("text/plain;charset=utf-8")
        if not pgn: return
        pgn = pgn.decode()[::2]
        if len(pgn) < 5:
            return
        pgn = pgn[:-4]
        pgn_handle = io.StringIO(pgn)
        if self.load_pgn(pgn_handle):
            self.load_game()
    
    def render_buttons(self):
        self.render_button('< Previous', self.pop_move, 0, 10, 150, 50)
        self.render_button('Start Position', self.startpos, 150, 10, 300, 50)
    
    def render_load_game_buttons(self):
        self.render_button('< Cancel', self.load_game, 0, 10, 300, 50)
        self.render_button('FEN from clipboard', self.load_fen_clip, 0, 130, 300, 170)
        self.render_button('PGN from clipboard', self.load_pgn_clip, 0, 180, 300, 220)
    
    def pgn_buttons(self):
        self.render_button('> Next     ', self.next_move, 0, 50, 150, 90)
        self.render_button('Unload Game', self.unload_game, 150, 50, 300, 90)

    def fen_buttons(self):
        self.render_button('FEN Position', self.fen_position, 0, 50, 150, 90)
        self.render_button('Unload Position', self.unload_game, 150, 50, 300, 90)
    
    def render_end(self, outcome):
        result = ''
        match outcome.winner:
            case None: result = 'Draw'
            case False: result = 'Black Wins'
            case True: result = 'White Wins'
        result_label = self.big_font.render(result, 1, self.color_white)
        self.screen.blit(result_label, self.relative(150 - result_label.get_size()[0] / 2, 400))
        reason = str(outcome.termination).split('.')[1]
        components = reason.lower().split('_')
        reason = ' '.join(x.title() for x in components)
        reason_label = self.font.render(reason, 1, self.color_white)
        self.screen.blit(reason_label, self.relative(150 - reason_label.get_size()[0] / 2, 450))
    
    def render_bg(self):
        s = pygame.Surface((300, self.height), pygame.SRCALPHA)
        s.fill(self.color_bg)
        self.screen.blit(s, self.top_left)
    
    def handle_ui(self, stockfish, move_num, database, is_white_turn, outcome, is_pgn_loaded, is_fen_loaded):
        if pygame.mouse.get_pressed()[0] and pygame.time.get_ticks() - self.click_time > 300:
            self.click_handled = False
            self.click_time = pygame.time.get_ticks() - 200
        self.move_hovered = ''
        self.hover_handled = False
        self.render_bg()
        if self.loading_game:
            self.render_load_game_buttons()
        else:
            if is_pgn_loaded:
                self.pgn_buttons()
            elif is_fen_loaded:
                self.fen_buttons()
            else:
                self.render_button('Load Game', self.load_game, 0, 50, 300, 90)
            self.render_buttons()
            if outcome == None:
                self.render_stockfish(stockfish, MoveList(stockfish.move_list, move_num), is_white_turn)
                self.render_database(MoveList(database.move_list, move_num))
            else:
                self.render_end(outcome)
        if not self.click_handled and self.move_hovered != '':
            self.make_move(self.move_hovered)
        # if self.hover_handled:
        #     pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        # else:
        #     pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        if not self.hover_handled:
            self.click_time = 9223372036854775807
        self.hover_handled = True
        self.click_handled = True
    
    def lmb_down(self):
        self.click_time = pygame.time.get_ticks()
        self.click_handled = False
    
    def mouse_motion(self, event):
        self.mouse_x = (event.pos[0] - self.top_left[0])
        self.mouse_y = (event.pos[1] - self.top_left[1])
        