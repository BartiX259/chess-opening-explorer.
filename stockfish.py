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
        try:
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
        except Exception as e:
            print(f"Couldn't load stockfish: {e}")
            self.name = 'No Engine'
            self.engine = None

    def thread(self):
        if not self.engine:
            return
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
        if not self.engine:
            return
        self.running = True
        self.engine.stdin.write('go depth 22\n')
        self.engine.stdin.flush()
        threading.Thread(target=self.thread, daemon=True).start()

    def stop(self):
        if not self.engine:
            return
        self.running = False
        self.engine.stdin.write('stop\n')
        self.engine.stdin.flush()

    def command(self, command):
        if not self.engine:
            return
        self.engine.stdin.write(command + '\n')
        self.engine.stdin.flush()

    def read_output(self):
        if not self.engine:
            return
        lines = []
        while True:
            output = self.engine.stdout.readline().strip()
            if output == '':
                break
            lines.append(output)
        return lines

    def forget(self):
        if not self.engine:
            return
        self.move_list = [StockfishMove(), StockfishMove(), StockfishMove()]
