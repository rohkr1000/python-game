# Python Practice Games

Small command-line games I built while relearning Python.

## Number Guessing Game (`guess.py`)
The computer picks a secret number and you try to guess it in as few tries as possible.
- Easy (1-10), medium (1-50), and hard (1-100) difficulty
- "Too high" / "Too low" hints after each guess
- Counts your guesses
- Handles invalid input without crashing
- Play again without restarting

Run it: `python3 guess.py`

## Hangman (`hangman.py`)
Guess the secret word one letter at a time before the hangman is fully drawn.
- 6 lives, with ASCII art that builds with each wrong guess
- Rejects repeat guesses, numbers, and multi-letter input
- Case-insensitive guesses

Run it: `python3 hangman.py`

## What I learned
Variables, user input, conditionals, while and for loops, lists and indexing, string methods, error handling with try/except, f-strings, and functions with parameters.