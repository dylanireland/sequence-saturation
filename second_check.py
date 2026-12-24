#!/usr/bin/env python3
"""Second check of the paper

    The saturation function of every forbidden sequence is bounded or linear

Run it with  python3 second_check.py  (Python 3.8 or later, no other packages, less than a minute). It shares no code with
verify.py and works in another way: for every gap of a sequence it keeps the set of letters that would complete a copy of a
forbidden sequence there. The last line is CONFIRMED, or the program stops with an error.

Part 1. For short u and small n all r-sparse sequences without u are listed. This gives the exact values of Sat(n,u) and
        Ex(n,u). They are compared with theorems of Anand, Geneson, Kaustav and Tsai and with Lemma 2.1.
Part 2. The greatest length t of a good word is compared with values of the formation width fw(u) = t + 1 that Geneson,
        Prasad and Tidor proved.
Part 3. The argument in the proof of Proposition 2.2 is carried out on random lists P and Q of R letters: the theorem of
        Erdos and Szekeres is used twice, and the r letters that it gives lead to a copy of u.
Part 4. The start s0 is completed for 12 sequences u of length up to 8 and n up to 48. The result is saturated, its parts
        are cut into blocks, and every block has a letter that does not come back.
Part 5. The same for families of forbidden sequences (Remark 3.3), also with a member that has more than r letters.
"""
import random
import time
from bisect import bisect_left
from itertools import combinations, permutations, product
from math import factorial

BEGIN = time.time()


def check(ok, what):
    if not ok:
        raise SystemExit('ERROR: ' + what)


def report(text):
    print('%5.1f s  %s' % (time.time() - BEGIN, text), flush=True)


def numbers(u):
    """The sequence u with the letters 0, 1, 2, ... in the order of their first occurrences."""
    seen = sorted(set(u), key=u.index)
    return [seen.index(x) for x in u]


def choose(n, k):
    return 0 if k > n else factorial(n) // factorial(k) // factorial(n - k)


# ------------------------------------------------------------------ sequences with a table of closed letters

class Sequence:
    """A sequence over 1, ..., n. closed[g] is the set of all letters that give a copy of a member of the family when they
    are inserted into gap g, the place before the letter number g (counted from 0). A set never loses a letter, because
    copies do not disappear when the sequence grows."""

    def __init__(self, family, r, n, letters, owner=None):
        self.family, self.r, self.n = [numbers(u) for u in family], r, n
        self.s, self.owner = list(letters), list(owner or [None] * len(letters))
        self.closed = [set() for _ in range(len(self.s) + 1)]
        self.forbidden = False
        self.look(None)

    def look(self, x):
        """Go through all ways to name the letters of a member u, or only through those that use the letter x."""
        where = [[] for _ in range(self.n + 1)]
        for p, y in enumerate(self.s):
            where[y].append(p)
        others = [y for y in range(1, self.n + 1) if y != x]
        for u in self.family:
            k, m = max(u) + 1, len(u)
            if x is None:
                names = permutations(others, k)
            else:
                names = (f[:j] + (x,) + f[j:] for f in permutations(others, k - 1) for j in range(k))
            for f in names:
                rows = [where[f[a]] for a in u]
                left = [0]                      # left[i]: the first gap behind the first i letters of u
                for row in rows:
                    q = bisect_left(row, left[-1])
                    if q == len(row):
                        break
                    left.append(row[q] + 1)
                if len(left) > m:
                    self.forbidden = True
                    return
                right = [len(self.s)]           # right[j]: the last gap before the last j letters of u
                for row in reversed(rows):
                    q = bisect_left(row, right[-1])
                    if q == 0:
                        break
                    right.append(row[q - 1])
                for i in range(max(0, m - len(right)), len(left)):
                    for g in range(left[i], right[m - 1 - i] + 1):
                        self.closed[g].add(f[u[i]])

    def free(self, g):
        """The letters that can be inserted into gap g."""
        near = set(self.s[max(0, g - self.r + 1):g + self.r - 1])
        return [x for x in range(1, self.n + 1) if x not in near and x not in self.closed[g]]

    def insert(self, g, x):
        self.s.insert(g, x)
        self.owner.insert(g, None)
        self.closed.insert(g, set(self.closed[g]))
        self.look(x)

    def complete(self, rng=None):
        """Insert letters as long as possible: the leftmost place and the smallest letter first, or at random."""
        while True:
            choices = [(g, x) for g in range(len(self.s) + 1) for x in self.free(g)]
            if not choices:
                return
            self.insert(*(rng.choice(choices) if rng else choices[0]))

    def is_sparse(self):
        last = {}
        for p, x in enumerate(self.s):
            if p - last.get(x, -self.r) < self.r:
                return False
            last[x] = p
        return True

    def is_saturated(self):
        """Nothing is taken over from the table that was used for the completion."""
        new = Sequence(self.family, self.r, self.n, self.s)
        return new.is_sparse() and not new.forbidden and not any(new.free(g) for g in range(len(self.s) + 1))


