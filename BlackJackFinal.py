import numpy as np
import random
from copy import deepcopy
import sys
import matplotlib.pyplot as plt
from collections import defaultdict
import random
import sys
import os
from matplotlib.colors import ListedColormap

# Declares the Card class
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __repr__(self):
        return f'{self.rank} of {self.suit}'

suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'Jack', 'Queen', 'King', 'Ace']

# Makes list of cards objects from the suits and ranks list
deck = []
for suit in suits:
    for rank in ranks:
        deck.append(Card(rank, suit))

# Initially shuffles deck
random.shuffle(deck)

# Define variables globally so they may be used in all fucntions including actions
dealer =[]
player = []
playerBusted = False
dealerBusted = False
global playing
playing = True
numOfHands = 1
completedHands = 0
numOfHandsWon = 0

# Initialized our Q tables with zeros
q_values_qlearn = defaultdict(lambda: np.zeros(4))
q_values_sarsa = defaultdict(lambda: np.zeros(4))

totalHandsPlayed = 0
totalHandsWon = 0
numPush = 0
totalReward = 0
avg_rewards = []
win_rates = []
running_count = 0

# Q-learning round statistics
q_rounds_played = 0
q_rounds_won = 0
q_rounds_lost = 0
q_rounds_push = 0
q_totalReward = 0

# Updates the per round stats for every episode of q learning
def update_round_stats(rewards):
    global q_rounds_played, q_rounds_won, q_rounds_lost, q_rounds_push, q_totalReward

    q_rounds_played += 1
    total = sum(rewards) # This encourages doubling because it stores the reward value and not just win/loss

    if total > 0:
        q_rounds_won += 1
    elif total < 0:
        q_rounds_lost += 1
    else:
        q_rounds_push += 1

    q_totalReward += total

# SARSA round statistics
sarsa_rounds_played = 0
sarsa_rounds_won = 0
sarsa_rounds_lost = 0
sarsa_rounds_push = 0
sarsa_totalReward = 0

# Updates the per round stats for every episode of SARSA
def update_sarsa_round_stats(rewards):
    global sarsa_rounds_played, sarsa_rounds_won, sarsa_rounds_lost, sarsa_rounds_push, sarsa_totalReward

    sarsa_rounds_played += 1
    total = sum(rewards) # This encourages doubling because it stores the reward value and not just win/loss

    if total > 0:
        sarsa_rounds_won += 1
    elif total < 0:
        sarsa_rounds_lost += 1
    else:
        sarsa_rounds_push += 1

    sarsa_totalReward += total


# Shuffles the deck
def shuffle():
    global deck, running_count
    deck = []
    for suit in suits:
        for rank in ranks:
            deck.append(Card(rank, suit))
    random.shuffle(deck)
    running_count = 0

# Returns a delt card and removes it from the deck
def deal():
    if(len(deck) <= 10):
        shuffle()
    currentCard = deck[0]
    deck.pop(0)
    return currentCard

# Returns the total value of the hand
def totalHandRank(hand):
    total = 0
    aces = 0
    for card in hand:
        if card.rank == 'Ace':
            aces += 1
            total += 1          # count every ace as 1 first
        elif card.rank in ('King', 'Queen', 'Jack'):
            total += 10
        else:
            total += int(card.rank)
    if aces and total + 10 <= 21:
        total += 10             # upgrade one ace to 11 if it fits
    return total

# Returns boolean if the hand has busted
def handBustCheck(list):
        if(totalHandRank(list) > 21):
            busted = True
        else:
            busted = False
        return busted

# Deals a card
def hit(player):
    player.append(deal())
    
# Checks if the current hand is splittable
def canSplit(list): 
    # Make all face cards equal to 10
    tempList = deepcopy(list)
    for item in tempList:
        if(item.rank == 'King' or item.rank == 'Queen' or item.rank == 'Jack'):
            item.rank = '10'
    #Checks if values are equal
    if (len(tempList) == 2):
        if(tempList[0].rank == tempList[1].rank):
            return True
        else:
            return False

