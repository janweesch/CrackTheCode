import pytest
from src.utils import utils


@pytest.mark.parametrize("length", [1, 3, 4, 5, 10])
def test_generate_code(length):
    """ Test that function creates codes of different length."""
    code =utils.generate_code(code_length=length)

    assert len(code) == length
    assert code.isdigit()








