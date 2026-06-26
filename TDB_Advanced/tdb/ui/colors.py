class Colors:
    # Reset
    RESET = '\033[0m'
    # Regular colors
    BLACK = '\033[0;30m'
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[0;33m'
    BLUE = '\033[0;34m'
    MAGENTA = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[0;37m'
    # Bold colors
    BOLD_BLACK = '\033[1;30m'
    BOLD_RED = '\033[1;31m'
    BOLD_GREEN = '\033[1;32m'
    BOLD_YELLOW = '\033[1;33m'
    BOLD_BLUE = '\033[1;34m'
    BOLD_MAGENTA = '\033[1;35m'
    BOLD_CYAN = '\033[1;36m'
    BOLD_WHITE = '\033[1;37m'
    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'
    # Styles
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'

def colorize(text: str, color: str, bold: bool = False) -> str:
    if bold:
        return f"{Colors.BOLD}{color}{text}{Colors.RESET}"
    return f"{color}{text}{Colors.RESET}"

def print_header(text: str):            # Print a colored header
    print()
    print(colorize("=" * 60, Colors.CYAN, bold=True))
    print(colorize(text.center(60), Colors.BOLD_YELLOW, bold=True))
    print(colorize("=" * 60, Colors.CYAN, bold=True))
    print()

def print_success(text: str):           # Print a success message with a checkmark
    print(colorize(f"✓ {text}", Colors.GREEN, bold=True))

def print_error(text: str):             # Print an error message with a cross mark
    print(colorize(f"✗ {text}", Colors.RED, bold=True))

def print_warning(text: str):           # Print a warning message with a warning sign
    print(colorize(f"⚠ {text}", Colors.YELLOW, bold=True))

def print_info(text: str):              # Print an informational message with an info sign
    print(colorize(f"ℹ {text}", Colors.CYAN))