# Handles splitting functionality
def split(player, handNumber):
    global numOfHands
    numOfHands += 1
    split1 = [player[handNumber][0], deal()]
    split2 = [player[handNumber][1], deal()]

    # Delete handNumber
    player.pop(handNumber)
    # Append both at the handNumber index
    player.insert(handNumber, split2)
    player.insert(handNumber, split1)
    # Update hand multiplier
    original_mult = hand_multiplier.pop(handNumber)
    hand_multiplier.insert(handNumber, original_mult)
    hand_multiplier.insert(handNumber, original_mult)

# Calculates the reward payout for each hand.
def doWinnings(playerList, dealerList, multiplier = 1):

    if(handBustCheck(playerList)):
        return -1 * multiplier
    elif(handBustCheck(dealerList)):
        return 1 * multiplier
    elif(totalHandRank(dealerList) > totalHandRank(playerList)):
        return -1 * multiplier
    elif(totalHandRank(playerList) > totalHandRank(dealerList)):
        return 1 * multiplier
    else:
        return 0

# Does the end game logic including: Dealer hitting and the rewards for each hand
def doEnd(player):
    global dealer
    global dealerBusted
    global numOfHands
    global numOfHandsWon
    global totalHandsWon
    global numPush
    global totalHandsPlayed
    global totalReward

    if (not numOfBusts == completedHands):
        # Have dealer draw until 17 or above OR bust
        while(totalHandRank(dealer) < 17 and not dealerBusted):
            dealer.append(deal())
            dealerBusted = handBustCheck(dealer)

    rewards = [] 
    hands_won = 0
    # Total each hand
    for i in range(numOfHands):
        reward = (doWinnings(player[i], dealer, hand_multiplier[i]))
        rewards.append(reward)
        if reward > 0:
            hands_won += 1

    # Keeps track of global rewards for all episodes
    totalHandsPlayed += len(rewards)
    totalHandsWon += hands_won
    totalReward += sum(rewards)
    if sum(rewards) == 0:
        numPush += 1
    return rewards, hands_won

# Handles hitting, standing, doubling and splitting.
def actionHandling(player, action, handNumber):
    global dealer
    global dealerBusted
    global completedHands
    global numOfHands
    global numOfBusts
    dealerBusted = False
    reward = 0
    done_hand = False

    if action == "hit":
        hit(player[handNumber])

    elif action == "stand":
        completedHands += 1
        done_hand = True

    elif action == "double":
        hand_multiplier[handNumber] *= 2
        hit(player[handNumber])
        completedHands += 1
        done_hand = True

    elif action == "split":
            split(player, handNumber)

    if handBustCheck(player[handNumber]):
        reward = -1 *hand_multiplier[handNumber]
        numOfBusts += 1
        completedHands += 1
        done_hand = True

    next_obs = get_obs(completedHands if completedHands < len(player) else len(player)-1)
    return tuple(next_obs), reward, done_hand

# Starts the game
def playTurn():
    global dealer
    global player
    global hand_multiplier
    global playerBusted
    global dealerBusted
    global numOfHands
    global completedHands
    global numOfHandsWon
    global numOfBusts
    # Reset global variables
    hand_multiplier = [1]
    playerBusted = False
    dealerBusted = False
    numOfHands = 1
    completedHands = 0
    numOfHandsWon = 0
    numOfBusts = 0

    # Deals hand
    dealer = [deal(), deal()]
    for item in dealer:
        update_count(item)
    player = [[deal(), deal()]]
    for item in player[0]:
        update_count(item)

# Checks to see if there is one or more usable ace in the passed in hand
def has_usable_ace(hand):
    hard = 0
    for card in hand:
        if card.rank == 'Ace':
            hard += 1
        elif card.rank in ('King', 'Queen', 'Jack'):
            hard += 10
        else:
            hard += int(card.rank)
    return any(card.rank == 'Ace' for card in hand) and hard + 10 <= 21

