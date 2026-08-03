import pytest

from power_product_maps.arithmetic import (
    discrete_log_table,
    is_prime,
    multiplicative_order,
    odd_primes_up_to,
    prime_factorization,
    primitive_root_prime,
)


def test_primality_and_generation() -> None:
    assert odd_primes_up_to(13) == [3, 5, 7, 11, 13]
    assert [is_prime(n) for n in (-1, 0, 1, 2, 9, 97)] == [False, False, False, True, False, True]


def test_factorization_roots_logs_and_order() -> None:
    assert prime_factorization(360) == {2: 3, 3: 2, 5: 1}
    g = primitive_root_prime(11)
    logs = discrete_log_table(11, g)
    assert {logs[x] for x in range(1, 11)} == set(range(10))
    assert multiplicative_order(g, 11) == 10


@pytest.mark.parametrize("value", [0, -1])
def test_bad_factorization(value: int) -> None:
    with pytest.raises(ValueError):
        prime_factorization(value)
