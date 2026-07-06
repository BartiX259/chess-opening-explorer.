import requests
import threading

class DatabaseMove:
    uci : str = ''
    san : str = ''
    masters_percent : int = 0
    peers_white_percent : int = 0
    peers_draw_percent : int = 0

class DatabaseAccess:
    move_list : list[DatabaseMove] = []
    cache : dict = {}
    cache_entries = 50
    active_threads = 0
    opening_name : str = 'Start Position'
    no_moves_past_stack : str = 'asd'

    def __init__(self):
        try:
            with open("key.txt", "r") as key:
                self.token = key.read().strip()
        except:
            self.token = None

    def access_thread(self, move_stack, move_num):
        move_stack_str = ''
        masters_url = 'https://explorer.lichess.ovh/masters'
        peers_url = 'https://explorer.lichess.ovh/lichess?variant=standard&speeds=blitz,rapid,classical'
        if move_num > 0:
            move_stack_str += move_stack[0].uci()
            for m in move_stack[1:]:
                move_stack_str += ',' + m.uci()
            masters_url += '?play=' + move_stack_str
            peers_url += '&play=' + move_stack_str
        if self.no_moves_past_stack in move_stack_str:
            self.active_threads -= 1
            return
        if move_stack_str not in self.cache:
            headers = {}
            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
            masters_response = requests.get(masters_url, headers=headers)
            peers_response = requests.get(peers_url, headers=headers)
            self.active_threads -= 1
            if masters_response.status_code != 200 or peers_response.status_code != 200:
                if masters_response.status_code == 401:
                    print("Unauthorized")
                return
            if self.active_threads > 0:
                return
            masters_json = masters_response.json()
            peers_json = peers_response.json()
            if len(self.cache) < self.cache_entries:
                self.cache.update({move_stack_str : (masters_json, peers_json)})
        else:
            self.active_threads -= 1
            cached_jsons = self.cache[move_stack_str]
            masters_json = cached_jsons[0]
            peers_json = cached_jsons[1]
        if len(masters_json['moves']) == 0:
            self.no_moves_past_stack = move_stack_str
            return
        if self.active_threads > 0:
            return

        peers_moves = peers_json['moves']
        opening = peers_json['opening']
        if opening:
            self.opening_name = peers_json['opening']['name']
        elif move_num == 0:
            self.opening_name = 'Start Position'
        else:
            self.opening_name = ''
        peers_ucis = [m['uci'] for m in peers_moves]
        total_master_games = masters_json['white'] + masters_json['draws'] + masters_json['black']
        i = 0
        for move in masters_json['moves']:
            dmove = DatabaseMove()
            dmove.uci = move['uci']
            dmove.masters_percent = 100 * (move['white'] + move['draws'] + move['black']) // total_master_games
            if i == 8:
                break
            if dmove.uci in peers_ucis:
                id = peers_ucis.index(dmove.uci)
                total = peers_moves[id]['white'] + peers_moves[id]['draws'] + peers_moves[id]['black']
                dmove.peers_white_percent = 100 * peers_moves[id]['white'] // total
                dmove.peers_draw_percent = 100 * peers_moves[id]['draws'] // total
            else:
                continue
            dmove.san = move['san']
            self.move_list.append(dmove)
            i += 1

    def access(self, move_stack, move_num):
        self.move_list.clear()
        self.active_threads += 1
        threading.Thread(target=self.access_thread, daemon=True, args=(move_stack,move_num)).start()

