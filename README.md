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
Casino-style Blackjack against the dealer, starting with a $100 bankroll.
- ASCII card table that redraws as each card is dealt, with the dealer's hole card face down
- 6-deck shoe that reshuffles when about 25% is left
- Hit, stand, double down, split, and surrender, with options shown only when they're allowed
- Blackjack pays 3 to 2
- Insurance when the dealer shows an Ace (pays 2 to 1)
- Dealer hits soft 17 and reveals cards one at a time for suspense
- Side bets:
  - **Perfect Pairs**: mixed pair 6:1, colored pair 12:1, perfect pair 25:1
  - **21+3**: flush 5:1, straight 10:1, three of a kind 30:1, straight flush 40:1, suited trips 100:1
  - **Match the Dealer**: rank match 4:1, rank and suit match 11:1, for each matching card
- Shows the money won or lost on every bet
- Quits cleanly with Ctrl+C

Run it: `python3 blackjack.py`

## What I learned
Variables, user input, conditionals, while and for loops, nested loops, lists and indexing, slicing, string methods and formatting, dictionaries, sets, error handling with try/except, f-strings, functions with parameters, default arguments, and multiple return values, and the random and time modules.