# Checks if the either of the initial hands are blackjack
def check_initial_bj():
    done = False
    reward = 0.0
    if(totalHandRank(dealer) == 21 and totalHandRank(player[0]) == 21):
        reward = 0.0
    elif(totalHandRank(player[0]) == 21 and totalHandRank(dealer) != 21):
        reward = 1.5
        done = True
    elif(totalHandRank(dealer) == 21):
        reward = -1.0
    return done, reward

# Gives the model a list of valid actions to take
def get_valid_actions(handNum):
    valid = []
    # Checks if handNum is a valid value
    if handNum is None or handNum < 0 or handNum >= len(player):
        return valid
    hand = player[handNum]

    # Adds valid function to list to send back to model
    if handBustCheck(hand):
        return valid
    valid.append("hit")
    valid.append("stand")
    if len(hand) == 2:
        valid.append("double")
    if canSplit(hand):
        valid.append("split")
    return valid

# Creates running count based on seen cards
def update_count(item):
    global running_count
    if item.rank in ["2", "3", "4", "5", "6"]:
        running_count += 1
    elif item.rank in ["10", "King", "Queen", "Jack", "Ace"]:
        running_count -= 1

# Generalizes the count. Using a full count overloads and explodes the Q tables
def get_count_bucket(count):
    if count <= -4:
        return -2  # Very low 
    elif count <= -1:
        return -1   # Low
    elif count <= 1:
        return 0   # Neutral count
    elif count <= 4:
        return 1 # High
    else: 
        return 2 # Very high

# Changes the value of alpha based on the current card count and other factors
def get_alpha(total, _, episode):
    count_bucket = get_count_bucket(running_count)
    base_alpha = max(0.05, 0.7 * (0.999999 ** episode))

    if total >= 18:
        base_alpha *= 0.5

    if count_bucket in [-2,2]:
        base_alpha *= 1.3
        base_alpha = min(base_alpha, 0.5)

    return base_alpha

# Changes the value of epsilon based on the current card count and other factors
def get_epsilon(total, useable_ace, episode):
    count_bucket = get_count_bucket(running_count)
    base_epsilon = max(0.02, 0.7 * (0.99999 ** episode))

    if total <= 11 or useable_ace or count_bucket in [-2,2]:
        base_epsilon *= 1.5
        base_epsilon = min(base_epsilon, 0.5)
    
    return base_epsilon


# Gets the current state/obs of the game
def get_obs(current_hand):
    hand = player[current_hand]
    dealer_total = 0
    total = totalHandRank(hand[:])
    usable_ace = has_usable_ace(hand)

    if(dealer[0].rank == "Ace"):
        dealer_total = 11
    else:
        if(dealer[0].rank in ("King", "Queen", "Jack")):
            dealer_total = 10
        else:
            dealer_total = int(dealer[0].rank)
    return (total, dealer_total, usable_ace)

