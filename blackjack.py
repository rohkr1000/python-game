import random  # toolbox for shuffling
import time # toolbox for timers

def hand_value(hand):
    """Add up a hand of cards, treating aces as 11 or 1, whichever is better."""
    total = 0  # running total of the hand
    aces = 0   # how many aces are counted as 11 right now

    for card in hand:              # look at each card one at a time
        if card in ["J", "Q", "K"]:
            total += 10            # face cards are worth 10
        elif card == "A":
            total += 11            # count aces as 11 to start
            aces += 1              # and remember we have one
        else:
            total += int(card)     # number cards: "7" -> 7

    # If we're over 21 and have an ace counted as 11,
    # switch it to 1 (subtract 10). Repeat for each ace if needed.
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    return total

money = 100

while True:

    try:
        bet = int(input(f"What is your bet? (Please input a number betwenn 1 and {money}) "))
    except ValueError:
        print("That's not a number, try again.")
        continue
    if bet < 1:
        print("Please enter a valid number")
        continue
    elif bet > money:
        print("You don't have enough money!")
        continue

    # One of each rank; multiply by 4 for the four suits = 52 cards
    cards = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
    deck = cards * 4

    random.shuffle(deck)  # shuffles deck in place (returns nothing)

    # Deal two cards each. pop() removes the top card and hands it over.
    player = [deck.pop()]
    print(f"Player: {player[0]}")
    time.sleep(0.7)

    dealer = [deck.pop()]
    print(f"Dealer: {dealer[0]}")
    time.sleep(0.7)

    player.append(deck.pop())
    print(f"Player: {player[1]}")
    time.sleep(0.7)
    
    dealer.append(deck.pop())
    print(f"Dealer: X")
    time.sleep(0.7)

    # " ".join() glues the list into one string with spaces between cards
    print()
    print(f"Player: {' '.join(player)}  (total: {hand_value(player)})")
    print()
    # Only show the dealer's first card; the second stays face down
    print(f"Dealer: {dealer[0]}  X")


    player_bj = hand_value(player) == 21
    dealer_bj = hand_value(dealer) == 21

    if player_bj or dealer_bj:
        print(f"Dealer: {' '.join(dealer)}")
        if player_bj and dealer_bj:
            print("Both blackjack. Push!")
        elif player_bj:
            print("Blackjack!")
            money += int(bet * 1.5)
        else:
            print("Dealer has blackjack. You lose!")
            money -= bet
    else:
        while True:
            choice = input("Hit, double or stand? ").lower().strip()
            if choice == "hit":
                player.append(deck.pop())
                print(f"Player: {' '.join(player)}  (total: {hand_value(player)})")
                if hand_value(player) > 21:
                    print("Bust!")
                    break
            elif choice == "double":
                if len(player) == 2 and (bet * 2) <= money:
                    bet *= 2
                    player.append(deck.pop())
                    print(f"Player: {' '.join(player)}  (total: {hand_value(player)})")
                else:
                    continue
                break
            elif choice == "stand":
                break
            else:
                print("Type hit or stand")


        print(f"Dealer: {' '.join(dealer)} (total: {hand_value(dealer)})")

        if hand_value(player) <= 21:
            while hand_value(dealer) < 17:
                dealer.append(deck.pop())
                print(f"Dealer: {' '.join(dealer)} (total: {hand_value(dealer)})")

        if hand_value(player) > 21:
            money -= bet
            print("You lose!")
        elif hand_value(dealer) > 21:
            money += bet
            print("You win! Dealer busted!")
        elif hand_value(dealer) < hand_value(player):
            money += bet
            print("You win!")
        elif hand_value(dealer) > hand_value(player):
            money -= bet
            print("You lose!")
        else:
            print("Push!")

    print(f"${money} remaining")

    if money <= 0:
        print("You're broke!")
        break
    while True:
        replay = input("Play again? (y/n) ").lower().strip()
        if replay in ["y","n"]:
            break
        print("Please enter y or n. ")
    if replay == "n":
        print("Thanks for playing!")
        break