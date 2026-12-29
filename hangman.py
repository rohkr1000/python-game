import random

stages = [
"""
  +---+
  |   |
      |
      |
      |
=========""",
"""
  +---+
  |   |
  O   |
      |
      |
=========""",
"""
  +---+
  |   |
  O   |
  |   |
      |
=========""",
"""
  +---+
  |   |
  O   |
 /|   |
      |
=========""",
"""
  +---+
  |   |
  O   |
 /|\\  |
      |
=========""",
"""
  +---+
  |   |
  O   |
 /|\\  |
 /    |
=========""",
"""
  +---+
  |   |
  O   |
 /|\\  |
 / \\  |
========="""
]

words = ["python", "laptop", "guitar", "rocket", "banana", "skewer", "potato"] # Create a word list
secret = random.choice(words) # Computer randomly selects a word from list

guessed = [] # Guessed letter list
lives = 6 # Number of lives
max_lives = 6 # Maximum lives in game

while lives > 0: 
    guess = input("Guess a letter: ").lower() # User prompt for letter guess, also making all inputs lowercase

    if len(guess) != 1 or not guess.isalpha(): # Ensuring that guess is only 1 alphabetic character
        print("Please enter a single letter")
        continue

    if guess in guessed:
        print("You already guessed that")
        continue

    guessed.append(guess) # Add guessed letter to "guesssed letter list

    if guess not in secret: 
        lives -= 1
        print(f"Nope, {lives} lives left")

    print(stages[max_lives - lives]) # print hangman stage 

    for letter in secret:
        if letter in guessed:
            print(letter, end=" ")
        else:
            print("_", end=" ")
    print() # Enter new line

    if all(letter in guessed for letter in secret): 
        print("You win!")
        break

if lives == 0:
    print(f"You lose! The word was {secret}")