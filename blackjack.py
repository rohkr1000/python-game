import random  # toolbox for shuffling
import time # toolbox for timers

ORDER = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14}



def card_lines(card):
    """Turn a card like "10♥" into 5 lines of ASCII art."""
    rank = card[:-1]
    suit = card[-1]

    if suit in ["♥", "♦"]:
        suit = f"\033[31m{suit}\033[0m"   # 31 = red, 0 = back to normal

    return [
        "┌─────┐",
        f"│{rank:<2}   │",   # :<2 pads to 2 wide, left-aligned: "K " or "10"
        f"│  {suit}  │",
        f"│   {rank:>2}│",   # :>2 pads to 2 wide, right-aligned: " K" or "10"
        "└─────┘",
    ]



def hidden_card_lines():
    """A face-down card: same size, filled with a pattern."""
    return [
        "┌─────┐",
        "│░░░░░│",
        "│░░░░░│",
        "│░░░░░│",
        "└─────┘",
    ]



def print_hand(hand, hide_second=False):
    """Print cards side by side. hide_second=True shows the dealer's 2nd card face down."""
    all_lines = []                          # one 5-line list per card
    for i in range(len(hand)):
        if hide_second and i == 1:
            all_lines.append(hidden_card_lines())
        else:
            all_lines.append(card_lines(hand[i]))

    for row in range(5):                    # print row 0 of every card, then row 1, ...
        pieces = []
        for lines in all_lines:
            pieces.append(lines[row])       # this card's piece of the current row
        print(" ".join(pieces))             # glue them with a space between cards



# Takes a LIST of player hands, so it can draw both hands after a split.
# During the deal you pass [player], a list with one hand in it.
def show_table(hands, dealer, hide_dealer=True):
    """Clear the screen, then draw the dealer on top and every player hand below."""
    print("\033[2J\033[H", end="")         # NEW: special codes that clear the terminal
    if hide_dealer:
        print("Dealer:")
    else:
        print(f"Dealer:  (total: {hand_value(dealer)})")
    print_hand(dealer, hide_second=hide_dealer)
    print()
    for i in range(len(hands)):
        if len(hands) > 1:
            print(f"Hand {i + 1}:  (total: {hand_value(hands[i])})")
        else:
            print(f"Player:  (total: {hand_value(hands[i])})")
        print_hand(hands[i])
    print()



def build_shoe(num_decks):
    """Make a shuffled shoe of num_decks full decks"""
    cards = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
    suits = ["♠", "♥", "♦", "♣"]  

    shoe = []
    for _ in range(num_decks):                # repeat once per deck (6 times)
        for rank in cards:                    # outer loop: each rank, "2" through "A"
            for suit in suits:                # inner loop: all 4 suits for that rank
                shoe.append(rank + suit)      

    random.shuffle(shoe)                      # mix all 312 cards together 
    return shoe                               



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

def is_soft(hand):
    """True if the hand has an ace still counted an 11"""
    total = 0
    aces = 0
    for card in hand:
        rank = card[:-1]
        if rank in ["J", "Q", "K"]:
            total += 10
        elif rank == "A":
            total += 11
            aces += 1
        else:
            total += int(rank)

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    return aces > 0



# (1 or 2 after a split), so it can redraw the whole table after a hit or double.
def play_hand(hand, deck, bet, money, can_surrender, hands, dealer, hand_num):
    """Play one hand. Returns the bet (doubling can change it) and whether you surrendered."""
    while True:
        # Build the menu fresh each time, so options vanish once you've hit
        options = ["hit"]
        if len(hand) == 2 and bet * 2 <= money:   # double: first two cards, and you can afford it
            options.append("double")
        options.append("stand")
        if can_surrender and len(hand) == 2:      # surrender: first two cards, no split
            options.append("surrender")
        if len(hands) > 1:
            print(f"Playing hand {hand_num}")   # which split hand is up
        # ", ".join() glues the list with commas; capitalize() uppercases the first letter
        choice = input(", ".join(options).capitalize() + "? ").lower().strip()
        if choice == "hit":
            hand.append(deck.pop())  # lists change in place, so the caller sees this card
            show_table(hands, dealer)          # CHANGED: redraw the table
            if hand_value(hand) > 21:
                print("Bust!")
                time.sleep(1)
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
            show_table(hands, dealer)          # CHANGED: redraw the table
            if hand_value(hand) > 21:
                print("Bust!")
            time.sleep(1)
            break                    # no more cards after doubling
        elif choice == "surrender":
            if not can_surrender or len(hand) != 2:
                print("You can't surrender now.")
                continue
            print("You surrender. Half your bet back.")
            time.sleep(1)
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

