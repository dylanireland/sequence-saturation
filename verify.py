#!/usr/bin/env python3
"""Checks the construction in the paper

    The saturation function of every forbidden sequence is bounded or linear

on small cases. Run it with  python3 verify.py  (Python 3.8 or later, no other packages, less than a minute). The file
examples.json has to be in the same folder. The last line is CONFIRMED, or the program stops with an error.

The definitions. u is a sequence with r different letters. A sequence s contains u if some of its letters, read from
left to right, turn into u when they are renamed one to one. s is r-sparse if any r consecutive letters are different.
s is u-saturated over the letters 1, ..., n if it is r-sparse and does not contain u, but every insertion of one of
these letters, at any place and also at the two ends, gives a sequence that is not r-sparse or contains u. The functions
contains, sparse, allowed and saturated are these definitions and nothing else.

The claim. There is a number C that depends only on u, so that for every n there is a u-saturated sequence with at most
C*n letters. The paper writes down a sequence s0, made of increasing and decreasing lists, and proves that every
sequence that arises from s0 by insertions is short, as long as it is r-sparse and does not contain u.

What is tested, for every u of length at most 5 (sequences that differ only by the names of the letters count once):
- the greatest length t of a good word over I and D (Section 2.1), and that it does not matter which letters are listed;
- for every good word of length t (up to exchanging I and D) and two values of n: s0 is r-sparse and does not contain u,
  letters are inserted into s0 as long as this is possible, and the result is u-saturated by the definition;
- the step on which the proof rests: no part of the result contains two monotone lists of the same r letters, one after
  the other, because together with the other lists they would give a copy of u.
Then longer sequences are read from examples.json and tested by the definition.
"""
import itertools
import json
import os
import random
import time

START = time.time()


def say(text):
    print('[%4.1f s] %s' % (time.time() - START, text), flush=True)


def need(condition, claim):
    if not condition:
        raise SystemExit('ERROR: not true: ' + claim)


# ------------------------------------------------------------------ the definitions
# A sequence of the letters 1, ..., n is a bytes object, and s.find(x, p) is the first place from p on where s has the
# letter x, or -1. A forbidden sequence u is a string like 'abab'.

def contains(s, u):
    letters = set(s)

    def search(i, place, name):
        # The first i letters of u have been found before this place of s, and name says which letter of s stands for
        # which letter of u. It is always enough to take the first place where the next letter occurs. A letter that is
        # new in u has to be a letter x that is not used yet and that occurs often enough in the rest of s.
        if i == len(u):
            return True
        if u[i] in name:
            q = s.find(name[u[i]], place)
            return q >= 0 and search(i + 1, q + 1, name)
        return any(s.count(x, place) >= u.count(u[i]) and search(i + 1, s.find(x, place) + 1, {**name, u[i]: x})
                   for x in letters.difference(name.values()))
    return search(0, 0, {})


def sparse(s, r):
    return all(s[i] != s[j] for i in range(len(s)) for j in range(i + 1, min(i + r, len(s))))


def allowed(s, u):
    return sparse(s, len(set(u))) and not contains(s, u)


def insert(s, place, x):
    return s[:place] + bytes([x]) + s[place:]


def saturated(s, u, n):
    return allowed(s, u) and not any(
        allowed(insert(s, place, x), u) for place in range(len(s) + 1) for x in range(1, n + 1))


# ------------------------------------------------------------------ good words and the sequence s0

def patterns(m):
    """All sequences of length m up to renaming: the letters occur for the first time in the order a, b, c, ..."""
    if m == 0:
        return ['']
    return [u + x for u in patterns(m - 1) for x in 'abcdefgh'[:len(set(u)) + 1]]


def lists(T, X):
    """T(X): for every I in the word T the numbers of X in increasing order, for every D in decreasing order."""
    return b''.join(bytes(sorted(X, reverse=(d == 'D'))) for d in T)


def longest_good_words(u):
    """The greatest length t of a good word, and all good words of this length. The beginning of a good word is good."""
    r = len(set(u))
    t, words = 0, ['']
    while True:
        longer = []
        for T in (T + d for T in words for d in 'ID'):
            answers = [contains(lists(T, X), u) for X in (range(1, r + 1), range(1, r + 3), range(7, 7 + 3 * r, 3))]
            need(len(set(answers)) == 1, 'T(X) contains u for all sets X with r or more numbers or for none, %s %s' % (u, T))
            if not answers[0]:
                longer.append(T)
        if not longer:
            return t, words
        t, words = t + 1, longer


def s_zero(T, n, r):
    """The start s0, and for each of its letters the number of the list that it belongs to."""
    s, owner = b'', []
    for i, d in enumerate(T):
        X = range(i * r + 1, n - i * r + 1)
        s += lists(d, X)
        owner += [i] * len(X)
    return s, owner


def complete(s, owner, u, n, rng):
    """Insert letters until no insertion is possible. Letters that were inserted have the owner None."""
    r, owner, changed = len(set(u)), list(owner), True
    while changed:
        changed = False
        for place in range(len(s), -1, -1):
            for x in rng.sample(range(1, n + 1), n) if rng else range(1, n + 1):
                if x not in s[max(0, place - r + 1):place + r - 1] and allowed(insert(s, place, x), u):
                    s, changed = insert(s, place, x), True
                    owner.insert(place, None)
    return s, owner


