import math
import random


class Nim:
    def __init__(self, initial=[1, 3, 5, 7]):
        self.piles = initial.copy()
        self.player = 0
        self.winner = None

    @classmethod
    def available_actions(cls, piles):
        actions = set()

        for i, pile in enumerate(piles):
            for j in range(1, pile + 1):
                actions.add((i, j))

        return actions

    def switch_player(self):
        self.player = 1 - self.player

    def move(self, action):
        pile, count = action

        if self.winner is not None:
            raise Exception("Game already won")

        if pile < 0 or pile >= len(self.piles):
            raise Exception("Invalid pile")

        if count < 1 or count > self.piles[pile]:
            raise Exception("Invalid number of objects")

        self.piles[pile] -= count
        self.switch_player()

        if all(pile == 0 for pile in self.piles):
            self.winner = self.player


class NimAI:
    def __init__(self, alpha=0.5, epsilon=0.1):
        self.q = {}
        self.alpha = alpha
        self.epsilon = epsilon

    def get_q_value(self, state, action):
        return self.q.get((tuple(state), action), 0)

    def update_q_value(self, state, action, old_q, reward, future_rewards):
        new_q = old_q + self.alpha * (
            reward + future_rewards - old_q
        )

        self.q[(tuple(state), action)] = new_q

    def best_future_reward(self, state):
        actions = Nim.available_actions(state)

        if not actions:
            return 0

        return max(
            self.get_q_value(state, action)
            for action in actions
        )

    def choose_action(self, state, epsilon=True):
        actions = list(Nim.available_actions(state))

        if not actions:
            return None

        if epsilon and random.random() < self.epsilon:
            return random.choice(actions)

        best_reward = max(
            self.get_q_value(state, action)
            for action in actions
        )

        best_actions = [
            action for action in actions
            if self.get_q_value(state, action) == best_reward
        ]

        return random.choice(best_actions)

    def update(self, old_state, action, new_state, reward):
        old_q = self.get_q_value(old_state, action)
        future_rewards = self.best_future_reward(new_state)

        self.update_q_value(
            old_state,
            action,
            old_q,
            reward,
            future_rewards
        )


def train(n):
    player = NimAI()
    opponent = NimAI()

    for _ in range(n):
        game = Nim()

        last = {
            0: {"state": None, "action": None},
            1: {"state": None, "action": None}
        }

        while True:
            state = game.piles.copy()
            action = player.choose_action(state)

            last[game.player]["state"] = state
            last[game.player]["action"] = action

            game.move(action)

            new_state = game.piles.copy()

            if game.winner is not None:
                player.update(
                    state, action, new_state,
                    -1 if game.winner != 0 else 1
                )
                break

            player, opponent = opponent, player

    return player


def play(ai, human_player=None):
    if human_player is None:
        human_player = random.randint(0, 1)

    game = Nim()

    while True:
        print("\nPiles:")

        for i, pile in enumerate(game.piles):
            print(f"Pile {i}: {pile}")

        if game.player == human_player:
            print("\nYour turn")

            while True:
                try:
                    pile = int(input("Choose pile: "))
                    count = int(input("Choose number of objects: "))

                    action = (pile, count)

                    if action not in Nim.available_actions(game.piles):
                        print("Invalid move. Try again.")
                        continue

                    break

                except ValueError:
                    print("Please enter valid numbers.")

        else:
            print("\nAI is thinking...")
            action = ai.choose_action(game.piles, epsilon=False)
            print(f"AI chooses pile {action[0]} and removes {action[1]} objects.")

        game.move(action)

        if game.winner is not None:
            if game.winner == human_player:
                print("\nYou win!")
            else:
                print("\nAI wins!")

            break


if __name__ == "__main__":
    ai = train(10000)
    play(ai)