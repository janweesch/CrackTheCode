import pytest
from src import game
from src.computer import algorithms


@pytest.fixture()
def game_engine():
    def _game_engine(length: int, code: str):
        g = game.Game(code_length=length)
        g._players = (algorithms.BinaryBacktracking(code=code, game=g), algorithms.MinMax(code=code, game=g))
        g._current_player = 0
        return g
    return _game_engine

@pytest.mark.parametrize(
    "length, code, guess, expected",
    [
        (4, "1234", "1234", 4),
        (4, "1234", "1235", 3),
        (4, "1234", "4321", 0),
        (4, "1122", "1212", 2),
        (6, "123123", "123456", 3),
        (1, "9", "9", 1),
        pytest.param(2, "21", "33",  1, marks=pytest.mark.xfail)
    ],
)
def test_compare_code(game_engine, length, code, guess, expected):
    """ """
    g = game_engine(length, code)

    assert g.compare_code(guess) == expected


@pytest.mark.parametrize(
    "length, code, initial_guess, search_domain, expected",
    [
        (4, "1234",4*["0"], ["3", "2", "1", "4"], "1234"),
        (3, "054", 3*["1"], ["4", "5", "0"], "054"),
        (4, "1122", 4*["0"], ["1", "2", "1", "2"], "1122"),
        (6, "044915", 6*["3"], ["9", "0", "4", "4", "1", "5"], "044915"),
        (6, "787878", 6*["0"], ["7", "7", "7", "8", "8", "8" ], "787878"),
        (8, "33300022", 8*["1"], ["3", "3", "3", "0", "0", "0", "2", "2"], "33300022"),
    ],
)
def test_binary_backtracking(game_engine, length, code, initial_guess, search_domain, expected):
    g = game_engine(length, code)

    generator = g._players[0]._binary_search(
        guess=initial_guess,
        search_domain=search_domain
    )

    guesses = list(generator)
    assert guesses[-1] == expected


@pytest.mark.parametrize(
    "length, code, initial_guess, search_domain, expected",
    [
        (4, "1234",4*["0"], ["3", "2", "1", "4"], "1234"),
        (3, "054", 3*["1"], ["4", "5", "0"], "054"),
        (4, "1122", 4*["0"], ["1", "2", "1", "2"], "1122"),
        (6, "044915", 6*["3"], ["9", "0", "4", "4", "1", "5"], "044915"),
        (6, "787878", 6*["0"], ["7", "7", "7", "8", "8", "8" ], "787878"),
        (8, "33300022", 8*["1"], ["3", "3", "3", "0", "0", "0", "2", "2"], "33300022"),
    ],
)
def test_min_max(game_engine, length, code, initial_guess, search_domain, expected):
    g = game_engine(length, code)

    generator = g._players[1]._minmax(
        search_domain=search_domain
    )

    guesses = list(generator)
    assert guesses[-1] == expected


