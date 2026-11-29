from abc import ABC, abstractmethod
from src.utils.utils import get_code

class Player(ABC):
    """Abstract base class for all players. Every player (human or computer) has to make guesses, own a secret code,
    have a name and count its guesses.
    """

    @abstractmethod
    def next_guess(self) -> str:
        """Makes the next guess.
        Returns: The next guess.
        """
        pass

    @abstractmethod
    def get_code(self) -> str:
        """Gets the secret code of the player.
        Returns: Secret code of the player.
        """
        pass

    @abstractmethod
    def who_am_i(self) -> str:
        """Gets the name of the player.
        Returns: Name of the player.
        """
        pass

    @abstractmethod
    def get_guess_counter(self) -> int:
        """Gets the number of guesses.
        Returns: Number of guesses made by the player.
        """
        pass

class HumanPlayer(Player):
    """Class for a human Player. The guesses are entered by the user via the console.
    Args:
        name: Name of the player. It is shown in the output table and in the victory message.
        code: Secret code of the player. This code will be used to be compared with the other player guess.
    """

    def __init__(self, name:str, code:str):

        self._name = name
        self._code = code
        self._guess_counter = 0 # number of guesses made by the player

    def next_guess(self) -> str:
        """Reads the next guess from the console and increments the guess counter.
        Returns: Guess entered by the player.
        """
        self._guess_counter += 1
        return get_code(code_length=len(self._code), name=self._name)

    def get_code(self) -> str:
        """Gets the secret code of the player.
        Returns: Secret code of the player.
        """
        return self._code

    def who_am_i(self) -> str:
       """Gets the name of the player.
       Returns: Name of the player.
       """
       return self._name

    def get_guess_counter(self) -> int:
        """Gets the number of guesses.
        Returns: Number of guesses made by the player.
        """
        return self._guess_counter