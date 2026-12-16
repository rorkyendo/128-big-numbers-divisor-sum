import os
from math import gcd, isqrt
ODD_SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
             61, 67, 71, 73, 79, 83, 89, 97)
BASES_LOW = (2, 3, 5, 7, 11)
BASES_HIGH = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_cache = {}
_sigma_cache = {}
def is_prime(n):
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES_LOW if n < 2152302898747 else BASES_HIGH:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True
def pollard(n):
    c = 3
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = r - k
                if step > 128:
                    step = 128
                for _ in range(step):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += step
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 2
def fermat(n, root):
    a = root
    for _ in range(16):
        a += 1
        b = isqrt(a * a - n)
        if b * b == a * a - n:
            return a - b
    return 0
def factor(m, out):
    hit = _cache.get(m)
    if hit is not None:
        for p, e in hit:
            out[p] = out.get(p, 0) + e
        return
    sub = {}
    rest = m
    e = (rest & -rest).bit_length() - 1
    if e:
        sub[2] = e
        rest >>= e
    for p in ODD_SMALL:
        if p * p > rest:
            break
        if rest % p == 0:
            e = 1
            rest //= p
            while rest % p == 0:
                e += 1
                rest //= p
            sub[p] = e
            if rest == 1:
                break
    if rest > 1:
        if rest < 9409:
            sub[rest] = sub.get(rest, 0) + 1
        else:
            root = isqrt(rest)
            if root * root == rest:
                inner = {}
                factor(root, inner)
                for p, e in inner.items():
                    sub[p] = sub.get(p, 0) + 2 * e
            elif is_prime(rest):
                sub[rest] = sub.get(rest, 0) + 1
            else:
                d = fermat(rest, root) or pollard(rest)
                factor(d, sub)
                factor(rest // d, sub)
    _cache[m] = tuple(sub.items())
    for p, e in sub.items():
        out[p] = out.get(p, 0) + e
def sigma(x):
    total = _sigma_cache.get(x)
    if total is None:
        factors = {}
        factor(x, factors)
        total = 1
        for p, e in factors.items():
            total *= p + 1 if e == 1 else (pow(p, e + 1) - 1) // (p - 1)
        _sigma_cache[x] = total
    return total
def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        tokens = f.read().split()
    answers = [str(sigma(int(tok))) for tok in tokens[1:]]
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())
if __name__ == "__main__":
    main()
