import random  # toolbox for shuffling
import time    # toolbox for timers


# ---------- Constants ----------
# Constants live at the top in ALL CAPS so the settings are easy to find and change.
NUM_DECKS = 6          # decks in the shoe
RESHUFFLE_AT = 0.25    # reshuffle when less than 25% of the shoe is left
STARTING_MONEY = 100   # bankroll at the start of the game
DEAL_DELAY = 0.7       # seconds between dealt cards
RESULT_DELAY = 1.5     # seconds to read a side bet result

# Rank -> position, used to check straights in 21+3.
# A dictionary looks things up by name: ORDER["Q"] gives 12.
ORDER = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8,
         "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14}

# Hi-Lo card counting values. Low cards help the player (+1), high cards help the dealer (-1).
HI_LO = {"2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
         "7": 0, "8": 0, "9": 0,
         "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1}


# ---------- Drawing the table ----------

def card_lines(card):
    """Turn a card like "10♥" into 5 lines of ASCII art."""
    rank = card[:-1]
    suit = card[-1]

    if suit in ["♥", "♦"]:
        # ANSI codes: "\033[31m" switches the terminal text to red,
        # and "\033[0m" switches it back. They take up no space on screen,
        # so the card borders still line up.
        suit = f"\033[31m{suit}\033[0m"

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


def show_table(hands, dealer, hide_dealer=True):
    """Clear the screen, then draw the dealer on top and every player hand below.

    Takes a LIST of player hands, so it can draw both hands after a split.
    During the deal you pass [player], a list with one hand in it.
    """
    # ANSI codes: "\033[2J" clears the screen, "\033[H" moves the cursor to the top.
    # end="" stops print from adding its own newline.
    print("\033[2J\033[H", end="")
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


# ---------- Shoe and hand values ----------

def build_shoe(num_decks):
    """Make a shuffled shoe of num_decks full decks."""
    cards = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
    suits = ["♠", "♥", "♦", "♣"]

    shoe = []
    for _ in range(num_decks):                # repeat once per deck
        for rank in cards:                    # outer loop: each rank, "2" through "A"
            for suit in suits:                # inner loop: all 4 suits for that rank
                shoe.append(rank + suit)

    random.shuffle(shoe)                      # mix all the cards together
    return shoe


def hand_total(hand):
    """Add up a hand. Returns (total, soft).

    soft is True if an ace is still counted as 11.
    Returning two values at once is called a tuple: total, soft = hand_total(hand)
    """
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

    return total, aces > 0


def hand_value(hand):
    """The best total of a hand, treating aces as 11 or 1."""
    total, soft = hand_total(hand)   # unpack the tuple; we only need the total here
    return total


def is_soft(hand):
    """True if the hand has an ace still counted as 11."""
    total, soft = hand_total(hand)
    return soft


# ---------- Asking the player ----------

def ask_int(prompt, low, high):
    """Ask for a whole number from low to high (inclusive) and keep asking until it's valid."""
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("That's not a number, try again.")
            continue
        if number < low or number > high:
            print(f"Please enter a number between {low} and {high}.")
            continue
        return number


def ask_yes_no(prompt):
    """Ask a y/n question and return True for yes, False for no."""
    while True:
        answer = input(prompt).lower().strip()
        if answer in ["y", "n"]:
            return answer == "y"
        print("Please enter y or n. ")


def ask_action(options):
    """Show the action menu and return a choice that is actually on the menu."""
    # ", ".join() glues the list with commas; capitalize() uppercases the first letter
    prompt = ", ".join(options).capitalize() + "? "
    while True:
        choice = input(prompt).lower().strip()
        if choice in options:
            return choice
        print(f"Type one of: {', '.join(options)}")


# ---------- Playing a hand ----------

def play_hand(hand, deck, bet, money, can_surrender, hands, dealer, hand_num, stats, count):
    """Play one hand.

    Returns the bet (doubling can change it) and whether you surrendered.
    hands, dealer and hand_num let it redraw the whole table and say "Playing hand N".
    stats and count are dictionaries, so changes made here are seen by the caller.
    """
    while True:
        # Build the menu fresh each time, so options vanish once you've hit
        options = ["hit"]
        if len(hand) == 2 and bet * 2 <= money:   # double: first two cards, and you can afford it
            options.append("double")
        options.append("stand")
        if can_surrender and len(hand) == 2:      # surrender: first two cards, no split
            options.append("surrender")
        if len(hands) > 1:
            print(f"Playing hand {hand_num}")     # which split hand is up

        choice = ask_action(options)

        if choice == "hit":
            card = deck.pop()
            hand.append(card)        # lists change in place, so the caller sees this card
            count_card(count, card)  # a hit card is face up, so it counts
            show_table(hands, dealer)
            if hand_value(hand) > 21:
                print("Bust!")
                time.sleep(1)
                break
        elif choice == "double":
            stats["doubles"] += 1
            bet *= 2                 # double the bet
            card = deck.pop()
            hand.append(card)        # exactly one more card
            count_card(count, card)
            show_table(hands, dealer)
            if hand_value(hand) > 21:
                print("Bust!")
            time.sleep(1)
            break                    # no more cards after doubling
        elif choice == "surrender":
            print("You surrender. Half your bet back.")
            time.sleep(1)
            return bet, True         # leave right away: this hand is over
        elif choice == "stand":
            break

    # Two values back: the bet (numbers don't change in place like lists)
    # and False, meaning you didn't surrender
    return bet, False


def settle(hand, dealer, bet, stats):
    """Decide one hand against the dealer. Returns +bet, -bet, or 0, and records the result."""
    player_total = hand_value(hand)
    dealer_total = hand_value(dealer)

    if player_total > 21:
        print(f"You lose! -${bet}")
        stats["losses"] += 1
        return -bet
    elif dealer_total > 21:
        print(f"You win! Dealer busted! +${bet}")
        stats["wins"] += 1
        return bet
    elif dealer_total < player_total:
        print(f"You win! +${bet}")
        stats["wins"] += 1
        return bet
    elif dealer_total > player_total:
        print(f"You lose! -${bet}")
        stats["losses"] += 1
        return -bet
    else:
        print("Push! $0")
        stats["pushes"] += 1
        return 0


# ---------- Side bets ----------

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


def settle_side_bet(name, amount, multiplier, lose_message, stats):
    """Settle one side bet. Prints the result and returns how much money changes (+ or -)."""
    if multiplier > 0:
        winnings = amount * multiplier
        print(f"{name} pays {multiplier} to 1! +${winnings}")
        stats[name + " wins"] += 1
        time.sleep(RESULT_DELAY)
        return winnings
    print(f"{lose_message} {name} lost: -${amount}")
    stats[name + " losses"] += 1
    time.sleep(RESULT_DELAY)
    return -amount


# ---------- Card counting ----------

def count_card(count, card):
    """Add one visible card to the Hi-Lo running count."""
    count["running"] += HI_LO[card[:-1]]   # look up this rank's +1, 0 or -1


def true_count(count, cards_left):
    """Running count divided by decks remaining (cards left / 52)."""
    decks_left = cards_left / 52
    if decks_left == 0:
        return 0
    return count["running"] / decks_left


def count_hint(tc):
    """A short hint about who the true count favors."""
    if tc >= 2:
        return "The count favors you: more high cards are left."
    if tc <= -1:
        return "The count favors the dealer: more low cards are left."
    return "The count is about neutral."


def ask_count_quiz(count, cards_left, stats):
    """Ask the player for the running count and tell them if they were right."""
    while True:
        try:
            guess = int(input("What's the running count? "))
            break
        except ValueError:
            print("That's not a number, try again.")

    stats["count_questions"] += 1
    if guess == count["running"]:
        stats["count_correct"] += 1
        print("Correct!")
    else:
        tc = true_count(count, cards_left)
        decks_left = cards_left / 52
        print(f"Not quite. The running count is {count['running']}.")
        print(f"True count: {tc:.1f}  ({decks_left:.1f} decks left)")
        print(count_hint(tc))


# ---------- Stats ----------

def new_stats(money):
    """A dictionary holding every stat, all starting at 0 (or the starting bankroll)."""
    return {
        "rounds": 0,
        "hands": 0,
        "wins": 0,
        "losses": 0,
        "pushes": 0,
        "blackjacks": 0,
        "surrenders": 0,
        "doubles": 0,
        "splits": 0,
        "Perfect Pairs wins": 0,
        "Perfect Pairs losses": 0,
        "21+3 wins": 0,
        "21+3 losses": 0,
        "Match the Dealer wins": 0,
        "Match the Dealer losses": 0,
        "Insurance wins": 0,
        "Insurance losses": 0,
        "count_questions": 0,
        "count_correct": 0,
        "starting": money,
        "peak": money,
    }


def print_stats(stats, money):
    """Print the end-of-game summary."""
    print()
    print("===== Session stats =====")
    print(f"Rounds played:   {stats['rounds']}")
    print(f"Hands played:    {stats['hands']}  (each split hand counts)")
    print(f"Wins:            {stats['wins']}")
    print(f"Losses:          {stats['losses']}")
    print(f"Pushes:          {stats['pushes']}")
    print(f"Blackjacks:      {stats['blackjacks']}")
    print(f"Surrenders:      {stats['surrenders']}")
    print(f"Doubles:         {stats['doubles']}")
    print(f"Splits:          {stats['splits']}")

    if stats["hands"] > 0:
        win_rate = stats["wins"] / stats["hands"] * 100
        print(f"Win rate:        {win_rate:.1f}%")
    else:
        print("Win rate:        n/a")

    print("Side bets:")
    for name in ["Perfect Pairs", "21+3", "Match the Dealer", "Insurance"]:
        wins = stats[name + " wins"]
        losses = stats[name + " losses"]
        print(f"  {name}: {wins} won, {losses} lost")

    if stats["count_questions"] > 0:
        accuracy = stats["count_correct"] / stats["count_questions"] * 100
        print(f"Counting quiz:   {stats['count_correct']}/{stats['count_questions']} correct ({accuracy:.1f}%)")

    net = money - stats["starting"]
    sign = "+" if net >= 0 else "-"
    print(f"Starting money:  ${stats['starting']}")
    print(f"Peak bankroll:   ${stats['peak']}")
    print(f"Final money:     ${money}")
    print(f"Net result:      {sign}${abs(net)}")
    print("=========================")


# ---------- One round ----------

def play_round(deck, money, stats, count, trainer):
    """Play one round. Returns (deck, money, keep_playing)."""
    shoe_size = NUM_DECKS * 52
    if len(deck) < shoe_size * RESHUFFLE_AT:     # casino reshuffles when about 25% is left
        print("Shuffling a new shoe...")
        deck = build_shoe(NUM_DECKS)
        count["running"] = 0                    # a new shoe starts the count over

    print(f"Cards left in shoe: {len(deck)}")

    if trainer:
        ask_count_quiz(count, len(deck), stats)

    # Each bet is asked on its own, so a bad side bet only re-asks that side bet.
    bet = ask_int(f"What is your bet? (Please input a number between 1 and {money}) ", 1, money)
    pp_sidebet = ask_int("Perfect Pairs sidebet? (Enter 0 to skip) ", 0, money - bet)
    tp_sidebet = ask_int("21+3 sidebet? (Enter 0 to skip) ", 0, money - bet - pp_sidebet)
    md_sidebet = ask_int("Match the Dealer sidebet? (Enter 0 to skip) ", 0,
                         money - bet - pp_sidebet - tp_sidebet)

    stats["rounds"] += 1

    # Deal two cards each, alternating. Start with empty hands so
    # show_table has both lists from the very first card.
    player = []
    dealer = []

    card = deck.pop()
    player.append(card)
    count_card(count, card)
    show_table([player], dealer)
    time.sleep(DEAL_DELAY)

    card = deck.pop()
    dealer.append(card)              # dealer's up card is visible
    count_card(count, card)
    show_table([player], dealer)
    time.sleep(DEAL_DELAY)

    card = deck.pop()
    player.append(card)
    count_card(count, card)
    show_table([player], dealer)
    time.sleep(DEAL_DELAY)

    dealer.append(deck.pop())        # hole card stays face down, so it is NOT counted yet
    show_table([player], dealer)
    time.sleep(DEAL_DELAY)
    hole_counted = False

    if pp_sidebet > 0:
        multiplier = perfect_pairs(player[0], player[1])
        money += settle_side_bet("Perfect Pairs", pp_sidebet, multiplier, "No pair.", stats)

    if tp_sidebet > 0:
        multiplier = twenty_one_plus_three([player[0], player[1], dealer[0]])
        money += settle_side_bet("21+3", tp_sidebet, multiplier, "No hand.", stats)

    if md_sidebet > 0:
        multiplier = match_the_dealer([player[0], player[1]], dealer[0])
        money += settle_side_bet("Match the Dealer", md_sidebet, multiplier, "No match.", stats)

    # Insurance: only offered when the dealer shows an Ace.
    # It costs half your bet and pays 2 to 1 if the dealer has blackjack.
    insurance = 0
    if dealer[0][:-1] == "A" and bet + bet // 2 <= money:
        if ask_yes_no("Dealer shows an Ace. Insurance? (y/n) "):
            insurance = bet // 2     # half your bet, rounded down

    player_bj = hand_value(player) == 21
    dealer_bj = hand_value(dealer) == 21

    if player_bj or dealer_bj:
        print("Dealer flips their hidden card...")
        time.sleep(1)
        if not hole_counted:
            count_card(count, dealer[1])
            hole_counted = True
        show_table([player], dealer, hide_dealer=False)
        time.sleep(0.5)

    # Settle the insurance side bet before the main hand
    # (below the flip so the screen clear doesn't wipe the message)
    if insurance > 0:
        if dealer_bj:
            print(f"Insurance pays! +${insurance * 2}")
            money += insurance * 2
            stats["Insurance wins"] += 1
        else:
            print(f"No dealer blackjack. Insurance lost: -${insurance}")
            money -= insurance
            stats["Insurance losses"] += 1
            time.sleep(1)

    if player_bj or dealer_bj:
        stats["hands"] += 1
        if player_bj and dealer_bj:
            print("Both blackjack. Push! $0")
            stats["pushes"] += 1
        elif player_bj:
            winnings = int(bet * 1.5)
            print(f"Blackjack! +${winnings}")
            money += winnings
            stats["wins"] += 1
            stats["blackjacks"] += 1
        else:
            print(f"Dealer has blackjack. You lose! -${bet}")
            money -= bet
            stats["losses"] += 1
    else:
        # Keep every hand and its bet in matching lists.
        # Normally there's just one hand; a split makes it two.
        hands = [player]
        bets = [bet]

        # Splitting is allowed when both cards match and you can cover a second bet.
        # Insurance has already been settled by this point, so money already reflects it.
        # Compare ranks only ([:-1] drops the suit), so 8♠ and 8♥ can split.
        if player[0][:-1] == player[1][:-1] and bet * 2 <= money:
            if ask_yes_no("Split? (y/n) "):
                stats["splits"] += 1
                # Each card starts its own hand and gets one new card
                card_a = deck.pop()
                card_b = deck.pop()
                hands = [[player[0], card_a], [player[1], card_b]]
                bets = [bet, bet]
                count_card(count, card_a)
                count_card(count, card_b)
                show_table(hands, dealer)

        # Play each hand one at a time
        surrendered = []   # True/False for each hand, lines up with hands and bets
        for i in range(len(hands)):
            # Money not already riding on your other hands, so doubling can't overspend
            available = money - (sum(bets) - bets[i])
            can_surrender = len(hands) == 1   # no surrender after a split
            bets[i], gave_up = play_hand(hands[i], deck, bets[i], available,
                                         can_surrender, hands, dealer, i + 1, stats, count)
            surrendered.append(gave_up)

        print("Dealer flips their hidden card...")
        time.sleep(1)
        if not hole_counted:
            count_card(count, dealer[1])
            hole_counted = True
        show_table(hands, dealer, hide_dealer=False)

        # The dealer only plays if at least one of your hands is still alive.
        # A surrendered hand still counts as alive, so the dealer plays it out.
        alive = False
        for i in range(len(hands)):
            if surrendered[i] or hand_value(hands[i]) <= 21:
                alive = True

        if alive:
            # Dealer hits soft 17: below 17, or exactly 17 with an ace counted as 11
            while hand_value(dealer) < 17 or (hand_value(dealer) == 17 and is_soft(dealer)):
                time.sleep(1)                # pause before each dealer card
                card = deck.pop()
                dealer.append(card)
                count_card(count, card)
                show_table(hands, dealer, hide_dealer=False)

        # Settle each hand against the dealer
        time.sleep(0.5)
        for i in range(len(hands)):
            stats["hands"] += 1
            if len(hands) > 1:
                print(f"Hand {i + 1}: ", end="")  # end="" keeps the result on the same line
            if surrendered[i]:
                lost = bets[i] // 2
                print(f"Surrendered. -${lost}")
                money -= lost                # lose half the bet
                stats["surrenders"] += 1
            else:
                money += settle(hands[i], dealer, bets[i], stats)

    # If the hole card was somehow never flipped, count it now that the round is over
    if not hole_counted:
        count_card(count, dealer[1])

    stats["peak"] = max(stats["peak"], money)
    print(f"${money} remaining")

    if money <= 0:
        print("You're broke!")
        return deck, money, False
    if not ask_yes_no("Play again? (y/n) "):
        print("Thanks for playing!")
        return deck, money, False
    return deck, money, True


# ---------- Game ----------

def main():
    """Run the whole game, then print the stats summary however it ends."""
    money = STARTING_MONEY
    deck = build_shoe(NUM_DECKS)
    stats = new_stats(money)
    count = {"running": 0}

    print("Welcome to Blackjack!")
    trainer = False

    try:
        # Inside the try, so Ctrl+C at this question also ends cleanly with the stats.
        trainer = ask_yes_no("Turn on the card counting trainer? (y/n) ")
        if trainer:
            print("Counting trainer on. Hi-Lo: 2-6 = +1, 7-9 = 0, 10-A = -1.")
            print("You'll be quizzed on the running count before each bet.")
        keep_playing = True
        while keep_playing:
            deck, money, keep_playing = play_round(deck, money, stats, count, trainer)
    except KeyboardInterrupt:
        print("\nThanks for playing!")

    print_stats(stats, money)


# This guard means main() only runs when you start this file directly
# (python3 blackjack.py). If another file imports it, the game won't start by itself.
if __name__ == "__main__":
    main()
