def leibniz_pi(n_terms):
    if n_terms <= 0:
        return 0.0
    total = 0.0
    for i in range(n_terms):
        term = ((-1)**i) / (2 * i + 1)
        total += term
    return total * 4.0
