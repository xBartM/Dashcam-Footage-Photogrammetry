from pathvalidate import sanitize_filename


def input_non_empty(prompt: str) -> str:
    """
    Prompt the user repeatedly until they enter a non-empty string.

    Args:
        prompt (str): The prompt message shown to the user.

    Returns:
        str: A non-empty string entered by the user.
    """
    while True:
        user_input = sanitize_filename(input(prompt).strip())
        if user_input:
            return user_input
        else:
            print("Input cannot be empty. Please enter a valid value.")


def input_int_non_negative(prompt, default=0):
    """
    Prompt the user repeatedly until they enter a valid non-negative integer.

    Args:
        prompt (str): The input prompt message to display to the user.

    Returns:
        int: A positive integer entered by the user.
    """

    prompt_full = f"{prompt} [{default}]: "

    while True:
        result = input(prompt_full)
        if not result:
            return default
        try:
            result = int(result)
            if result >= 0:
                return result
            else:
                raise ValueError
        except ValueError:
            print("Please enter a valid integer greater than or equal to 0.")


def input_choice(prompt, default=False):
    """
    Prompt the user to enter 'y' or 'n', with validation and a default choice.

    Args:
        prompt (str): The prompt message shown to the user.
        default (bool): The default choice if the user inputs nothing
            (True for 'Y', False for 'N').

    Returns:
        bool: True (for 'y') or False (for 'n') representing the user's choice.
    """
    prompt_full = f"{prompt} [{'Y' if default else 'y'}/{'n' if default else 'N'}]: "

    while True:
        choice = input(prompt_full).strip()
        if not choice:
            return default
        elif choice.lower() == "y":
            return True
        elif choice.lower() == "n":
            return False
        else:
            print("Please enter 'y' or 'n'.")