# Trains a model using q learning
def q_learn_train(episodes):
    # Initial parameters that will change per episode
    alpha, epsilon, gamma = 0.2, 0.1, 0.925
    actions = ["hit", "stand", "double", "split"]
    action_idx_map = {a: i for i, a in enumerate(actions)} # maps actions to indices in the Q table
    global q_totalReward

    # Iterates over the number of training episodes
    for i in range(episodes):
        playTurn() # Resets state and deals cards
        done, reward = check_initial_bj() # Checks for initial blackjack

        # Tracks which player hands are still active (player may have multiple split hands)
        active_hands = [i for i in range(len(player))]
        done = False

        # Play until all hands are finished
        while not done:
            for hand_num in active_hands[:]:  # Iterate over a copy because we may remove hands
                # Get current observation
                obs = get_obs(hand_num)
                total, _, useable_ace = obs
                valid_actions = get_valid_actions(hand_num) # Determines valid actions

                # Alpha and epsilon based on episode, hand total, and running count
                alpha = get_alpha(total, useable_ace, i)
                epsilon = get_epsilon(total, useable_ace, i)

                # If there are no valid actions, start next hand
                if not valid_actions:
                    active_hands.remove(hand_num)
                    continue

                # Epsilon greedy: explore vs exploit
                if random.uniform(0, 1) < epsilon:
                    # Explore (random action)
                    action = random.choice(valid_actions)
                else:
                    # Exploit: choose the best action from Q table
                    valid_idxs = [action_idx_map[a] for a in valid_actions]
                    best_idx = int(np.argmax(q_values_qlearn[obs][valid_idxs]))
                    action = valid_actions[best_idx]

                # Take the action
                next_obs, reward, done_hand = actionHandling(player, action, hand_num)

                # Q-learning update equation
                q_values_qlearn[obs][action_idx_map[action]] += alpha * (
                    reward + gamma * np.max(q_values_qlearn[next_obs]) - q_values_qlearn[obs][action_idx_map[action]]
                )

                # Remove hand if done
                if done_hand and hand_num in active_hands:
                    active_hands.remove(hand_num)

            # If there re no active hands, finish the episode
            if not active_hands:
                done = True

        # Update global statistics
        rewards, _ = doEnd(player)
        update_round_stats(rewards)

# Tests our trained q learning model
def q_learn_test(episodes):
    # Define actions and map them to indices in the Q table
    actions = ["hit", "stand", "double", "split"]
    action_idx_map = {a: i for i, a in enumerate(actions)}

    # Counters for stat tracking
    wins = 0
    losses = 0
    pushes = 0
    total_reward = 0

    #Iterate over number of test episodes
    for _ in range(episodes):
        playTurn()
        done, reward = check_initial_bj() # checks for initial blackjack
        # handles initial blackjack rewards
        if done:
            total_reward += reward
            if reward > 0: wins += 1
            elif reward < 0: losses += 1
            else: pushes += 1
            continue

        # Tracks the players active hands (splitting)
        active_hands = [i for i in range(len(player))]
        # Play until all hands are finished
        while active_hands:
            for hand_num in active_hands[:]:
                obs = get_obs(hand_num)
                valid_actions = get_valid_actions(hand_num)
                # If no valid actions, move to next hand
                if not valid_actions:
                    active_hands.remove(hand_num)
                    continue

                # Exploit learned Q-values
                valid_idxs = [action_idx_map[a] for a in valid_actions]
                best_idx = int(np.argmax(q_values_qlearn[obs][valid_idxs]))
                action = valid_actions[best_idx]

                # Take the action
                _, reward, done_hand = actionHandling(player, action, hand_num)
                if done_hand and hand_num in active_hands:
                    active_hands.remove(hand_num)

        #Calculates rewards and updates counter variables
        rewards, _ = doEnd(player)
        total = sum(rewards)
        total_reward += total
        if total > 0: wins += 1
        elif total < 0: losses += 1
        else: pushes += 1

    # Stat calculation
    win_rate = wins / (wins + losses) * 100 if (wins + losses) > 0 else 0
    ev = total_reward / episodes
    print(f"Q-learning Test Results: Win Percentage = {win_rate:.2f}%, EV = {ev:.4f}, Pushes = {pushes}")