def has_copy(s, u):
    """Does the sequence s contain u? Every way to name the letters of u is tried."""
    u = numbers(u)
    for f in permutations(sorted(set(s)), max(u) + 1):
        i = 0
        for x in s:
            if x == f[u[i]]:
                i += 1
                if i == len(u):
                    return True
    return False


# ------------------------------------------------------------------ good words

def monotone(T, X):
    X = sorted(X)
    return [x for d in T for x in (X if d == 'I' else X[::-1])]


def good_words(family, size):
    """The greatest length t of a word T such that T([size]) contains no member of the family, and all these words."""
    words, t = [''], 0
    while True:
        more = [T + d for T in words for d in 'ID'
                if not any(has_copy(monotone(T + d, range(1, size + 1)), u) for u in family)]
        if not more:
            return t, words
        words, t = more, t + 1


def start(T, n, r):
    rows = [monotone(d, range(i * r + 1, n - i * r + 1)) for i, d in enumerate(T)]
    return [x for row in rows for x in row], [i for i, row in enumerate(rows) for x in row]


# ------------------------------------------------------------------ part 1

def renamed_classes(m):
    rows = [[0]]
    for _ in range(m - 1):
        rows = [row + [x] for row in rows for x in range(max(row) + 2)]
    return [''.join('abcdefgh'[x] for x in row) for row in rows]


def small_values():
    shown, count = [], 0
    for m in range(1, 6):
        for u in renamed_classes(m):
            r = len(set(u))
            for n in range(1, 4 + (r > 2)):
                level, lengths, longest = [[]], [], 0
                while level:                         # all r-sparse sequences without u, one for each renaming
                    longest = len(level[0])
                    for s in level:
                        if Sequence([u], r, n, s).is_saturated():
                            lengths.append(len(s))
                            if len(set(s)) < n:      # the proof of Corollary 1.3
                                check(Sequence([u], r, n + 1, s).is_saturated(), 'saturated over n + 1 letters, ' + u)
                    level = [s + [x] for s in level for x in range(1, min(n, max(s, default=0) + 1) + 1)
                             if x not in s[max(0, len(s) - r + 1):] and not has_copy(s + [x], u)]
                sat = min(lengths)
                name = '%s, n = %d' % (u, n)
                count += 1
                check(longest <= r * (m - 1) * choose(n, r) + r - 1, 'the bound in the proof of Lemma 2.1, ' + name)
                if r == m:
                    check(sat == min(n, r - 1), 'different letters, ' + name)
                elif r == m - 1 and u[0] == u[-1]:
                    check(sat == n, 'the sequence a_1 ... a_k a_1, ' + name)
                if u == 'abab':
                    check(set(lengths) == {2 * n - 1}, 'abab, ' + name)
                if r == 1:
                    check(set(lengths) == {(m - 1) * n}, 'one letter, ' + name)
                if r == 2:
                    check(sat <= 2 * m * n, 'two letters, ' + name)
                if u.count(u[0]) > 1 or u.count(u[-1]) > 1:
                    check(sat >= n, 'the first or the last letter occurs again, ' + name)
                if n == 3 and r < m == 4:
                    shown.append('%s %d %d' % (u, sat, longest))
    report('part 1: %d exact values for all u of length at most 5. For n = 3, u with Sat(3,u) and Ex(3,u):' % count)
    for i in range(0, len(shown), 7):
        print('         ' + '   '.join(shown[i:i + 7]))


