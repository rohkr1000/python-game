# Computer secretly picks a number between 1 to 100, you have to figure it out in as few guesses as possible

import random  # Importing python toolbox (selected random numbers)

def play_game(max_number): # Defining the game as a function
    print("Hi, welcome to the game!")   

    secret = random.randint(1, max_number) # Computer picks random number between 1-100
    guess = 0 # Initialize guess to initialize loop
    guess_count =  0 # Set guess count variable

    while guess != secret: # While loop so user can attempt mulitple guesses
        try: # Use try and except to exclude invalid inputs
            guess = int(input(f"Guess a number from 1 to {max_number} : ")) # User prompt to guess number
        except ValueError:
            print("That's not a number, try again")
            continue # Skip to end and restart loop
        # guess_count = guess_count + 1, increments the guess count
        guess_count += 1 # Cleaner way to increment with += shortcut
        if guess > secret:
            print("Nope, too high") 
        elif guess < secret:
            print("Nope, too low")

    # print("You got it in", guess_count, "guesses") prints "You got it in x guesses"
    print(f"You got it in {guess_count} guesses") # Cleaner way to write print statement above with f-string

while True: # Loops forever
    difficulty = input("Pick a difficulty (easy/medium/hard): ")
    if difficulty == "easy":
        max_number = 10
    elif difficulty == "medium":
        max_number = 50
    else:
        max_number = 100
    play_game(max_number) # Calling function

    while True:
        answer = input("Play again? (y/n): ").strip().lower() # User prompt asking to play again (strip and lower removes extra spaces and makes input lowercase)
        if answer in ["y", "n"]: # Ensure user inputs only y or n
            break # Ends while loop since user inputted invalid value
        print("Please enter y or n")

    if answer == "n":
        print("Thanks for playing!")
        break # Ends while loop since user chose not to play again