# Trains a model using SARSA
def sarsa_train(episodes):
    # Initialize parameters that will change per episode
    alpha, epsilon, gamma = 0.2, 0.1, 0.85
    actions = ["hit", "stand", "double", "split"]
    action_idx_map = {a: i for i, a in enumerate(actions)} # maps action names to indices in the Q table
    global sarsa_totalReward

    # Iterates over the training episodes
    for i in range(episodes):
        playTurn()
        done, reward = check_initial_bj() # checks for initial blackjack

        # Tracks the players active hands (splitting)
        active_hands = [i for i in range(len(player))]
        done = False

        # Initialize first action per hand
        hand_actions = {}
        for hand_num in active_hands:
            obs = get_obs(hand_num)
            total, _, useable_ace = obs

            # Epsilon greedy handling
            valid_actions = get_valid_actions(hand_num)
            if valid_actions:
                if random.uniform(0,1) < epsilon:
                    hand_actions[hand_num] = random.choice(valid_actions)
                else:
                    valid_idxs = [action_idx_map[a] for a in valid_actions]
                    best_idx = int(np.argmax(q_values_sarsa[obs][valid_idxs]))
                    hand_actions[hand_num] = valid_actions[best_idx]

                # Change aplha and epsilon based on episode, hand total, and running count
                alpha = get_alpha(total, useable_ace, i)
                epsilon = get_epsilon(total, useable_ace, i)

        # Play until all hands are finished
        while not done:
            for hand_num in active_hands[:]:
                obs = get_obs(hand_num)
                # Current action for this hand
                action = hand_actions[hand_num]
                # Takes the chosen action
                next_obs, reward, done_hand = actionHandling(player, action, hand_num)

                # Choose the next action with epsilon greedy
                next_valid_actions = get_valid_actions(hand_num)
                if next_valid_actions:
                    # Epsilon greedy: explore vs exploit for next action
                    if random.uniform(0,1) < epsilon:
                        next_action = random.choice(next_valid_actions)
                    else:
                        next_idxs = [action_idx_map[a] for a in next_valid_actions]
                        best_idx = int(np.argmax(q_values_sarsa[next_obs][next_idxs]))
                        next_action = next_valid_actions[best_idx]
                else:
                    next_action = None

                # SARSA update equation
                if next_action is not None:
                    next_action_idx = action_idx_map[next_action]
                    q_values_sarsa[obs][action_idx_map[action]] += alpha * (
                        reward + gamma * q_values_sarsa[next_obs][next_action_idx] - q_values_sarsa[obs][action_idx_map[action]]
                    )
                else:
                    # Terminal update
                    q_values_sarsa[obs][action_idx_map[action]] += alpha * (reward - q_values_sarsa[obs][action_idx_map[action]])

                # Advance hand
                if next_action is not None:
                    hand_actions[hand_num] = next_action

                # Remove hand if done
                if done_hand and hand_num in active_hands:
                    active_hands.remove(hand_num)
                    hand_actions.pop(hand_num, None)

            # If no more active hands, finish episode
            if not active_hands:
                done = True

        # Update global statistics
        rewards, _ = doEnd(player)
        update_sarsa_round_stats(rewards)

# Tests our trained SARSA model
def sarsa_test(episodes):
    #Defines actions and maps them to indices in the Q table
    actions = ["hit", "stand", "double", "split"]
    action_idx_map = {a: i for i, a in enumerate(actions)}

    # Counters for stat tracking
    wins = 0
    losses = 0
    pushes = 0
    total_reward = 0

    # Iterate over number of testing episodes
    for _ in range(episodes):
        playTurn()
        done, reward = check_initial_bj() # checks for initial blackjack
        # Handles initial blackjack
        if done:
            total_reward += reward
            if reward > 0: wins += 1
            elif reward < 0: losses += 1
            else: pushes += 1
            continue
        
        # Tracks the players active hands (splitting)
        active_hands = [i for i in range(len(player))]
        # Play until all hands are done
        while active_hands:
            for hand_num in active_hands[:]:
                obs = get_obs(hand_num)
                valid_actions = get_valid_actions(hand_num)
                # If no valid actions, finish hand
                if not valid_actions:
                    active_hands.remove(hand_num)
                    continue

                # Exploit learned SARSA Q-values
                valid_idxs = [action_idx_map[a] for a in valid_actions]
                best_idx = int(np.argmax(q_values_sarsa[obs][valid_idxs]))
                action = valid_actions[best_idx]

                # Take the action
                _, reward, done_hand = actionHandling(player, action, hand_num)

                # If hand is finished, remove it from active hands
                if done_hand and hand_num in active_hands:
                    active_hands.remove(hand_num)

        # Calculates rewards and updates counter variables
        rewards, _ = doEnd(player)
        total = sum(rewards)
        total_reward += total
        if total > 0: wins += 1
        elif total < 0: losses += 1
        else: pushes += 1

    # Stat calculation
    win_rate = wins / (wins + losses) * 100 if (wins + losses) > 0 else 0
    ev = total_reward / episodes
    print(f"SARSA Test Results: Win Percemtage = {win_rate:.2f}%, EV = {ev:.4f}, Pushes = {pushes}")