# ------------------------------------------------------------------ part 2

def formation_width():
    def t(u):
        return good_words([u], len(set(u)))[0]
    two = others = 0
    for m in range(1, 8):
        for u in renamed_classes(m):
            r = len(set(u))
            if r == 2:
                check(t(u) + 1 == m - 1, 'two letters: the width is m - 1, ' + u)
                two += 1
            elif m < 7:
                check(t(u) + 1 <= m - r + 1, 'the width is at most m - r + 1, ' + u)
                others += 1
    known = [('abc' + 'acb' * k, 2 * k + 1) for k in (1, 2, 3)]
    known += [('abcd'[:k] * e, 2 * e - 1) for k, e in ((2, 4), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3))]
    known += [(u, 4) for u in ('abcacbc', 'abcadcbd', 'abcacba', 'abcdacbda', 'abcdacdba')]
    for u, width in known:
        check(t(u) + 1 == width, 'the known width of ' + u)
    report('part 2: t + 1 is the known width for %d sequences, and at most m - r + 1 for %d others'
           % (two + len(known), others))


# ------------------------------------------------------------------ part 3

def monotone_part(row, size):
    """A monotone subsequence with so many numbers, by the usual proof of the theorem of Erdos and Szekeres."""
    for sign in (1, -1):
        best = []
        for x in row:
            before = max((b for b in best if sign * b[-1] < sign * x), key=len, default=[])
            best.append(before + [x])
            if len(best[-1]) == size:
                return best[-1]
    return None


def is_subsequence(a, b):
    rest = iter(b)
    return all(x in rest for x in a)


def the_argument():
    rng, count = random.Random(1), 0
    for u in ('aaa', 'aab', 'abab', 'abba', 'ababa', 'ababab', 'abca', 'abcabc', 'abcacb', 'ababac', 'abcacbc', 'abcacba',
              'abbacac', 'abcdabcd'):
        r = len(set(u))
        t, words = good_words([u], r)
        R = 2 * (t - 1) * r + (r - 1) ** 4 + 1
        n = R + 3
        for T in words:
            for i in range(t):
                for _ in range(3):
                    P = rng.sample(range(1, n + 1), R)
                    Q = rng.sample(P, R)
                    rows = [monotone(d, range(j * r + 1, n - j * r + 1)) for j, d in enumerate(T)]
                    s = [x for row in rows[:i] for x in row] + P + Q + [x for row in rows[i + 1:] for x in row]
                    P1 = [x for x in P if (t - 1) * r < x <= n - (t - 1) * r]
                    check(len(P1) >= (r - 1) ** 4 + 1, 'enough letters are left')
                    Y = monotone_part(P1, (r - 1) ** 2 + 1)
                    check(Y is not None, 'the theorem of Erdos and Szekeres for P')
                    Z = monotone_part([x for x in Q if x in Y], r)
                    check(Z is not None, 'the theorem of Erdos and Szekeres for Q')
                    two = ''.join('I' if a == sorted(a) else 'D' for a in ([x for x in P if x in Z], [x for x in Q if x in Z]))
                    W = T[:i] + two + T[i + 1:]
                    check(is_subsequence(monotone(W, Z), s), 'the lists of Z are a subsequence')
                    check(has_copy(monotone(W, Z), u), 'they contain u')
                    count += 1
    report('part 3: the argument with the lists P and Q, %d times' % count)


# ------------------------------------------------------------------ parts 4 and 5

def two_lists(J, X, k):
    """Does J contain two monotone lists of the same k numbers of X, one after the other?"""
    where = {x: [p for p, y in enumerate(J) if y == x] for x in X}

    def after(Z, p):
        for x in Z:
            q = bisect_left(where[x], p)
            if q == len(where[x]):
                return len(J) + 1
            p = where[x][q] + 1
        return p
    for Z in combinations(sorted(x for x in X if len(where[x]) > 1), k):
        p = min(after(Z, 0), after(Z[::-1], 0))
        if min(after(Z, p), after(Z[::-1], p)) <= len(J):
            return True
    return False


