import math
import random

from power_product_maps.rsa_shear_demo import evaluate, generate_toy_key, invert, reduction_sample


def test_triangular_inversion() -> None:
    key = generate_toy_key()
    for x, y in ((1, 2), (42, 99), (key.modulus - 1, key.modulus - 2)):
        assert invert(key, *evaluate(key, x, y, 5, 7), 5, 7) == (x, y)


def test_reduction_second_coordinate_is_uniform_bijection() -> None:
    key = generate_toy_key()
    challenge = pow(42, key.public_exponent, key.modulus)
    samples = {reduction_sample(key, challenge, y)[1] for y in range(key.modulus)}
    assert samples == set(range(key.modulus))


def test_random_correctness() -> None:
    key = generate_toy_key()
    rng = random.Random(20260801)
    for _ in range(100):
        x = rng.randrange(key.modulus)
        while math.gcd(x, key.modulus) != 1:
            x = rng.randrange(key.modulus)
        point = (x, rng.randrange(key.modulus))
        assert invert(key, *evaluate(key, *point, 3, 2), 3, 2) == point
