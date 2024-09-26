import subprocess
import threading

class StockfishMove:
    uci : str = ''
    san : str = ''
    is_checkmate : bool = False
    eval : int = 0

class Stockfish:
    name = ''
    running = False
    move_list : list[StockfishMove] = [StockfishMove(), StockfishMove(), StockfishMove()]
    depth : str = '0'
    engine : subprocess.Popen
    uci_to_san : callable

    def __init__(self, stockfish_path) -> None:
        self.engine = subprocess.Popen(stockfish_path, 
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            shell=True, universal_newlines=True)
        self.command('uci')
        out = self.read_output()
        for line in out:
            if line.startswith('id name'):
                self.name = line[8:]
        if self.name.strip() == '':
            self.name = 'Engine'
        self.command('setoption name MultiPV value 3')

    def thread(self):
        while self.running:
            output = self.engine.stdout.readline().strip()
            if 'info depth' in output and 'currmove' not in output:
                parts = output.split()
                multipv = 0
                self.depth = parts[parts.index('depth') + 1]
                if 'multipv' in parts:
                    multipv = int(parts[parts.index('multipv') + 1]) - 1
                if 'pv' in parts:
                    pv_index = parts.index('pv')
                    if pv_index + 1 < len(parts):
                        self.move_list[multipv].uci = parts[pv_index + 1]
                        self.move_list[multipv].san = self.uci_to_san(self.move_list[multipv].uci)
                if 'score' in parts:
                    score_index = parts.index('score')
                    self.move_list[multipv].is_checkmate = parts[score_index + 1] == 'mate'
                    self.move_list[multipv].eval = int(parts[score_index + 2])

    def start(self):
        self.running = True
        self.engine.stdin.write('go depth 22\n')
        self.engine.stdin.flush()
        threading.Thread(target=self.thread, daemon=True).start()

    def stop(self):
        self.running = False
        self.engine.stdin.write('stop\n')
        self.engine.stdin.flush()
    
    def command(self, command):
        self.engine.stdin.write(command + '\n')
        self.engine.stdin.flush()
    
    def read_output(self):
        lines = []
        while True:
            output = self.engine.stdout.readline().strip()
            if output == '':
                break
            lines.append(output)
        return lines
    
    def forget(self):
        self.move_list = [StockfishMove(), StockfishMove(), StockfishMove()]