def steps(a, t, k):
    """The steps of the proof of Proposition 2.2 for a finished sequence. k letters are enough for a copy. Returns the number
    of blocks."""
    n, r, s = a.n, a.r, a.s
    R = 2 * (t - 1) * r + (k - 1) ** 4 + 1
    cuts = [0] + [max(p for p, i in enumerate(a.owner) if i == j) + 1 for j in range(t - 1)] + [len(s)]
    total = 0
    for j in range(t):
        J = s[cuts[j]:cuts[j + 1]]
        check(is_subsequence([x for x, i in zip(s, a.owner) if i == j], J), 'the list number %d is in its part' % j)
        check(not two_lists(J, range((t - 1) * r + 1, n - (t - 1) * r + 1), k), 'no two lists in one part')
        final = {x: p for p, x in enumerate(J)}
        block, blocks, lost = set(), 0, set()
        for p, x in enumerate(J):
            block.add(x)
            if len(block) == R:
                gone = {y for y in block if final[y] <= p}
                check(gone and not gone & lost, 'every block has a letter that does not come back')
                lost |= gone
                block, blocks = set(), blocks + 1
        check(blocks <= n, 'at most n blocks')
        total += blocks
    return total


def run(family, r, k, T, n, rng):
    letters, owner = start(T, n, r)
    a = Sequence(family, r, n, letters, owner)
    check(a.is_sparse() and not a.forbidden, 's0 is r-sparse and avoids the family %r' % (family,))
    a.complete(rng)
    check(a.is_saturated(), 'the completed sequence is saturated %r' % (family,))
    check([x for x, i in zip(a.s, a.owner) if i is not None] == letters, 's0 is a subsequence')
    return a, len(letters), steps(a, len(T), k)


def longer_sequences():
    report('part 4:  u         T       n   letters of s0, of s, of s divided by n, blocks')
    for u, sizes in (('aaab', (24, 48)), ('abab', (24, 48)), ('abba', (24, 48)), ('ababa', (24, 48)), ('ababab', (24, 48)),
                     ('abcabc', (24, 48)), ('abcacb', (24, 48)), ('ababac', (24, 48)), ('abcacbc', (24, 48)),
                     ('abcacba', (24, 48)), ('abbacac', (24, 48)), ('abcdabcd', (12, 16))):
        r = len(set(u))
        t, words = good_words([u], r)
        for n, rng in [(sizes[0], random.Random(u))] + [(n, None) for n in sizes]:
            T = words[-1] if rng else words[0]
            a, before, blocks = run([u], r, r, T, n, rng)
            print('                  %-8s  %-6s %3d   %4d %4d   %.2f  %2d%s'
                  % (u, T, n, before, len(a.s), len(a.s) / n, blocks, '   random order' if rng else ''))


def families():
    for family, r in ((['abab', 'abba'], 2), (['aabb', 'abab'], 2), (['ababa', 'abbab'], 2), (['abcabc', 'abba'], 2),
                      (['abcacb', 'ababa'], 2), (['abcabc', 'abccba', 'aabbcc'], 3), (['abcd', 'aabb'], 2), (['abc', 'abab'], 2)):
        size = 1 + max(len(u) for u in family)
        t, words = good_words(family, size)
        check((t, words) == good_words(family, size + 1), 'a larger set gives the same good words')
        if t == 0:                                   # some member has different letters only, here k of them
            k = min(len(u) for u in family if len(set(u)) == len(u))
            for n in range(1, 5):
                a = Sequence(family, r, n, [])
                a.complete()
                check(len(set(a.s)) < k and a.is_saturated(), 'sequences without the family have fewer than k letters')
            report('part 5:  %s with r = %d: t = 0, bounded' % (' '.join(family), r))
            continue
        k = next(k for k in range(1, size + 1) if all(
            any(has_copy(monotone(W, range(1, k + 1)), u) for u in family) for W in product('ID', repeat=t + 1)))
        found = []
        for n in ((2 * t - 1) * r, (2 * t - 1) * r + 4, 18):
            a, before, blocks = run(family, r, k, words[0], n, random.Random(n))
            found.append('n = %d: %d letters' % (n, len(a.s)))
        report('part 5:  %s with r = %d: t = %d, k = %d, %s' % (' '.join(family), r, t, k, ', '.join(found)))


if __name__ == '__main__':
    small_values()
    formation_width()
    the_argument()
    longer_sequences()
    families()
    print('CONFIRMED')
