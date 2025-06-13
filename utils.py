from random import shuffle

def shuffle_cards(deck: list):
    return shuffle(deck)

def get_options(wm, selected_card):
    options = set()
    for card in wm.table_cards:
        if card[0] == selected_card[0]:
            options.add((card,))

    if not options:
        move_card_value = wm.CARD_VALUES[selected_card[0]]
        for card in wm.table_cards:
            card_value = wm.CARD_VALUES[card[0]]
            for card2 in wm.table_cards:
                if not card == card2:
                    card2_value = wm.CARD_VALUES[card2[0]]
                    if (card_value+card2_value) == move_card_value:
                        options.add(tuple(wm.order_cards([card,card2])))
    return options

def work_out_end_game_totals(score_stack):
    totals = {
        "total_sevens": 0,
        "seven_d": 0,
        "total_cards": 0,
        "total_diamonds": 0
    }
    for card in score_stack:
        # check if 7D
        if card == "7D":
            totals["seven_d"]+=1
        # check if 7
        if card[0] == "7":
            totals["total_sevens"]+=1
        # check if D
        if card[1] == "D":
            totals["total_diamonds"]+=1
        # count total
        totals["total_cards"]+=1
    return totals
