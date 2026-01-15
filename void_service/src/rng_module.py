import random


def generate_rng_data(size: int = 100, intention_bias: float = 0.5):
    """
    Generates a list of 0s and 1s, simulating a random number generator.

    :param size: Number of values to generate.
    :param intention_bias: Probability of getting a 1 (default 0.5 for random).
                           Increase for "intended" influence.
    :return: List of 0s and 1s.
    """
    return [1 if random.random() < intention_bias else 0 for _ in range(size)]