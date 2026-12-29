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

## Blackjack (`blackjack.py`)
Play Blackjack against the dealer, starting with a $100 bankroll.
- Bet each round; the game ends when you're broke
- Full 52-card deck with suits (♠ ♥ ♦ ♣), dealt one card at a time
- Aces count as 11 or 1, whichever is better
- Hit, stand, double down, split, and surrender, with options shown only when they're allowed
- Blackjack pays 3 to 2
- Insurance when the dealer shows an Ace (pays 2 to 1)
- Dealer reveals the hidden card and hits until 17, with short pauses for suspense
- Shows the money won or lost on every hand

Run it: `python3 blackjack.py`

## What I learned
Variables, user input, conditionals, while and for loops, nested loops, lists and indexing, slicing, string methods, error handling with try/except, f-strings, functions with parameters and multiple return values, and the random and time modules.