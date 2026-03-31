"""
main.py
-------
Entry point for the Student Record Management System.

Run with:
    python main.py           →  shows mode selector
    python main.py --cli     →  launches Console mode directly
    python main.py --gui     →  launches GUI mode directly
    python main.py --web     →  launches Streamlit web interface
"""

import sys
import os

# ---------------------------------------------------------------------------
# Enforce UTF-8 to prevent UnicodeEncodeError on Windows terminals
# ---------------------------------------------------------------------------
if sys.stdout is not None:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# ---------------------------------------------------------------------------
# Ensure project root is on PYTHONPATH so all modules resolve correctly
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ---------------------------------------------------------------------------
# Styling constants for the startup prompt
# ---------------------------------------------------------------------------
BOLD  = "\033[1m"
CYAN  = "\033[96m"
GREEN = "\033[92m"
DIM   = "\033[2m"
RESET = "\033[0m"


def _print_banner():
    print()
    print(f"{BOLD}{CYAN}{'═' * 55}{RESET}")
    print(f"{BOLD}{CYAN}   🎓  Student Record Management System{RESET}")
    print(f"{BOLD}{CYAN}{'═' * 55}{RESET}")
    print(f"{DIM}   A professional triple-interface academic record tool.{RESET}")
    print()


def _select_mode() -> str:
    """Prompt user to select CLI, GUI, or Web mode."""
    _print_banner()
    print(f"  {BOLD}Select Interface Mode:{RESET}")
    print(f"  {CYAN}[1]{RESET}  Console Mode  {DIM}(keyboard-driven, ANSI terminal){RESET}")
    print(f"  {CYAN}[2]{RESET}  GUI Mode      {DIM}(Tkinter graphical window){RESET}")
    print(f"  {CYAN}[3]{RESET}  Web Mode      {DIM}(modern Streamlit web interface){RESET}")
    print(f"  {CYAN}[0]{RESET}  Exit")
    print()

    while True:
        choice = input(f"  {BOLD}› Enter choice [0/1/2/3]: {RESET}").strip()
        if choice in ("0", "1", "2", "3"):
            return choice
        print(f"  Invalid choice '{choice}'. Please enter 0, 1, 2, or 3.")


def _launch_web():
    """Launch the Streamlit web interface."""
    import subprocess
    web_path = os.path.join(PROJECT_ROOT, "interfaces", "web.py")
    print(f"\n{CYAN}  🌐  Launching Streamlit web interface...{RESET}")
    print(f"{DIM}  The app will open in your browser automatically.{RESET}\n")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", web_path,
        "--server.headless=false",
        "--browser.gatherUsageStats=false",
    ])


def main():
    args = [a.lower() for a in sys.argv[1:]]

    if "--cli" in args:
        mode = "1"
    elif "--gui" in args:
        mode = "2"
    elif "--web" in args:
        mode = "3"
    else:
        mode = _select_mode()

    if mode == "0":
        print(f"\n{CYAN}  Goodbye!{RESET}\n")
        sys.exit(0)

    elif mode == "1":
        from interfaces.cli import run_cli
        run_cli()

    elif mode == "2":
        try:
            from interfaces.gui import run_gui
            run_gui()
        except ImportError as e:
            print(
                f"\n  [ERROR] Could not launch GUI: {e}\n"
                f"  Make sure tkinter is available (it ships with most Python installs).\n"
                f"  Try running in Console Mode instead: python main.py --cli\n"
            )
            sys.exit(1)

    elif mode == "3":
        _launch_web()


if __name__ == "__main__":
    main()
