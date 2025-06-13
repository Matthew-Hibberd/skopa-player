from utils import shuffle_cards, work_out_end_game_totals

class Deck:
    def __init__(self):
        self.BASE_DECK = [
            "AH", "2H", "3H", "4H", "5H", "6H", "7H", "JH", "QH", "KH",
            "AD", "2D", "3D", "4D", "5D", "6D", "7D", "JD", "QD", "KD",
            "AC", "2C", "3C", "4C", "5C", "6C", "7C", "JC", "QC", "KC",
            "AS", "2S", "3S", "4S", "5S", "6S", "7S", "JS", "QS", "KS"
        ]
        self.cards = [
            "AH", "2H", "3H", "4H", "5H", "6H", "7H", "JH", "QH", "KH",
            "AD", "2D", "3D", "4D", "5D", "6D", "7D", "JD", "QD", "KD",
            "AC", "2C", "3C", "4C", "5C", "6C", "7C", "JC", "QC", "KC",
            "AS", "2S", "3S", "4S", "5S", "6S", "7S", "JS", "QS", "KS"
        ]
    def shuffle(self):
        shuffle_cards(self.cards)
        return self.cards

    def draw(self, number_of_cards):
        drawn_cards = self.cards[:number_of_cards]
        self.cards = self.cards[number_of_cards:]
        return drawn_cards