def perfect_pairs(card1, card2):
    """Return the Perfect Pairs payout multiplier for the first two cards (0 = lose)."""
    red = ["♥", "♦"]
    rank1, suit1 = card1[:-1], card1[-1]   # split each card into rank and suit
    rank2, suit2 = card2[:-1], card2[-1]

    if rank1 != rank2:
        return 0                            # not a pair: side bet loses
    if suit1 == suit2:
        return 25                           # perfect pair: identical cards (8♠ 8♠)
    if (suit1 in red) == (suit2 in red):
        return 12                           # colored pair: same color (8♥ 8♦)
    return 6                                # mixed pair: one red, one black (8♠ 8♥)



def is_straight(ranks):
    """True if the 3 ranks are in a row. Ace can be high (Q K A) or low (A 2 3)."""
    values = sorted([ORDER[r] for r in ranks])   # e.g. ["9","8","10"] -> [8, 9, 10]
    if values == [2, 3, 14]:                      # A 2 3: ace counts low
        return True
    return values[1] == values[0] + 1 and values[2] == values[1] + 1



def twenty_one_plus_three(cards):
    """Score your 2 cards + dealer's up card as a poker hand. Returns the payout multiplier."""
    ranks = []
    suits = []
    for card in cards:
        ranks.append(card[:-1])   # "10♥" -> "10"
        suits.append(card[-1])    # "10♥" -> "♥"

    # set() throws away duplicates, so len(set(...)) == 1 means all 3 match
    same_suit = len(set(suits)) == 1
    same_rank = len(set(ranks)) == 1
    straight = is_straight(ranks)

    # Check best hand first, so a straight flush isn't paid as just a flush
    if same_rank and same_suit:
        return 100                # suited trips: 7♥ 7♥ 7♥
    if straight and same_suit:
        return 40                 # straight flush: 8♠ 9♠ 10♠
    if same_rank:
        return 30                 # three of a kind: 7♥ 7♣ 7♦
    if straight:
        return 10                 # straight: 8♦ 9♠ 10♥
    if same_suit:
        return 5                  # flush: Q♥ 2♥ Q♥
    return 0                      # nothing: side bet loses



def match_the_dealer(cards, up_card):
    """Add up payouts for each of your cards that matches the dealer's up card."""
    total = 0
    for card in cards:
        if card == up_card:                  # same rank AND suit: 7♥ vs 7♥
            total += 11
        elif card[:-1] == up_card[:-1]:      # same rank only: 7♣ vs 7♥
            total += 4
    return total


money = 100
deck = build_shoe(6)

