import sys
from typing import List
import random


def generate_code(code_length: int) -> str:
    """Generates a random code once at the beginning of the game.
    Args:
        code_length: Required number of digits of the code.
    Returns: Random generated code.
    """
    code = ""
    for i in range(code_length):
        code += str(random.randrange(0, 10, 1))
    return code


def get_code(code_length: int, name:str, prompt: str = "Enter your Code", secret: bool = False) -> str:
    """Reads a code from the console. Only digits are accepted, the code is confirmed with enter and only
    accepted if it has the required length.
    Args:
        code_length: Required number of digits of the code.
        name: Name of the player. It is added to the prompt.
        prompt: Text which is shown before the input.
        secret: If True, the entered digits are hidden with "*" (used for the secret code).
    Returns: Entered code.
    """

    code = ""

    prompt = f"{prompt} {name}:"
    print(prompt, end=" ", flush=True)


    # platform specific helpers to read single characters without waiting for enter
    if sys.platform == "win32":
        import msvcrt

        def read_char():
            """Reads a single character from the console without waiting for enter.
            Returns: Pressed character.
            """
            return msvcrt.getwch()

        def is_enter(char):
            """Checks if the character is the enter key.
            Args:
                char: Pressed character.
            Returns: True if the character is enter, otherwise False.
            """
            return char == "\r"

        def is_backspace(char):
            """Checks if the character is the backspace key.
            Args:
                char: Pressed character.
            Returns: True if the character is backspace, otherwise False.
            """
            return char == "\b"

    else:
        import tty
        import termios

        # save the terminal settings to restore them later
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)

        def read_char():
            """Reads a single character from the console without waiting for enter.
            Returns: Pressed character.
            """
            return sys.stdin.read(1)

        def is_enter(char):
            """Checks if the character is the enter key.
            Args:
                char: Pressed character.
            Returns: True if the character is enter, otherwise False.
            """
            return char in ("\r", "\n")

        def is_backspace(char):
            """Checks if the character is the backspace key.
            Args:
                char: Pressed character.
            Returns: True if the character is backspace, otherwise False.
            """
            return char in ("\x7f", "\b")

    # raw mode: every key press is read directly and not printed by the terminal
    if sys.platform != "win32":
        tty.setraw(fd)

    try:
        while True:
            char = read_char()

            # enter: accept the code only if it has the required length
            if is_enter(char):
                if len(code) == code_length:
                    if secret:
                        print("\r\n", end="", flush=True)
                    else:
                        print(end="\r", flush=True)
                    break

                # wrong length: restore the terminal for the error message and start again
                if sys.platform != "win32":
                    termios.tcsetattr(
                        fd, termios.TCSADRAIN, old_settings
                    )

                print(
                    f"\r\nYour code [{len(code)}] does not match "
                    f"the required code length [{code_length}]!"
                )

                code = ""
                print(prompt, end=" ", flush=True)

                if sys.platform != "win32":
                    tty.setraw(fd)

            # backspace: remove the last digit from the code and from the console
            elif is_backspace(char):
                if code:
                    code = code[:-1]
                    print("\b \b", end="", flush=True)

            # digit: hidden with "*" for secret codes, otherwise shown
            elif char.isdigit() and len(code) < code_length and secret:
                code += char
                print("*", end="", flush=True)

            elif char.isdigit() and len(code) < code_length and not secret:
                code += char
                print(char, end="", flush=True)

    finally:
        # always restore the terminal settings, even if an error occurs
        if sys.platform != "win32":
            termios.tcsetattr(
                fd, termios.TCSADRAIN, old_settings
            )

    return code

def get_mode(prompt: str, selection: List[str], input_length: int=1) -> str:
    """Reads a selection (e.g. game mode or algorithm) from the console. Only characters from the selection are
    accepted, the input is confirmed with enter and only accepted if it has the required length.
    Args:
        prompt: Text which is shown before the input.
        selection: List of allowed characters.
        input_length: Required number of characters of the input.
    Returns: Selected mode.
    """

    mode = ""
    print(prompt, end=" ", flush=True)

    # platform specific helpers to read single characters without waiting for enter
    if sys.platform == "win32":
        import msvcrt

        def read_char():
            """Reads a single character from the console without waiting for enter.
            Returns: Pressed character.
            """
            return msvcrt.getwch()

        def is_enter(char):
            """Checks if the character is the enter key.
            Args:
                char: Pressed character.
            Returns: True if the character is enter, otherwise False.
            """
            return char == "\r"

        def is_backspace(char):
            """Checks if the character is the backspace key.
            Args:
                char: Pressed character.
            Returns: True if the character is backspace, otherwise False.
            """
            return char == "\b"

    else:
        import tty
        import termios

        # save the terminal settings to restore them later
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)

        def read_char():
            """Reads a single character from the console without waiting for enter.
            Returns: Pressed character.
            """
            return sys.stdin.read(1)

        def is_enter(char):
            """Checks if the character is the enter key.
            Args:
                char: Pressed character.
            Returns: True if the character is enter, otherwise False.
            """
            return char in ("\r", "\n")

        def is_backspace(char):
            """Checks if the character is the backspace key.
            Args:
                char: Pressed character.
            Returns: True if the character is backspace, otherwise False.
            """
            return char in ("\x7f", "\b")

    # raw mode: every key press is read directly and not printed by the terminal
    if sys.platform != "win32":
        tty.setraw(fd)

    try:
        while True:
            char = read_char()

            # enter: accept the input only if it has the required length
            if is_enter(char):
                if len(mode) == input_length:
                    print("\r\n", end="", flush=True)
                    break

                # wrong length: restore the terminal for the error message and start again
                if sys.platform != "win32":
                    termios.tcsetattr(
                        fd, termios.TCSADRAIN, old_settings
                    )

                print(
                    f"\r\nYour mode [{len(mode)}] does not match "
                    f"the required mode length [{input_length}]!"
                )

                mode = ""
                print(prompt, end=" ", flush=True)

                if sys.platform != "win32":
                    tty.setraw(fd)

            # backspace: remove the last character from the input and from the console
            elif is_backspace(char):
                if mode:
                    mode=mode[:-1]
                    print("\b \b", end="", flush=True)

            # allowed character: add it to the input and show it
            elif char in selection and len(mode) < input_length:
                mode+=char
                print(char, end="", flush=True)

    finally:
        # always restore the terminal settings, even if an error occurs
        if sys.platform != "win32":
            termios.tcsetattr(
                fd, termios.TCSADRAIN, old_settings
            )

    return mode