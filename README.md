# Bounty‑Board

*... existing content omitted for brevity ...*

## Wheel‑Primes Utility

The repository now includes a pure‑Python implementation of the **wheel‑primes**
algorithm (`wheel_primes.py`).  It can be used to generate prime numbers efficiently
without external dependencies.

```python
from wheel_primes import wheel_primes

for p in wheel_primes(100):
    print(p)
```

Run the module directly to see a simple benchmark:

```bash
python -m wheel_primes
```

The accompanying test suite (`tests/test_wheel_primes.py`) validates correctness
across edge cases and larger limits.
