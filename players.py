from random import shuffle
from models import WorldManager
from utils import get_options
import ast



class UserPlayer:
    name = ""
    hand = []
    pile = []
    skopa_count = 0
    def __init__(self, name):
        self.name = name
        self.hand = []
        self.pile = []
        self.skopa_count = 0
    def choose_move(self, choices, game_state):
        print("======================")
        print(f"Table: {game_state['table_cards']}")
        print("======================")
        print(f"{self.name}'s hand {game_state['hand']}")
        move = input(f"{self.name}'s turn:")
        if move == "pile":
            print(f"Pile({len(self.pile)}): {self.pile}")
        return move
    def choose_option(self, options, game_state):
        option = input(f"Pick an option number (e.g. 1):")
        return option


class RandomPlayer(UserPlayer):
    def __init__(self, name):
        self.name = name
    def choose_move(self, choices, game_state):
            indexes = list(range(len(choices)))
            shuffle(indexes)
            return choices[indexes[0]]

    def choose_option(self, options, game_state):
        indexes = list(range(len(options)))
        shuffle(indexes)
        return str(indexes[0])


class TreeSearchPlayer(RandomPlayer):
    local_wm = WorldManager(RandomPlayer,RandomPlayer)
    tree_visualization = dict()
    our_player = None
    def get_wm_to_game_state(self, game_state):
        self.local_wm.player_1.hand = game_state["starting_hand_player_1"]
        self.local_wm.player_2.hand = game_state["starting_hand_player_2"]
        self.local_wm.table_cards = game_state["starting_table_cards"]
        move_history = game_state["move_history"]
        print(f"Debug: Move History: {move_history}")
        for i in move_history:
            full_move = i.split("<")
            print(f"Debug: Full move {full_move}")
            print(f"Debug: Current player {self.local_wm.current_player.name}")
            options = get_options(self.local_wm, i)
            print(f"Debug: Options: {options}")
            if options:
                self.local_wm.make_move(self.local_wm.current_player, full_move[0],ast.literal_eval(full_move[1]))
            else:
                self.local_wm.make_move(self.local_wm.current_player, full_move[0])
    def search_tree_initial(self,game_state, player_hand):
        self.get_wm_to_game_state(game_state)
        print(self.local_wm.current_player.hand == player_hand)
    def choose_move(self, choices, game_state):
        self.search_tree_initial(game_state, choices)
        return super().choose_move(choices, game_state)
    def choose_option(self, options, game_state):
        return super().choose_option(options, game_state)