def parts(s, owner, t):
    """Cut s behind the last letter of each of the first t-1 lists."""
    cuts = [0] + [1 + max(k for k in range(len(s)) if owner[k] == i) for i in range(t - 1)] + [len(s)]
    return [s[a:b] for a, b in zip(cuts, cuts[1:])]


def two_lists(J, X, r):
    """r numbers of X so that J contains two monotone lists of them, one after the other, or None."""
    def end_of_list(Z, place):
        ends = []
        for order in (Z, Z[::-1]):
            q = place
            for x in order:
                q = J.find(x, q) + 1
                if q == 0:
                    break
            else:
                ends.append(q)
        return min(ends) if ends else None
    for Z in itertools.combinations(X, r):
        q = end_of_list(Z, 0)
        if q is not None and end_of_list(Z, q) is not None:
            return Z
    return None


# ------------------------------------------------------------------ the numbers in the theorem

def constant(m, r):
    """The number C of the theorem."""
    return (2 * r * m + r ** 4) ** (r + 2)


def longest(k, m, r):
    """The bound of Lemma 2.1 for the length of an r-sparse sequence over k letters that does not contain u."""
    return r * m * k ** r


def check_constant():
    """C is large enough for the case t = 0, for small n (bound Ex(R,u)) and for large n (bound t*(n+1)*Ex(R,u))."""
    for m in range(1, 13):
        for r in range(1, m + 1):
            need(r - 1 <= constant(m, r), 'the case t = 0')
            for t in range(1, m):
                R = 2 * (t - 1) * r + (r - 1) ** 4 + 1
                need((2 * t - 1) * r <= R <= 2 * r * m + r ** 4, 'the size of R')
                need(longest(R, m, r) <= constant(m, r), 'the bound for small n')
                need(all(t * (n + 1) * longest(R, m, r) <= constant(m, r) * n for n in (1, 2, 3, 10, 1000)),
                     'the bound for large n')
    say('the constant C = (2*r*m + r^4)^(r+2) is large enough for all m <= 12')


# ------------------------------------------------------------------ the tests

def check_all(m):
    sequences = greatest = 0
    different = patterns(m)
    for u in different:
        r = len(set(u))
        t, words = longest_good_words(u)
        need(t <= m - 1, 'every word of length m is bad, ' + u)
        need((t == 0) == (r == m), 't = 0 exactly if all letters of u are different, ' + u)
        need(sorted(words) == sorted(T.translate({73: 68, 68: 73}) for T in words), 'I and D play the same role, ' + u)
        for T in words:
            if t == 0 or T[0] == 'D':     # the word with I and D exchanged gives the same with the letters n, ..., 1
                continue
            for n, rng in (((2 * t - 1) * r, None), ((2 * t - 1) * r + 2, random.Random(u + T))):
                s0, owner = s_zero(T, n, r)
                need(allowed(s0, u), 's0 is r-sparse and does not contain u, %s %s %d' % (u, T, n))
                s, owner = complete(s0, owner, u, n, rng)
                need(bytes(x for x, i in zip(s, owner) if i is not None) == s0, 's0 is a subsequence of s')
                need(saturated(s, u, n), 'the result is u-saturated, %s %s %d' % (u, T, n))
                need(len(s) <= constant(m, r) * n, 'the bound of the theorem, %s %s %d' % (u, T, n))
                last = range((t - 1) * r + 1, n - (t - 1) * r + 1)
                for J in parts(s, owner, t):
                    need(two_lists(J, last, r) is None, 'no two lists in one part, %s %s %d' % (u, T, n))
                sequences += 1
                greatest = max(greatest, len(s))
    say('length %d: %d sequences u, %d saturated sequences built and tested, the longest has %d letters'
        % (m, len(different), sequences, greatest))


def check_examples():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'examples.json')
    with open(path, encoding='utf-8') as file:
        examples = json.load(file)
    need(len(examples) >= 10, 'examples.json has at least ten sequences')
    print('         saturated sequences from examples.json: u, word T, n, length, length / n')
    for e in examples:
        u, T, n, s = e['u'], e['T'], e['n'], bytes(e['s'])
        r = len(set(u))
        t, words = longest_good_words(u)
        need(T in words and n >= (2 * t - 1) * r, 'T is a longest good word, ' + u)
        rest = iter(s)
        need(all(x in rest for x in s_zero(T, n, r)[0]), 's0 is a subsequence of s, %s %d' % (u, n))
        need(max(s) <= n and saturated(s, u, n), 'the sequence is u-saturated, %s %d' % (u, n))
        say('%-8s %-5s n = %2d   %4d   %.2f' % (u, T, n, len(s), len(s) / n))


if __name__ == '__main__':
    need(contains(b'\1\2\1\3\2', 'abab') and not contains(b'\1\2\3\2\1', 'abab'), 'a test of the function contains')
    need(saturated(b'\1\2\3\2\1', 'abab', 3) and not saturated(b'\1\2\3\1', 'abab', 3), 'a test of the function saturated')
    check_constant()
    for length in range(1, 6):
        check_all(length)
    check_examples()
    print('CONFIRMED')