# Setup for multi-function live graphing
plt.ion()  # Enable interactive plotting

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Win rate plot
sarsa_line, = ax1.plot([], [], label="SARSA", color="blue")
qlearn_line, = ax1.plot([], [], label="Q-learning", color="orange")
ax1.set_title("Win Rate During Training")
ax1.set_xlabel("Episodes")
ax1.set_ylabel("Win Rate (%)")
ax1.grid(True)
ax1.legend()

# EV plot
sarsa_ev_line, = ax2.plot([], [], label="SARSA EV", color="blue")
qlearn_ev_line, = ax2.plot([], [], label="Q-learning EV", color="orange")
ax2.set_title("Expected Value During Training")
ax2.set_xlabel("Episodes")
ax2.set_ylabel("EV")
ax2.grid(True)
ax2.legend()

# Data lists
qlearn_episodes = []
qlearn_win_rates = []
qlearn_evs = []

sarsa_episodes = []
sarsa_win_rates = []
sarsa_evs = []


episodes = 250000

print("Training...")

for i in range(episodes):
    q_learn_train(1)
    sarsa_train(1)

    if (i+1) % 1000 == 0:
        # Append current episode
        qlearn_episodes.append(i+1)
        sarsa_episodes.append(i+1)

        # Append new data
        qlearn_win_rate = (q_rounds_won / (q_rounds_won + q_rounds_lost) if (q_rounds_won +q_rounds_lost) > 0 else 0) * 100
        qlearn_win_rates.append(qlearn_win_rate)
        qlearn_evs.append(q_totalReward / q_rounds_played if q_rounds_played else 0)

        sarsa_win_rate = (sarsa_rounds_won / (sarsa_rounds_won + sarsa_rounds_lost) if (q_rounds_won +q_rounds_lost) > 0 else 0) * 100
        sarsa_win_rates.append(sarsa_win_rate)
        sarsa_evs.append(sarsa_totalReward / sarsa_rounds_played if sarsa_rounds_played else 0)

        # Update line data
        if len(qlearn_episodes) == len(qlearn_win_rates):
            qlearn_line.set_data(qlearn_episodes, qlearn_win_rates)

        if len(qlearn_episodes) == len(qlearn_evs):
            qlearn_ev_line.set_data(qlearn_episodes, qlearn_evs)

        if len(sarsa_episodes) == len(sarsa_win_rates):
            sarsa_line.set_data(sarsa_episodes, sarsa_win_rates)

        if len(sarsa_episodes) == len(sarsa_evs):
            sarsa_ev_line.set_data(sarsa_episodes, sarsa_evs)


        # Autoscale axes
        ax1.relim()
        ax1.autoscale_view()
        ax2.relim()
        ax2.autoscale_view()

        plt.pause(0.01)

print(totalHandRank([Card('10','Spades'), Card('Ace','Spades'), Card('Ace','Hearts')]))
print("Finished Training\nTesting...")

q_learn_test(100000)
sarsa_test(100000)



plt.ioff()
plt.show()




#alpha, epsilon, gamma tweaking info
#the lower gamma is the higher accuracy SARSA is and vicer-versa, q-learning stays around the same.
#0.2 seems to be the best alpha value
#lower epsilon = more exploiting = way higher win rate