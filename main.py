from flask import Flask, render_template, request, redirect, url_for
from players import UserPlayer, RandomPlayer
from models import WorldManager
from utils import get_options

app = Flask(__name__)
wm = WorldManager(UserPlayer, RandomPlayer)
wm.set_up_game()

@app.route('/restart')
def restart():
    wm.reset_game()
    wm.set_up_game()
    return redirect(url_for("game"))

@app.route("/", methods=["GET", "POST"])
def game():
    options = []
    selected_card = None
    wm.round+=1
    if request.method == "POST":
        if wm.current_player == wm.player_1:
            selected_card = request.form.get("card")
            combo_raw = request.form.get("combo")
            if combo_raw:
                wm.make_move(wm.player_1, selected_card, combo_raw.split(","))
                game_state = wm.get_current_full_game_state(wm.player_1.name)
                return redirect(url_for("game"))
            selected_card = request.form.get("card")
            if len(wm.table_cards) > 0:
                # Add get_options
                options = get_options(wm,selected_card)

                if len(options)>1:
                    game_state = wm.get_current_full_game_state(wm.player_1.name)
                    return render_template("game.html",
                                        current_player_hand=game_state["current_player_hand"],
                                        table_cards=game_state["table_cards"],
                                        other_player_hand=game_state["other_player_hand"],
                                        player_score_stack=game_state["current_player_score_stack"],
                                        opponent_score_stack=game_state["other_player_score_stack"],
                                        selected_card=selected_card,
                                        options=options
                    )
            valid_move = wm.is_move_valid(wm.player_1, selected_card)
            if valid_move:
                wm.make_move(wm.player_1,selected_card)
                game_state = wm.get_current_full_game_state(wm.player_1.name)
        return redirect(url_for("game"))
    if wm.current_player == wm.player_2:
        wm.do_player_move(wm.player_2)
    if not (wm.player_1.hand and wm.player_2.hand):
        if not wm.current_deck.cards:
            wm.playing=False
        else:
            wm.deal_player_hands()
    if wm.playing:
        game_state = wm.get_current_full_game_state(wm.player_1.name)
        return render_template("game.html",
                           current_player_hand=game_state["current_player_hand"],
                           table_cards=game_state["table_cards"],
                           other_player_hand=game_state["other_player_hand"],
                           player_score_stack=game_state["current_player_score_stack"],
                           opponent_score_stack=game_state["other_player_score_stack"],
                           selected_card=None,
                           options=[])
    else:
        if wm.table_cards:
            for i in wm.table_cards:
                wm.last_player_to_pick_up.pile.append(i)
            wm.table_cards = []
        result_p1 = wm.calculate_score(wm.player_1)
        result_p2 = wm.calculate_score(wm.player_2)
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

        if p1_score == p2_score:
            final_result = "It's a tie!"
        elif p1_score > p2_score:
            final_result = f"You won!"
        else:
            final_result = "You lost!"
        return render_template(
            'game_over.html',
            player_score_stack=wm.player_1.pile,
            opponent_score_stack=wm.player_2.pile,
            player_stats=result_p1,
            opponent_stats=result_p2,
            player_score=p1_score,
            opponent_score=p2_score,
            final_result=final_result
        )



# Cloud Functions entry point
import functions_framework

@functions_framework.http
def app_entry_point(request):
    return app(request.environ, start_response=lambda status, headers: (status, headers, []))