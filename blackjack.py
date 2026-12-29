import random  # toolbox for shuffling
import time # toolbox for timers

def hand_value(hand):
    """Add up a hand of cards, treating aces as 11 or 1, whichever is better."""
    total = 0  # running total of the hand
    aces = 0   # how many aces are counted as 11 right now

    for card in hand:              # look at each card one at a time
        rank = card[:-1]           # drop the suit: "10♥" -> "10", "K♠" -> "K"
        if rank in ["J", "Q", "K"]:
            total += 10            # face cards are worth 10
        elif rank == "A":
            total += 11            # count aces as 11 to start
            aces += 1              # and remember we have one
        else:
            total += int(rank)     # number cards: "7" -> 7

    # If we're over 21 and have an ace counted as 11,
    # switch it to 1 (subtract 10). Repeat for each ace if needed.
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    return total


def play_hand(hand, deck, bet, money, can_surrender):
    """Play one hand. Returns the bet (doubling can change it) and whether you surrendered."""
    while True:
        # Build the menu fresh each time, so options vanish once you've hit
        options = ["hit"]
        if len(hand) == 2 and bet * 2 <= money:   # double: first two cards, and you can afford it
            options.append("double")
        options.append("stand")
        if can_surrender and len(hand) == 2:      # surrender: first two cards, no split
            options.append("surrender")
        # ", ".join() glues the list with commas; capitalize() uppercases the first letter
        choice = input(", ".join(options).capitalize() + "? ").lower().strip()
        if choice == "hit":
            hand.append(deck.pop())  # lists change in place, so the caller sees this card
            print(f"Player: {' '.join(hand)}  (total: {hand_value(hand)})")
            if hand_value(hand) > 21:
                print("Bust!")
                break
        elif choice == "double":
            if len(hand) != 2:
                print("You can only double on your first two cards.")
                continue
            if bet * 2 > money:
                print("You don't have enough money to double!")
                continue
            bet *= 2                 # double the bet
            hand.append(deck.pop())  # exactly one more card
            print(f"Player: {' '.join(hand)}  (total: {hand_value(hand)})")
            if hand_value(hand) > 21:
                print("Bust!")
            break                    # no more cards after doubling
        elif choice == "surrender":
            if not can_surrender or len(hand) != 2:
                print("You can't surrender now.")
                continue
            print("You surrender. Half your bet back.")
            return bet, True         # leave right away: this hand is over
        elif choice == "stand":
            break
        else:
            print(f"Type one of: {', '.join(options)}")
    # Two values back: the bet (numbers don't change in place like lists)
    # and False, meaning you didn't surrender
    return bet, False

def settle(hand, dealer, bet):
    """Decide one hand against the dealer. Returns +bet, -bet, or 0."""
    if hand_value(hand) > 21:
        print(f"You lose! -${bet}")
        return -bet
    elif hand_value(dealer) > 21:
        print(f"You win! Dealer busted! +${bet}")
        return bet
    elif hand_value(dealer) < hand_value(hand):
        print(f"You win! +${bet}")
        return bet
    elif hand_value(dealer) > hand_value(hand):
        print(f"You lose! -${bet}")
        return -bet
    else:
        print("Push! $0")
        return 0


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

    # One of each rank; combined with 4 suits below = 52 cards
    cards = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
    suits = ["♠", "♥", "♦", "♣"]

    deck = []                          # start with an empty deck
    for rank in cards:                 # outer loop: each rank, "2" through "A"
        for suit in suits:             # inner loop: all 4 suits for that rank
            deck.append(rank + suit)   # "2" + "♠" -> "2♠"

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


    # Insurance: only offered when the dealer shows an Ace.
    # It costs half your bet and pays 2 to 1 if the dealer has blackjack.
    insurance = 0
    if dealer[0][:-1] == "A" and bet + bet // 2 <= money:
        while True:
            answer = input("Dealer shows an Ace. Insurance? (y/n) ").lower().strip()
            if answer in ["y", "n"]:
                break
            print("Please enter y or n. ")
        if answer == "y":
            insurance = bet // 2   # half your bet, rounded down

    player_bj = hand_value(player) == 21
    dealer_bj = hand_value(dealer) == 21

    # Settle the insurance side bet before the main hand
    if insurance > 0:
        if dealer_bj:
            print(f"Insurance pays! +${insurance * 2}")
            money += insurance * 2
        else:
            print(f"No dealer blackjack. Insurance lost: -${insurance}")
            money -= insurance

    if player_bj or dealer_bj:
        print("Dealer flips their hidden card...")
        time.sleep(1)
        print(f"Dealer: {' '.join(dealer)}")
        time.sleep(0.5)
        if player_bj and dealer_bj:
            print("Both blackjack. Push! $0")
        elif player_bj:
            print(f"Blackjack! +${int(bet * 1.5)}")
            money += int(bet * 1.5)
        else:
            print(f"Dealer has blackjack. You lose! -${bet}")
            money -= bet
    else:
        # Keep every hand and its bet in matching lists.
        # Normally there's just one hand; a split makes it two.
        hands = [player]
        bets = [bet]

        # Splitting is allowed when both cards match and you can cover a second bet
        # Compare ranks only ([:-1] drops the suit), so 8♠ and 8♥ can split
        if player[0][:-1] == player[1][:-1] and bet * 2 <= money:
            while True:
                split = input("Split? (y/n) ").lower().strip()
                if split in ["y", "n"]:
                    break
                print("Please enter y or n. ")

            if split == "y":
                # Each card starts its own hand and gets one new card
                hands = [[player[0], deck.pop()], [player[1], deck.pop()]]
                bets = [bet, bet]

        # Play each hand one at a time
        surrendered = []   # True/False for each hand, lines up with hands and bets
        for i in range(len(hands)):
            if len(hands) > 1:
                print()
                print(f"Hand {i + 1}: {' '.join(hands[i])}  (total: {hand_value(hands[i])})")
            # Money not already riding on your other hands, so doubling can't overspend
            available = money - (sum(bets) - bets[i])
            can_surrender = len(hands) == 1   # no surrender after a split
            bets[i], gave_up = play_hand(hands[i], deck, bets[i], available, can_surrender)
            surrendered.append(gave_up)


        print("Dealer flips their hidden card...")
        time.sleep(1)
        print(f"Dealer: {' '.join(dealer)} (total: {hand_value(dealer)})")

        # The dealer only plays if at least one of your hands is still alive
        # (not busted and not surrendered)
        alive = False
        for i in range(len(hands)):
            if hand_value(hands[i]) <= 21:
                alive = True

        if alive:
            while hand_value(dealer) < 17:
                time.sleep(1)                # pause before each dealer card
                dealer.append(deck.pop())
                print(f"Dealer: {' '.join(dealer)} (total: {hand_value(dealer)})")

        # Settle each hand against the dealer
        time.sleep(0.5)
        for i in range(len(hands)):
            if len(hands) > 1:
                print(f"Hand {i + 1}: ", end="")  # end="" keeps the result on the same line
            if surrendered[i]:
                print(f"Surrendered. -${bets[i] // 2}")
                money -= bets[i] // 2        # lose half the bet
            else:
                money += settle(hands[i], dealer, bets[i])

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