try:
    while True:

        if len(deck) < 312 * 0.25:                    # Casino reshuffle when about 25% of the shoe is left
            print("Shuffling a new shoe...")
            deck = build_shoe(6)

        print(f"Cards left in shoe: {len(deck)}")
        try:
            bet = int(input(f"What is your bet? (Please input a number betwenn 1 and {money}) "))
            pp_sidebet = int(input("Perfect Pairs sidebet? (Enter 0 to skip) "))
            tp_sidebet = int(input("21+3 sidebet? (Enter 0 to skip) "))
            mp_sidebet = int(input("Match the Dealer sidebet? (Enter 0 to skip) "))
        except ValueError:
            print("That's not a number, try again.")
            continue
        if bet < 1:
            print("Please enter a valid number")
            continue
        elif bet > money:
            print("You don't have enough money! (Lower bet amount)")
            continue
        elif pp_sidebet < 0 or bet + pp_sidebet > money:
            print(f"Side bet must be between 0 and {money - bet}")
            continue

        # Deal two cards each, alternating. Start with empty hands so
        # show_table has both lists from the very first card.
        player = []
        dealer = []

        player.append(deck.pop())
        show_table([player], dealer)
        time.sleep(0.7)

        dealer.append(deck.pop())
        show_table([player], dealer)
        time.sleep(0.7)

        player.append(deck.pop())
        show_table([player], dealer)
        time.sleep(0.7)
        
        dealer.append(deck.pop())
        show_table([player], dealer)   # 2nd dealer card shows face down
        time.sleep(0.7)

        if pp_sidebet > 0:
            multiplier = perfect_pairs(player[0], player[1])
            if multiplier > 0:
                print(f"Perfect Pairs pays {multiplier} to 1! +${pp_sidebet * multiplier}")
                money += pp_sidebet * multiplier
            else:
                print(f"No pair. Perfect Pairs lost: -${pp_sidebet}")
                money -= pp_sidebet
            time.sleep(1.5)

        if tp_sidebet > 0:
            multiplier = twenty_one_plus_three([player[0], player[1], dealer[0]])
            if multiplier > 0:
                print(f"21+3 pays {multiplier} to 1! +${tp_sidebet * multiplier}")
                money += tp_sidebet * multiplier
            else:
                print(f"No hand. 21+3 lost: -${tp_sidebet}")
                money -= tp_sidebet
            time.sleep(1.5)

        if mp_sidebet > 0:
            multiplier = match_the_dealer([[player[0], player[1]]], dealer[0])
            if multiplier > 0:
                print(f"Match the Dealer pays {multiplier} to 1! +${mp_sidebet * multiplier}")
                money += mp_sidebet * multiplier
            else:
                print(f"No match. Match the Dealer lost: -${mp_sidebet}")
                money -= mp_sidebet
            time.sleep(1.5)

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

        if player_bj or dealer_bj:
            print("Dealer flips their hidden card...")
            time.sleep(1)
            show_table([player], dealer, hide_dealer=False)
            time.sleep(0.5)

        # Settle the insurance side bet before the main hand
        # (moved below the flip so the screen clear doesn't wipe the message)
        if insurance > 0:
            if dealer_bj:
                print(f"Insurance pays! +${insurance * 2}")
                money += insurance * 2
            else:
                print(f"No dealer blackjack. Insurance lost: -${insurance}")
                money -= insurance
                time.sleep(1)

        if player_bj or dealer_bj:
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
                    show_table(hands, dealer)   # CHANGED: draw both split hands

            # Play each hand one at a time
            surrendered = []   # True/False for each hand, lines up with hands and bets
            for i in range(len(hands)):
                # Money not already riding on your other hands, so doubling can't overspend
                available = money - (sum(bets) - bets[i])
                can_surrender = len(hands) == 1   # no surrender after a split
                bets[i], gave_up = play_hand(hands[i], deck, bets[i], available, can_surrender, hands, dealer, i + 1)
                surrendered.append(gave_up)


            print("Dealer flips their hidden card...")
            time.sleep(1)
            show_table(hands, dealer, hide_dealer=False)   # CHANGED: full table, dealer face up

            # The dealer only plays if at least one of your hands is still alive (not busted)
            alive = False
            for i in range(len(hands)):
                if hand_value(hands[i]) <= 21:
                    alive = True

            if alive:
                while hand_value(dealer) < 17 or (hand_value(dealer) == 17 and is_soft(dealer)):
                    time.sleep(1)                # pause before each dealer card
                    dealer.append(deck.pop())
                    show_table(hands, dealer, hide_dealer=False)   # CHANGED: redraw each dealer hit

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
except KeyboardInterrupt:
    print("\nThanks for playing")
