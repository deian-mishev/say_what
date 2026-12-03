import os
import subprocess
from datetime import date, timedelta

WIDTH = 53
HEIGHT = 7


def get_visible_width():
    return WIDTH

LETTERS = {
    'A': ('0110', '1001', '1111', '1001', '1001'),
    'B': ('1110', '1001', '1110', '1001', '1110'),
    'C': ('0111', '1000', '1000', '1000', '0111'),
    'D': ('1110', '1001', '1001', '1001', '1110'),
    'E': ('1111', '1000', '1110', '1000', '1111'),
    'F': ('1111', '1000', '1110', '1000', '1000'),
    'G': ('0111', '1000', '1011', '1001', '0111'),
    'H': ('1001', '1001', '1111', '1001', '1001'),
    'I': ('0100', '0100', '0100', '0100', '0100'),
    'J': ('0001', '0001', '0001', '1001', '0110'),
    'K': ('1001', '1010', '1100', '1010', '1001'),
    'L': ('1000', '1000', '1000', '1000', '1111'),
    'M': ('10001', '11011', '10101', '10001', '10001'),
    'N': ('1001', '1101', '1011', '1001', '1001'),
    'O': ('0110', '1001', '1001', '1001', '0110'),
    'P': ('1110', '1001', '1110', '1000', '1000'),
    'Q': ('0110', '1001', '1001', '1011', '0111'),
    'R': ('1110', '1001', '1110', '1010', '1001'),
    'S': ('0111', '1000', '0110', '0001', '1110'),
    'T': ('111', '010', '010', '010', '010'),
    'U': ('1001', '1001', '1001', '1001', '0110'),
    'V': ('101', '101', '101', '101', '010'),
    'W': ('10001', '10001', '10001', '10101', '01010'),
    'X': ('101', '101', '010', '101', '101'),
    'Y': ('101', '101', '111', '010', '010'),
    'Z': ('1111', '0001', '0010', '0100', '1111'),
    ' ': ('0', '0', '0', '0', '0')
}


def backdate_commit(date_string):
    try:
        full_date = f"{date_string}T12:00:00"
        env = os.environ.copy()
        env['GIT_COMMITTER_DATE'] = full_date
        subprocess.run(
            ["git", "commit", "--date", full_date, "--allow-empty", "-m",
             '""'], env=env, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        raise


def get_user_input():
    user_response = input("Enter what you want to say: ").upper()
    if user_response.strip() == "":
        print("No input provided")
        return get_user_input()
    elif not user_response.replace(' ', '').isalpha():
        print("Only characters are allowed")
        return get_user_input()
    elif letters_space_too_large(user_response, get_visible_width()):
        print("Size too big")
        return get_user_input()
    else:
        return user_response


def get_margin_offset(inp: str) -> int:
    size = -1
    for letter in inp:
        size += len(LETTERS[letter][0]) + 1
    return (get_visible_width() - size) // 2


def letters_space_too_large(inp: str, size: int) -> bool:
    size -= 1  # padding left
    for letter in inp:
        size -= len(LETTERS[letter][0]) + 1  # padding right
        if size < 0:
            return True

    return False


def letter_to_dates(letter, offset_days, dates_list):
    pattern = LETTERS[letter]
    width = len(pattern[0])
    for col_index in range(width - 1, -1, -1):
        for row_index in range(4, -1, -1):   
            if pattern[row_index][col_index] == '1':
                commit_date = date.today() - timedelta(days=offset_days)
                dates_list.append(commit_date.strftime('%Y-%m-%d'))
            offset_days += 1
        offset_days += 2
    return offset_days

def get_delta_days():
    today = date.today()
    anchor = date(2023, 4, 1)
    delta = today - anchor
    return delta.days % 7


def gather_commit_dates(user_input_str: str):
    dates_list = []
    delta_days = get_delta_days()
    right_margin = get_margin_offset(user_input_str) - 1
    start_date_offset = delta_days + (right_margin * 7) + 1
    for letter in user_input_str[::-1]:
        start_date_offset = letter_to_dates(letter, start_date_offset,
                                            dates_list) + 7
    return tuple(dates_list)


if __name__ == '__main__':
    user_input = get_user_input()
    offsets = gather_commit_dates(user_input)
    for days_ago in offsets:
        backdate_commit(days_ago)
