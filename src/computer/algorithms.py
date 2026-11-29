from __future__ import annotations
from collections import Counter
from itertools import product, permutations
import random
from typing import TYPE_CHECKING, Generator, List, Tuple

if TYPE_CHECKING:
    from src.game import Game
from src.player.player import Player

class Algorithm(Player):
    """Base class for computer Player.
    Args:
        code: Secret code of the computer. This code will be used to be compared with the other player guess.
        game: A game instant.
    """
    _guess_counter = 0
    _code_domain = [] # final search domain to find the opponents code
    _place_holder_domain = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"] # list of placeholders
    _domain = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"] # possible solution space

    def __init__(self, code: str, game: Game):

        self._code = code
        self.game = game

    def next_guess(self) -> str:
        pass

    @classmethod
    def get_guess_counter(cls) -> int:
        return cls._guess_counter

    @classmethod
    def increment_guess_counter(cls) -> None:
        Algorithm._guess_counter += 1

    @classmethod
    def add_guess_number(cls, number: str, multiplicator: int) -> None:
        Algorithm._code_domain.extend([number]*multiplicator)

    @classmethod
    def remove_place_holder(cls, number: str) -> None:
        Algorithm._place_holder_domain.remove(number)

    @classmethod
    def remove_domain_number(cls, number: str):
        Algorithm._domain.remove(number)

    def get_code(self) -> str:
        return self._code

    def who_am_i(self) -> str:
        return "Computer"

    def two_numbers_guess(self, current_guess_list: List[str], number_1: str, index_1: int, number_2: str, index_2: int) -> str:

            current_guess_list[index_1] = number_1
            current_guess_list[index_2] = number_2
            return ''.join(current_guess_list)

class Random(Algorithm):
    """Class for generating random codes.
    Args:
        code: Secret code of the computer. This code will be used to be compared with the other player guess.
        game: A game instant.
    """

    def __init__(self, code: str, game: Game):

        super().__init__(code=code, game=game)

    def next_guess(self) -> str:

        guess = ""

        for i in range(len(self._code)):
            guess += str(random.randrange(0, 10, 1))

        Algorithm.increment_guess_counter()

        return guess

class BruteForce(Algorithm):
    """Class for guessing the code by iterating through every possible combination.
    Args:
        code: Secret code of the computer. This code will be used to be compared with the other player guess.
        game: A game instant.
    """

    def __init__(self, code: str, game: Game):

        super().__init__(code=code, game=game)

        # iterator over all possible combinations
        self._remaining_guesses = product([str(i) for i in range(len(self._code))], repeat=len(self._code))

    def next_guess(self) -> str:

        guess = self._remaining_guesses.__next__()
        guess = ''.join(guess)

        Algorithm.increment_guess_counter()

        return guess

class Backtracking(Algorithm):
    """Class for guessing the code with backtracking. A pre-algorithm first determines which numbers are in the code,
    afterwards the positions of these numbers are found by backtracking.
    Args:
        code: Secret code of the computer. This code will be used to be compared with the other player guess.
        game: A game instant.
        pre_algo: Algorithm to determine the numbers of the code. Defaults to SameDigit.
    """

    class SameDigit(Algorithm):
        """Pre-algorithm which guesses codes consisting of one repeated number to find out which numbers are in the code.
        Args:
            code: Secret code of the computer. This code will be used to be compared with the other player guess.
            game: A game instant.
        """

        def next_guess(self) -> str:

            guess_number = random.choice(Algorithm._domain)
            guess = len(self._code) * guess_number
            match = self.game.compare_code(guess=guess)

            Algorithm.add_guess_number(number=guess_number, multiplicator=match)
            Algorithm.remove_domain_number(number=guess_number)
            if match > 0:
                Algorithm.remove_place_holder(number=guess_number)

            return guess

    def __init__(self, code: str, game: Game, pre_algo: Algorithm | None = None):

        super().__init__(code=code, game=game)

        if pre_algo is None:
            pre_algo = self.SameDigit(code=code, game=game)

        self.pre_algo = pre_algo # algorithm to find the numbers of the code
        self.backtracking = None # generator for the guesses after the numbers are found

    def next_guess(self) -> str:

        if len(Algorithm._code_domain )<len(self._code):
            guess = self.pre_algo.next_guess()
            if self.backtracking is None and len(Algorithm._code_domain) == len(self._code):
                starting_guess = len(self._code) * random.choice(Algorithm._place_holder_domain)
                self.backtracking = self._backtrack(current_guess=starting_guess, index=0, current_domain=Algorithm._code_domain.copy())

        elif self.backtracking is not None:
            guess = next(self.backtracking)

        Algorithm.increment_guess_counter()

        return guess

    def _backtrack(self, current_guess: str, index: int, current_domain: List[str]) -> Generator[str]:

        if len(self._code)-index <= 2:
            yield current_guess[:-2] + current_domain[-2] + current_domain[-1]

            if self.game.compare_code(guess=current_guess) == len(self._code)-2:
                yield current_guess[:-2] + current_domain[-1] + current_domain[-2]

            elif self.game.compare_code(guess=current_guess) == len(self._code):
                return

        for c in current_domain:

            current_guess = current_guess[:index] + c + current_guess[index+1:]
            yield current_guess

            # match
            match = self.game.compare_code(guess=current_guess)
            if match > index:
                current_domain.remove(c)
                yield from self._backtrack(current_guess=current_guess, index=index+1, current_domain=current_domain)

