from models import WorldManager
from players import UserPlayer, RandomPlayer, TreeSearchPlayer

if __name__ == "__main__":
    print("Skopa start:")
    wm = WorldManager(UserPlayer, TreeSearchPlayer)
    wm.set_up_game()
    wm.start_game()
