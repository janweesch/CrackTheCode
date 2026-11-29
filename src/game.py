import random
from src.utils.utils import generate_code
from src.computer.algorithms import BruteForce, Backtracking, BinarySearch, Random
from src.player.player import HumanPlayer
from src.player.player import Player
from src.utils.utils import get_code, get_mode

class Game:
    """Class for the game. It creates the players, switches between them and compares the guesses with the codes.
    Args:
        code_length: Number of digits of the secret codes.
    """

    class Logger:
        """Class for printing the game to the console.
        Args:
            game: A game instant.
        """
        # width of one column in the output table
        OUTPUT_SPACE = 50
        # width of the victory message box
        WIDTH = 50

        def __init__(self, game):
            self.game = game

        def log_table(self, guess: str, match: int, secret = True):

            print(end="\r")
            guess = guess if not secret else len(guess)*"*"
            print(f"{self.game.get_current_player().who_am_i():{Game.Logger.OUTPUT_SPACE}s}"f"{guess:{Game.Logger.OUTPUT_SPACE}s}"f"{match}")

        def log_victory(self):
            width = Game.Logger.WIDTH
            player = self.game.get_current_player().who_am_i()
            guesses = self.game.get_current_player().get_guess_counter()

            print("*" * width)
            print(f"*{'CONGRATULATIONS!':^{width - 2}}*")
            print(f"*{f'{player} has won after {guesses} guess(es)':^{width - 2}}*")
            print("*" * width)

    def __init__(self, code_length: int=4):

        # tuple of the two players
        self._players = ()
        # index of the player whose turn it is, chosen randomly at the start
        self._current_player = random.randint(1, 1000000) % 2
        # number of digits of the secret codes
        self._code_length = code_length
        # "c" against the computer, "p" against another player
        self.game_mode = None

    def select_game_mode(self) -> None:

        self.game_mode = get_mode(prompt="Playing against Computer[c] or another Player[p]?", selection=['c', 'p'])

    @staticmethod
    def create_player() -> HumanPlayer:
        """Creates a human player. The name and the secret code are entered via the console.
        Returns: The created human player.
        """

        print("Enter your name:", end =" ")
        name = input()

        code = get_code(code_length=4, secret=True, name=name)
        return HumanPlayer(name=name, code=code)

    def create_computer_player(self) -> Player:
        """Creates a computer player with the algorithm selected via the console and a random secret code.
        Returns: The created computer player.
        """

        algo = get_mode(prompt="Select the algorithm:\nRandom [R]\nBruteForce [F]\nBacktracking [B]\nBinarySearch [S]\n", selection=['R', 'F', 'B', 'S'])
        match algo:
            case 'R':
                return Random(code=generate_code(code_length=self._code_length), game=self)
            case 'F':
                return BruteForce(code=generate_code(code_length=self._code_length), game=self)
            case 'B':
                return Backtracking(code=generate_code(code_length=self._code_length), game=self)
            case 'S':
                return BinarySearch(code=generate_code(code_length=self._code_length), game=self)

    def set_current_player(self) -> None:
        self._current_player = 1 - self._current_player

    def get_current_player(self) -> Player:
        """Gets the player whose turn it is.
        Returns: The current player.
        """
        return self._players[self._current_player]

    def compare_code(self, guess: str) -> int:
        """Compares the guess with the code of the opponent.
        Args:
            guess: Guess of the current player.
        Returns: Number of digits in the correct position.
        """

        # count the positions where the guess matches the code of the opponent
        match = 0
        for i, j in zip(guess, self._players[1-self._current_player].get_code()):
            if i==j:
                match+=1

        return match

    def game_loop(self):

        # create the players depending on the game mode
        self.select_game_mode()
        self._players = (self.create_player(), self.create_computer_player()) if self.game_mode == "c" else (self.create_player(), self.create_player())

        # create the logger and make the first guess of the randomly chosen player
        logger = Game.Logger(self)
        guess = self.get_current_player().next_guess()

        match = self.compare_code(guess=guess)
        logger.log_table(guess=guess, match=match)

        # players take turns until one of them has guessed the whole code
        while match < self._code_length:

            self.set_current_player()
            guess = self.get_current_player().next_guess()

            match = self.compare_code(guess=guess)
            logger.log_table(guess=guess, match=match)

        logger.log_victory()

if __name__=="__main__":
    crackthecode = Game(code_length=4)
    crackthecode.game_loop()