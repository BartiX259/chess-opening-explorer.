# from chessdotcom import get_player_games_by_month_pgn, Client

# Client.request_config["headers"]["User-Agent"] = (
#    "Test Python Application. "
# )
# #username = input("Enter username: ")
# username = "bartix259"
# response = get_player_games_by_month_pgn(username, 2024, 9)
# print(response.pgn)

import chess
import chess.pgn
import pygame
from stockfish import Stockfish
from rendering import Rendering
from board_interaction import BoardInteraction, RenderMove
from ui import UI
from board_ui import BoardUI
from database_access import DatabaseAccess


stockfish = Stockfish("E:\Programy\stockfish\stockfish-windows-x86-64-avx2.exe")
rendering = Rendering()
board_interaction = BoardInteraction()
ui = UI()
board_ui = BoardUI()
database = DatabaseAccess()

pygame.init()
PADDING = (50, 70)
WIDTH = 800 + 300 + 2 * PADDING[0]
HEIGHT = 800 + 2 * PADDING[1]
rendering.padding = PADDING
board_interaction.padding = PADDING
ui.top_left = (800 + 2 * PADDING[0], 0)
ui.height = HEIGHT
screen = pygame.display.set_mode([WIDTH, HEIGHT])
pygame.display.set_caption("Chess Opening App")
pygame.scrap.init()
pygame.scrap.set_mode(pygame.SCRAP_CLIPBOARD)
timer = pygame.time.Clock()
fps = 60
rendering.screen = screen
ui.screen = screen
ui.small_font = pygame.font.Font('Rubik-Regular.ttf', 15)
ui.font = pygame.font.Font('Rubik-Medium.ttf', 17)
ui.big_font = pygame.font.Font('Rubik-Regular.ttf', 30)
board_ui.screen = screen
board_ui.font = pygame.font.Font('Rubik-Medium.ttf', 17)

board = chess.Board()
fen = board.fen()
outcome = None
material = [0] * 6
move_num = 0
loaded_pgn = None
loaded_fen = None
is_custom_position = False
san_move_stack = []

def uci_to_san(uci):
    move = chess.Move.from_uci(uci)
    if move in board.legal_moves:
        return board.san(move)
    return ''

def ch_sq_to_sq(ch_sq):
    return chess.square_file(ch_sq) + 8 * (7 - chess.square_rank(ch_sq))

def uci_to_render_move(uci):
    ch_origin = chess.parse_square(uci[0:2])
    ch_target = chess.parse_square(uci[2:4])
    return RenderMove(ch_sq_to_sq(ch_origin), ch_sq_to_sq(ch_target))

def count_material():
    global material
    material[0] = 0
    for i in range(1, 6):
        value = 2 * i - 1
        if value == 5 or value == 7:
            value -= 2
        black = len(board.pieces(i, chess.BLACK))
        white = len(board.pieces(i, chess.WHITE))
        material[0] += (white - black) * value
        material[i] = white - black

def position_changed():
    global fen, board, stockfish, run, outcome, move_num
    stockfish.stop()
    outcome = board.outcome(claim_draw=True)
    move_num = len(board.move_stack)
    fen = board.fen()
    count_material()
    if move_num > 0:
        rendering.last_move = uci_to_render_move(board.peek().uci())
    else:
        rendering.last_move = None
    if outcome != None:
        print(outcome)
        rendering.update_piece_positions(fen)
        return
    if not is_custom_position:
        database.access(board.move_stack, move_num)
    else:
        database.opening_name = 'FEN Position'
        database.move_list = []
    rendering.stockfish_move = None
    stockfish.forget()
    stockfish.command("position fen " + fen)
    stockfish.start()
    rendering.update_piece_positions(fen)
    if board.is_check():
        ch_sq = board.king(board.turn)
        rendering.check_sq = ch_sq_to_sq(ch_sq)
    else:
        rendering.check_sq = -1

def make_move(uci):
    move = chess.Move.from_uci(uci)
    if move not in board.legal_moves: return
    san_move_stack.append(board.san(move))
    board.push(move)
    position_changed()

def pop_move():
    if move_num == 0: return
    san_move_stack.pop()
    board.pop()
    position_changed()

def pop_moves(n):
    global move_num
    for i in range(n):
        if move_num == 0: break
        san_move_stack.pop()
        board.pop()
        move_num -= 1
    position_changed()

def next_move():
    if not loaded_pgn: return
    i = 0
    for m in loaded_pgn.mainline_moves():
        if i >= move_num:
            san_move_stack.append(board.san(m))
            make_move(m.uci())
            break
        if m != board.move_stack[i]:
            pop_moves(move_num - i)
            san_move_stack.append(board.san(m))
            make_move(m.uci())
            break
        i += 1

def start_pos():
    global is_custom_position
    san_move_stack.clear()
    is_custom_position = False
    board.reset()
    position_changed()

def fen_position():
    global is_custom_position
    san_move_stack.clear()
    board.set_fen(loaded_fen)
    is_custom_position = True
    position_changed()

def load_fen(fen):
    global loaded_fen, board
    try:
        board.set_fen(fen)
        loaded_fen = fen
        fen_position()
    except:
        loaded_fen = None
        return False
    return True

def load_pgn(pgn):
    global loaded_pgn, board
    loaded_pgn = chess.pgn.read_game(pgn)
    if '?' in loaded_pgn.headers["Event"]:
        loaded_pgn = None
        return False
    for move in loaded_pgn.mainline_moves():
        board.push(move)
    position_changed()
    return True

def unload_game():
    global loaded_fen, loaded_pgn
    loaded_fen = None
    loaded_pgn = None

run = True

rendering.update_piece_positions(fen)
stockfish.uci_to_san = uci_to_san
stockfish.start()
last_ticks = pygame.time.get_ticks()
board_interaction.make_move = make_move
ui.make_move = make_move
ui.pop_move = pop_move
ui.next_move = next_move
ui.startpos = start_pos
ui.load_fen = load_fen
ui.load_pgn = load_pgn
ui.unload_game = unload_game
ui.fen_position = fen_position
board_ui.pop_moves = pop_moves
database.access(board.move_stack, move_num)

while run:
    timer.tick(fps)

    if ui.move_hovered != '':
        rendering.hover_move = uci_to_render_move(ui.move_hovered)
    else:
        rendering.hover_move = None
    rendering.render_with_interaction(board_interaction)
    
    ui.handle_ui(stockfish, move_num, database, board.turn == chess.WHITE, outcome, bool(loaded_pgn), bool(loaded_fen))
    board_ui.handle_ui(move_num, material, database.opening_name, san_move_stack)
    
    cur_ticks = pygame.time.get_ticks()
    if cur_ticks - last_ticks > 200:
        last_ticks = cur_ticks
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if outcome == None:
                    board_interaction.lmb_down(event, board)
                else:
                    board_interaction.clear_previews()
                ui.lmb_down()
                board_ui.lmb_down()
            elif event.button == 3:
                board_interaction.rmb_down(event)
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                board_interaction.lmb_up(event)
            elif event.button == 3:
                board_interaction.rmb_up(event)
        if event.type == pygame.MOUSEMOTION:
            board_interaction.mouse_motion(event)
            ui.mouse_motion(event)
            board_ui.mouse_motion(event)
            
    pygame.display.flip()

pygame.quit()