class WorldManager:
    CARD_VALUES = {
        "K":10,
        "Q":9,
        "J":8,
        "7":7,
        "6":6,
        "5":5,
        "4":4,
        "3":3,
        "2":2,
        "A":1,
    }
    starting_hand_player_1 = []
    starting_hand_player_2 = []
    starting_table_cards = []


    def __init__(self,player1,player2):
        # players
        self.player_1 = player1("Player 1")
        self.player_2 = player2("Player 2")
        # global
        self.round = 0
        self.table_cards = []
        self.current_deck = Deck()
        self.playing = True
        self.current_player = self.player_1
        self.last_player_to_pick_up = None
        self.move_history = []

    def reset_game(self):
        # players
        self.player_1 = type(self.player_1)("Player 1")
        self.player_2 = type(self.player_2)("Player 2")
        # global
        self.round = 0
        self.table_cards = []
        self.current_deck = Deck()
        self.current_deck.shuffle()
        self.playing = True
        self.current_player = self.player_1
        self.last_player_to_pick_up = None
        self.move_history = []


    def get_current_game_state(self, player_name):
        if self.player_1.name == player_name:
            current_player = self.player_1
        else:
            current_player = self.player_2
        return {
            "hand": current_player.hand,
            "table_cards": self.table_cards,
            "move_history": self.move_history,
            "starting_hand_player_1": self.starting_hand_player_1,
            "starting_hand_player_2": self.starting_hand_player_2,
            "starting_table_cards": self.starting_table_cards
        }

    def get_current_full_game_state(self, player_name):
        if self.player_1.name == player_name:
            current_player = self.player_1
            other_player = self.player_2
        else:
            current_player = self.player_2
            other_player = self.player_1
        return {
            "current_player_hand": current_player.hand,
            "other_player_hand": other_player.hand,
            "current_player_score_stack": self.current_player.pile,
            "other_player_score_stack": other_player.pile,
            "table_cards": self.table_cards,
        }

    def order_cards(self, cards: list):
        sorted_list = []
        while cards:
            smallest_value = self.CARD_VALUES[cards[0][0]]
            smallest = cards[0]
            for card in cards[1:]:
                if self.CARD_VALUES[card[0]] < smallest_value:
                    smallest = card
            sorted_list.append(smallest)
            cards.remove(smallest)
        return sorted_list

    def is_move_valid(self, player, move: str):
        return move in player.hand

    def pick_up_cards_check(self, move):
        if len(self.table_cards) == 0:
            return []
        options = set()
        for card in self.table_cards:
            if card[0] == move[0]:
                options.add((card,))

        if not options:
            move_card_value = self.CARD_VALUES[move[0]]
            for card in self.table_cards:
                card_value = self.CARD_VALUES[card[0]]
                for card2 in self.table_cards:
                    if not card == card2:
                        card2_value = self.CARD_VALUES[card2[0]]
                        if (card_value+card2_value) == move_card_value:
                            options.add(tuple(self.order_cards([card,card2])))

        if not options:
            return []
        elif len(options) == 1:
            return list(list(options)[0])
        else:
            count = 0
            for option in options:
                count += 1
                print(f"{count}) {list(option)}")
            option_number = 0
            while not (option_number-1) in list(range(count)):
                option_number = self.current_player.choose_option(options, self.get_current_game_state(self.current_player.name))
                try:
                    option_number = int(option_number)
                except:
                    option_number = 0
            return list(list(options)[option_number-1])


    def do_player_move(self, player):

        valid_move = False
        while not valid_move:
            move=player.choose_move(player.hand, self.get_current_game_state(self.current_player.name))
            if not move == "pile":
                valid_move = self.is_move_valid(player, move)
        self.make_move(self.current_player,move)
        return move

    def make_move(self, player, move, combo_raw_option=None):
        print(f"Debug: {player.name} {player.hand}")
        print(f"Debug: {move}")
        player.hand.remove(move)
        move_string = f"{move}"
        picked_up_cards = combo_raw_option if combo_raw_option else self.pick_up_cards_check(move)
        print(f"combo_raw_option: {combo_raw_option}")
        print(f"Picked cards: {picked_up_cards}")
        if picked_up_cards:
            move_string+=f"<{picked_up_cards}"
            for i in picked_up_cards:
                self.table_cards.remove(i)
            player.pile.append(move)
            for card in picked_up_cards:
                player.pile.append(card)
                self.last_player_to_pick_up = player
            if not len(self.table_cards):
                move_string="*"+move_string
                print("SKOPA!")
                player.skopa_count+=1
        else:
            self.table_cards.append(move)
        self.move_history.append(move_string)
        if self.current_player == self.player_1:
            self.current_player = self.player_2
        else:
            self.current_player = self.player_1

    def start_game(self):
        while self.playing:
            self.round+=1
            print(f"Round {self.round}:")
            self.do_player_move(self.player_1)
            self.do_player_move(self.player_2)
            print("======================")
            if not (self.player_1.hand and self.player_2.hand):
                if not self.current_deck.cards:
                    self.playing=False
                else:
                    self.deal_player_hands()
        print("Game Over")
        for i in self.table_cards:
            self.last_player_to_pick_up.pile.append(i)
        self.determine_winner()

    def calculate_score(self, player):
        print(f"{player.name}'s score stack:\n{player.pile}")
        result = work_out_end_game_totals(player.pile)
        result["skopa_count"] = player.skopa_count
        return result

    def determine_winner(self):
        result_p1 = self.calculate_score(self.player_1)
        print(result_p1)
        result_p2 = self.calculate_score(self.player_2)
        print(result_p2)
        p1_score = 0
        p2_score = 0
        if result_p1["total_cards"] > result_p2["total_cards"]:
            p1_score+=1
        elif result_p1["total_cards"] < result_p2["total_cards"]:
            p2_score+=1

        if result_p1["total_sevens"] > result_p2["total_sevens"]:
            p1_score+=1
        elif result_p1["total_sevens"] < result_p2["total_sevens"]:
            p2_score+=1

        if result_p1["total_diamonds"] > result_p2["total_diamonds"]:
            p1_score+=1
        elif result_p1["total_diamonds"] < result_p2["total_diamonds"]:
            p2_score+=1

        p1_score+=result_p1["seven_d"]
        p2_score+=result_p2["seven_d"]

        p1_score+=result_p1["skopa_count"]
        p2_score+=result_p2["skopa_count"]

        print(f"{self.player_1.name}'s score: {p1_score}")
        print(f"{self.player_2.name}'s score: {p2_score}")
        if p1_score == p2_score:
            print("It's a tie!")
        elif p1_score > p2_score:
            print(f"{self.player_1.name} wins!")
        else:
            print(f"{self.player_2.name} wins!")

    def set_up_game(self):
        self.current_deck.shuffle()
        self.deal_player_hands()
        self.starting_hand_player_1 = self.player_1.hand
        self.starting_hand_player_2 = self.player_2.hand
        self.deal_table_cards()
        self.starting_table_cards = self.table_cards

    def deal_player_hand(self, player):
        player.hand = self.current_deck.draw(3)

    def deal_table_cards(self):
        self.table_cards = self.current_deck.draw(4)

    def deal_player_hands(self):
        self.deal_player_hand(self.player_1)
        self.deal_player_hand(self.player_2)
