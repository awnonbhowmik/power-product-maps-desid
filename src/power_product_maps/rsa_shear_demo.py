"""Educational RSA triangular-shear demonstrator; not production cryptography.

Security is inherited solely from textbook RSA on the first coordinate.  The
public power--product term is an efficiently reversible triangular shear once
that coordinate is known and does not define a new hardness assumption.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RSAKey:
    modulus: int
    public_exponent: int
    private_exponent: int


def generate_toy_key(p: int = 61, q: int = 53, public_exponent: int = 17) -> RSAKey:
    """Generate a fixed-size toy RSA key for correctness tests only."""
    modulus = p * q
    phi = (p - 1) * (q - 1)
    private_exponent = pow(public_exponent, -1, phi)
    return RSAKey(modulus, public_exponent, private_exponent)


def shear(x: int, modulus: int, a: int, b: int) -> int:
    """Evaluate the public shear value modulo the RSA modulus."""
    return pow(x, a, modulus) * pow(b, x, modulus) % modulus


def evaluate(key: RSAKey, x: int, y: int, a: int, b: int) -> tuple[int, int]:
    """Evaluate ``(RSA(x), y + shear(x))`` on ``Z_N x Z_N``."""
    if not (0 <= x < key.modulus and 0 <= y < key.modulus):
        raise ValueError("coordinates must lie in the stated residue ranges")
    if math.gcd(x, key.modulus) != 1:
        raise ValueError("the first coordinate must be a unit modulo N")
    return pow(x, key.public_exponent, key.modulus), (y + shear(x, key.modulus, a, b)) % key.modulus


def invert(key: RSAKey, u: int, v: int, a: int, b: int) -> tuple[int, int]:
    """Invert the triangular map with the RSA private exponent."""
    x = pow(u, key.private_exponent, key.modulus)
    y = (v - shear(x, key.modulus, a, b)) % key.modulus
    return x, y


def reduction_sample(key: RSAKey, challenge: int, random_second: int) -> tuple[int, int]:
    """Form a triangular challenge without knowing the RSA preimage.

    For uniform input ``y``, the sheared second coordinate is uniform even
    conditional on ``x``.  Thus an RSA image paired with a fresh uniform
    residue has exactly the required distribution.
    """
    if not (0 <= challenge < key.modulus and 0 <= random_second < key.modulus):
        raise ValueError("challenge coordinates must lie in Z_N")
    return challenge, random_second
