import pygame
from board_interaction import RenderSquare, RenderMove
from arrow import draw_arrow

class Rendering:
    padding : tuple = (0, 0)
    color_bg = '#161512'
    color_dark_tile = '#B58863'
    color_light_tile = '#F0D9B5'
    color_sel = '#799351cc'
    color_highlight = '#EE4E4Eaa'
    color_last_move = '#FFEA77aa'
    piece_positions = []
    screen : pygame.Surface
    check_sq = -1
    hover_move : RenderMove = None
    last_move : RenderMove = None

    piece_images = [pygame.image.load('assets/pieces/bw.png'), pygame.image.load('assets/pieces/kw.png'), pygame.image.load('assets/pieces/nw.png'), pygame.image.load('assets/pieces/pw.png'), pygame.image.load('assets/pieces/qw.png'), pygame.image.load('assets/pieces/rw.png'), pygame.image.load('assets/pieces/bb.png'), pygame.image.load('assets/pieces/kb.png'), pygame.image.load('assets/pieces/nb.png'), pygame.image.load('assets/pieces/pb.png'), pygame.image.load('assets/pieces/qb.png'), pygame.image.load('assets/pieces/rb.png')]
    piece_images = [pygame.transform.smoothscale(p, [90, 90]) for p in piece_images]
    image_sel_sq = pygame.transform.smoothscale(pygame.image.load('assets/pieces/sel_sq.png'), [100, 100])
    image_sel_sq.fill(color_sel, special_flags=pygame.BLEND_RGBA_MULT)

    def addv(self, v1, v2):
        return (v1[0] + v2[0], v1[1] + v2[1])

    def update_piece_positions(self, fen):
        self.piece_positions.clear()
        sq = 0
        i = 0
        while sq < 64 and i < 72:
            char = fen[i]
            if char.isdigit():
                sq += int(char)
            elif char != '/':
                c = ord(char)
                black = int(c > 90)
                x = c - 66 - 32 * black
                piece_id = int(0.02*x*x) + 6 * black
                self.piece_positions.append((piece_id << 6) | sq)
                sq += 1
            i += 1
    
    def render_bg(self):
        self.screen.fill(self.color_bg)

    def render_board(self):
        dark_tile = False
        for sq in range(64):
            col = sq % 8
            row = sq // 8
            color = self.color_dark_tile if dark_tile else self.color_light_tile
            s = pygame.Surface((100, 100))
            s.fill(color)
            self.screen.blit(s, self.addv((col * 100, row * 100), self.padding))
            dark_tile = not dark_tile
            if col == 7:
                dark_tile = not dark_tile
    
    def render_pieces(self, ignored_sq_array):
        held_id = -1
        for p in self.piece_positions:
            piece_id = p >> 6
            sq = p & 63
            col = sq % 8
            row = sq // 8
            if sq in ignored_sq_array:
                continue
            self.screen.blit(self.piece_images[piece_id], self.addv((col * 100 + 5, row * 100 + 5), self.padding))
        if held_id != -1:
            self.screen.blit(self.piece_images[held_id], [p - 45 for p in pygame.mouse.get_pos()])
    
    def render_held_piece(self, selected_sq):
        held_piece_position = next(p for p in self.piece_positions if (p & 63) == selected_sq)
        piece_id = held_piece_position >> 6
        self.screen.blit(self.piece_images[piece_id], [p - 45 for p in pygame.mouse.get_pos()])
    
    def render_highlight(self, sq, color):
        col = sq % 8
        row = sq // 8
        s = pygame.Surface((100, 100), pygame.SRCALPHA)
        s.fill(color)
        self.screen.blit(s, self.addv((col * 100, row * 100), self.padding))
    
    def render_check(self):
        if self.check_sq == -1: return
        self.render_highlight(self.check_sq, self.color_highlight)
    
    def render_legal_moves(self, square_array : list[RenderSquare]):
        for m in square_array:
            if m.is_piece:
                self.screen.blit(self.image_sel_sq, self.addv((m.x * 100, m.y * 100), self.padding))
            else:
                circ = pygame.Surface((30, 30), pygame.SRCALPHA)
                pygame.draw.circle(circ, self.color_sel, (15, 15), 15)
                self.screen.blit(circ, self.addv((m.x * 100 + 35, m.y * 100 + 35), self.padding))

    def render_promotion(self, origin_sq, target_sq):
        col = origin_sq % 8
        row = origin_sq // 8
        s = pygame.Surface((100, 100), pygame.SRCALPHA)
        s.fill(self.color_sel)
        self.screen.blit(s, self.addv((col * 100, row * 100), self.padding))
        col = target_sq % 8
        row = target_sq // 8
        sign = 1 if row == 0 else -1
        for i in range(4):
            s = pygame.Surface((100, 100), pygame.SRCALPHA)
            s.fill('light gray')
            self.screen.blit(s, self.addv((col * 100, (row + i * sign) * 100), self.padding))
            piece_id = 0
            match i:
                case 0: piece_id = 4
                case 1: piece_id = 2
                case 2: piece_id = 5
            if sign == -1:
                piece_id += 6
            self.screen.blit(self.piece_images[piece_id], self.addv((col * 100 + 5, (row + i * sign) * 100 + 5), self.padding))
    
    def render_arrow(self, origin_sq, target_sq):
        if origin_sq == -1 or target_sq == -1 or origin_sq == target_sq:
            return
        s = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        og_col = origin_sq % 8
        og_row = origin_sq // 8
        tg_col = target_sq % 8
        tg_row = target_sq // 8
        draw_arrow(s, pygame.Vector2(og_col * 100 + self.padding[0] + 50, og_row * 100 + self.padding[1] + 50), pygame.Vector2(tg_col * 100 + self.padding[0] + 50, tg_row * 100 + self.padding[1] + 50), self.color_highlight, 13, 40, 30, 0.15)
        self.screen.blit(s, (0, 0))


    def render_with_interaction(self, board_interaction):
        self.render_bg()
        self.render_board()
        self.render_check()
        if self.last_move != None:
            self.render_highlight(self.last_move.origin_sq, self.color_last_move)
            self.render_highlight(self.last_move.target_sq, self.color_last_move)
        ignored_sq_array = []
        if board_interaction.is_holding_selected:
            ignored_sq_array.append(board_interaction.selected_sq)
        if board_interaction.is_piece_selected():
            self.render_highlight(board_interaction.selected_sq, self.color_sel)
            if not board_interaction.is_requesting_promotion:
                self.render_legal_moves(board_interaction.render_legal_squares)
        
        cur_preview : RenderMove = None
        if board_interaction.cur_move_preview != None and board_interaction.cur_move_preview not in board_interaction.render_preview_moves:
            cur_preview = board_interaction.cur_move_preview
        
        if cur_preview != None and cur_preview.origin_sq == cur_preview.target_sq:
            self.render_highlight(cur_preview.origin_sq, self.color_highlight)
        
        for m in board_interaction.render_preview_moves:
            if m.origin_sq == m.target_sq:
                self.render_highlight(m.origin_sq, self.color_highlight)

        self.render_pieces(ignored_sq_array)

        if self.hover_move != None:
            self.render_arrow(self.hover_move.origin_sq, self.hover_move.target_sq)

        if cur_preview != None and cur_preview.origin_sq != cur_preview.target_sq:
            self.render_arrow(cur_preview.origin_sq, cur_preview.target_sq)

        for m in board_interaction.render_preview_moves:
            if m.origin_sq != m.target_sq:
                self.render_arrow(m.origin_sq, m.target_sq)

        if board_interaction.is_holding_selected:
            self.render_held_piece(board_interaction.selected_sq)
        
        if board_interaction.is_requesting_promotion:
            self.render_promotion(board_interaction.selected_sq, board_interaction.target_sq)
    
    def render_simple(self):
        self.render_bg()
        self.render_board()
        self.render_check()
        if self.last_move != None:
            self.render_highlight(self.last_move.origin_sq, self.color_last_move)
            self.render_highlight(self.last_move.target_sq, self.color_last_move)
        self.render_pieces([])
        