class BinarySearch(Backtracking):
    """Class for guessing the code with binary search. A pre-algorithm first determines which numbers are in the code,
    afterwards the positions of these numbers are found by binary search over the remaining place holders.

    How it works:
        1. Find the numbers (pre_algo, e.g. SameDigit):
            Guesses like "3333" are made. The number of matches tells how often this number appears in the code.
            The found numbers are collected in Algorithm._code_domain until it holds as many numbers as the code is
            long. Numbers which do not appear in the code stay in Algorithm._place_holder_domain.
        2. Starting guess:
            The guess is filled with one place holder, e.g. "7777". A place holder is not part of the code, so it
            never creates a match. Every match of a later guess therefore comes from the numbers that were placed.
        3. Sort the search domain:
            The found numbers are sorted by their frequency (rare numbers first), so equal numbers are next to each
            other and the most frequent number is handled last.
        4. Binary search for each number:
            The number is written into the left half [l_p:m_p] of the still open place holder positions and the
            guess is compared with the code. `match` is the number of positions already known to be correct.
                - match increased by the size of the half: the number is correct on all these positions -> fix them.
                - match did not change: the number is not in the left half -> continue in the right half. If the
                  right half is as big as the remaining count of this number, it must fill the whole right half.
                - match increased only partly: the number is in the left half, but not everywhere -> shrink the
                  search area to the left half.
            The found positions are fixed in the guess, removed from the open place holder positions, the count of
            the number is reduced and the pointers are reset for the next search.
        5. Shortcuts at the end:
            - Only one kind of number is left: it is written into all open positions.
            - Only two numbers are left: they are placed in one order. If the match did not increase, the other
              order is the correct one.

    Args:
        code: Secret code of the computer. This code will be used to be compared with the other player guess.
        game: A game instant.
        pre_algo: Algorithm to determine the numbers of the code. Defaults to SameDigit.
    """

    def next_guess(self):

        if len(Algorithm._code_domain) < len(self._code):
            guess = self.pre_algo.next_guess()
            if self.backtracking is None and len(Algorithm._code_domain) == len(self._code):
                starting_guess = len(self._code) * random.choice(Algorithm._place_holder_domain)
                self.backtracking = self._binary_search(guess=starting_guess, search_domain=Algorithm._code_domain.copy())

        elif self.backtracking is not None:
            guess = next(self.backtracking)

        Algorithm.increment_guess_counter()

        return guess

    def _binary_search(self, guess: str, search_domain: List[str]):

        p_h_index_list = [index for index in range(len(guess))] # indexes of place holders (p_h)

        freq = Counter(search_domain)
        search_domain.sort(key=lambda x: (freq[x], x))
        search_domain_length = len(search_domain)

        # pointers
        l_p = 0
        r_p = len(guess) # always showing to last element in searching area
        m_p = r_p // 2  # up rounded middle element
        end_p = 0

        guess_list = list(guess) # guess list

        match = 0 # number of correct positions

        number_pos = 0 # index position in search_domain
        while number_pos < search_domain_length:

            if search_domain_length-number_pos == freq[search_domain[number_pos]]:
                for index in p_h_index_list:
                    guess_list[index] = search_domain[number_pos]
                yield ''.join(guess_list)

                number_pos = search_domain_length

            elif search_domain_length-number_pos == 2:

                # Last possible choices
                current_guess = self.two_numbers_guess(current_guess_list=guess_list, number_1=search_domain[-2],
                                                       index_1=p_h_index_list[0], number_2=search_domain[-1],
                                                       index_2=p_h_index_list[1])

                yield current_guess

                current_match = self.game.compare_code(guess=current_guess)

                if current_match == match:
                    current_guess = self.two_numbers_guess(current_guess_list=guess_list, number_1=search_domain[-2],
                                                           index_1=p_h_index_list[1], number_2=search_domain[-1],
                                                           index_2=p_h_index_list[0])

                    yield current_guess

                number_pos = search_domain_length

            else:
                maximum_match_incr = freq[search_domain[number_pos]]
                while True:

                    current_guess_list = guess_list.copy()

                    for index in p_h_index_list[l_p:m_p]:
                        current_guess_list[index] = search_domain[number_pos]

                    current_guess = ''.join(current_guess_list)

                    yield current_guess

                    current_match = self.game.compare_code(guess=current_guess)


                    # search right
                    if current_match == match + m_p - l_p:
                        match += m_p - l_p
                        end_p = m_p
                        break

                    elif current_match == match:
                        l_p = m_p
                        m_p = (l_p + r_p) // 2

                        if r_p - l_p == maximum_match_incr:
                            match += r_p - l_p
                            end_p = r_p
                            break

                    # search left
                    elif current_match > match:
                        maximum_match_incr = current_match - match
                        r_p = m_p
                        m_p = (l_p + r_p) // 2

                # update guess
                for pos in p_h_index_list[l_p:end_p]:
                    guess_list[pos] = search_domain[number_pos]

                # update p_h_list
                del p_h_index_list[l_p:end_p]

                # update search_domain
                freq[search_domain[number_pos]] -= end_p - l_p
                number_pos += end_p - l_p

                # update pointer
                l_p = 0
                r_p = len(p_h_index_list)
                m_p = r_p // 2