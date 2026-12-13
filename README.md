# Reinforcement Learning Blackjack

A Python project that trains two tabular agents, Q-Learning and SARSA, to play blackjack, and compares them.

> **Work in progress.** The agents don't yet receive the win or loss from the end of a hand, so the learned strategies are not reliable.

## What's included

- A single-deck blackjack game written from scratch
- Q-Learning and SARSA agents with hit, stand, double down and split
- Learning and exploration rates that vary by episode, hand and card count
- Live plots of win rate and expected value during training
- A test run of each agent after training

State: `(player_total, dealer_upcard, usable_ace)`

## Running it

```
pip install numpy matplotlib
python BlackJackFinal.py
```

It trains each agent on 250,000 hands, then tests each on 100,000.

## Known issues

- Showdown results are not fed back into the Q-tables; only busts are penalized.
- The second hand after a split is never played.
- Aces in the dealer's hand are reordered, so the agent usually sees the other card as the upcard.
- Some hands with two or more aces are totaled incorrectly.
- The card count only includes the initial deal, including the dealer's hidden card.
