import argparse
from enum import Enum
from sys import exit as sys_exit
from sys import stdin

class States(Enum):
    BYTES = 1
    CHARS = 2
    WORDS = 4
    LINES = 8


class FileDetails:
    def __init__(self, name):
        self.name = name

    exists = True
    is_file = True
    has_perm = True
    byte_count = 0
    char_count = 0
    word_count = 0
    line_count = 0


class StdinDetails:
    byte_count = 0
    char_count = 0
    word_count = 0
    line_count = 0


def main():
    parser = argparse.ArgumentParser("wc", description="print byte, character counts for each file")
    parser.add_argument("-c", "--bytes", action="store_true", help="print the byte counts")
    parser.add_argument("-m", "--chars", action="store_true", help="print the character counts")
    parser.add_argument("-w", "--words", action="store_true", help="print the word counts")
    parser.add_argument("-l", "--lines", action="store_true", help="print the line counts")
    parser.add_argument("FILE", type=str, nargs="*", help="With no FILE, or when FILE is -, read standard input")
    args = parser.parse_args()
    # Program state
    state = get_state(args)
    # No FILE
    if not args.FILE:
        details = get_stdin_details()
        print_details(state, details)
        sys_exit(0)
    # process each file
    for path in args.FILE:
        # stdin indicator
        if path == "-":
            details = get_stdin_details()
        else:
            details = get_file_details(path)
            if not details.exists:
                print(f"{parser.prog}: {path}: No such file or directory")
                continue
            elif not details.is_file:
                print(f"{parser.prog}: {path}: Is a directory")
                continue
            elif not details.has_perm:
                print(f"{parser.prog}: {path}: Permission denied")
                continue
        print_details(state, details, path)


def get_file_details(path):
    details = FileDetails(path)
    try:
        with open(path, "r") as file:
            for line in file:
                is_word = False
                for char in line:
                    if char.isspace(): # Word seperators
                        if char == "\n":
                            details.line_count += 1
                        if is_word:
                            details.word_count += 1
                            is_word = False
                    else:
                        is_word = True 
                    details.byte_count += len(char.encode("utf-8")) # Bytes
                    details.char_count += 1 # Characters
            if is_word:
                details.word_count += 1
    except FileNotFoundError:
        details.exists = False
    except IsADirectoryError:
        details.is_file = False
    except PermissionError:
        details.has_perm = False
    return details


def get_stdin_details():
    details = StdinDetails()
    data = stdin.read()
    is_word = False
    for char in data:
        if char.isspace(): # Word seperators
            if char == "\n":
                details.line_count += 1
            if is_word:
                details.word_count += 1
                is_word = False
        else:
            is_word = True 
        details.byte_count += len(char.encode("utf-8")) # Bytes
        details.char_count += 1 # Characters
    if is_word:
        details.word_count += 1
    return details


def get_state(args):
    state = (int(args.bytes) * States.BYTES.value 
    | int(args.bytes) * States.CHARS.value
    | int(args.words) * States.WORDS.value
    | int(args.lines) * States.LINES.value)
    return state or States.CHARS.value | States.WORDS.value | States.LINES.value


def print_details(state, details, name=""):
    seperator = "  "
    state & States.BYTES.value and print(f"{details.byte_count:3}", end=seperator)
    state & States.CHARS.value and print(f"{details.char_count:3}", end=seperator)
    state & States.WORDS.value and print(f"{details.word_count:3}", end=seperator)
    state & States.LINES.value and print(f"{details.line_count:3}", end=seperator)
    print(name)


if __name__ == "__main__":
    main()
