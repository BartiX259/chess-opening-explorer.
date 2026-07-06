import pygame

class BoardUI:
    color_text = '#cccccc'
    color_dim = '#999999'
    color_white = '#ffffff'
    screen : pygame.Surface
    font : pygame.font
    mouse_x : int = -1
    mouse_y : int = -1
    hover_handled = True
    click_handled = True
    pop_moves : callable
    small_piece_images = [pygame.image.load('assets/pieces/pw.png'), pygame.image.load('assets/pieces/nw.png'), pygame.image.load('assets/pieces/bw.png'), pygame.image.load('assets/pieces/rw.png'), pygame.image.load('assets/pieces/qw.png'), pygame.image.load('assets/pieces/pwi.png'), pygame.image.load('assets/pieces/nwi.png'), pygame.image.load('assets/pieces/bwi.png'), pygame.image.load('assets/pieces/rwi.png'), pygame.image.load('assets/pieces/qwi.png')]
    small_piece_images = [pygame.transform.smoothscale(p, [25, 25]) for p in small_piece_images]
    
    def mouse_in(self, x1, y1, x2, y2):
        return x1 <= self.mouse_x <= x2 and y1 <= self.mouse_y <= y2
     
    def render_material(self, material):
        y = 25
        mat_str = ''
        who_is_up = 1
        if material[0] == 0:
            mat_str += 'Material is Equal'
            if material != [0] * 6:
                mat_str += '. White has '
            else:
                who_is_up = 0
        elif material[0] > 0:
            mat_str += 'White is up '
        else:
            mat_str += 'Black is up '
            who_is_up = -1
        
        label = self.font.render(mat_str, 1, self.color_text)

        if who_is_up != 0:
            has_comp = False
            x = label.get_size()[0] + 50
            for i in range(1, 6):
                up = material[i] * who_is_up
                if up > 0:
                    id = i + (4 if who_is_up == 1 else -1)
                    for j in range(up):
                        self.screen.blit(self.small_piece_images[id], (x, y-3))
                        x += 8
                    x += 15
                elif up < 0:
                    has_comp = True
            if has_comp:
                for_label = self.font.render(' for ', 1, self.color_text)
                self.screen.blit(for_label, (x, y))
                x += for_label.get_size()[0]
                who_is_up = -who_is_up
                for i in range(1, 6):
                    up = material[i] * who_is_up
                    if up > 0:
                        id = i + (4 if who_is_up == 1 else -1)
                        for j in range(up):
                            self.screen.blit(self.small_piece_images[id], (x, y-3))
                            x += 8
                        x += 15
        self.screen.blit(label, (50, y))
    
    def render_opening_name(self, opening_name):
        label = self.font.render(opening_name, 1, self.color_text)
        self.screen.blit(label, (50, 890))
        return label.get_size()[0] + 50
    
    def render_move_stack(self, san_move_stack, move_num, width):
        x = 850
        i = move_num
        for san in san_move_stack[::-1]:
            if i % 2 == 0: x -= 3
            label = self.font.render(san + ' ', 1, self.color_text if i != move_num else self.color_white)
            size = label.get_size()[0]
            x -= size
            if i == move_num:
                s = pygame.Surface((size + 10, 26))
                s.fill(self.color_dim)
                self.screen.blit(s, (x - 7, 887))
            elif not self.hover_handled and self.mouse_in(x, 880, x + size, 920):
                self.hover_handled = True
                if not self.click_handled:
                    self.pop_moves(move_num - i)
                label = self.font.render(san + ' ', 1, self.color_white)
            self.screen.blit(label, (x, 890))
            if i == move_num: x -= 8
            if i % 2 == 1:
                move_label = self.font.render(str((i // 2) + 1) + '. ', 1, self.color_dim)
                x -= move_label.get_size()[0]
                self.screen.blit(move_label, (x, 890))
            i -= 1
            if x < width:
                break
        if x < width:
            s = pygame.Surface((width - x, 40))
            s.fill('#161512')
            self.screen.blit(s, (x, 890))

    def handle_ui(self, move_num, material, opening_name, san_move_stack):
        self.hover_handled = False
        self.render_material(material)
        opening_label = self.font.render(opening_name, 1, self.color_text)
        self.render_move_stack(san_move_stack, move_num, max(500, opening_label.get_size()[0] + 80))
        self.screen.blit(opening_label, (50, 890))
        if self.hover_handled:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        self.hover_handled = True
        self.click_handled = True
    
    def lmb_down(self):
        self.click_handled = False
    
    def mouse_motion(self, event):
        self.mouse_x = (event.pos[0])
        self.mouse_y = (event.pos[1])
        
