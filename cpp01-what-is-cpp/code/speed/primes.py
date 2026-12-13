count = 0
for n in range(2, 2_000_000):
    prime = True
    d = 2
    while d * d <= n:
        if n % d == 0:
            prime = False
            break
        d += 1
    if prime:
        count += 1
print(f"{count} primes below 2,000,000")
