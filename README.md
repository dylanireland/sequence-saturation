# The saturation function of every forbidden sequence is bounded or linear

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07353](https://hexagonmath.org/2612.07353).

Write a row of numbers that avoids a forbidden pattern, and stop when no further number can be put in
anywhere. How short can such a full row be? In 2024 Anand, J. Geneson, S. Kaustav and S.-F. Tsai conjectured
that there are only two possibilities [1]: either some fixed length is always enough, or the least length
grows in proportion to how many different numbers may be used. The paper in this repository,
[paper.tex](paper.tex), proves this for every pattern. The proof takes about one page.

## The question

The numbers 1 to n may be used. A row contains the pattern abab if two different numbers x and y occur in it
in the order x, y, x, y, with anything in between. So 1 3 2 1 3 contains abab, and 1 2 3 2 1 does not. Other
patterns work in the same way.

There is a second rule. If the pattern has r different letters, then any r neighbors in the row have to be
different. For abab this means that no number stands next to itself. Without such a rule one could repeat a
number as often as one likes.

A row is full (the papers say saturated) if it obeys both rules, but every additional number from 1 to n, at
any place, breaks one of them. Two examples:

- For the pattern abab and n = 3 the row 1 2 3 2 1 is full. For this pattern every full row has exactly
  2n - 1 numbers [1].
- For the pattern abc the row 1 2 is full for every n from 2 on. A third number is either new, and then the
  pattern is there, or it breaks the second rule.

So the least length of a full row can grow in proportion to n, as for abab, or stay bounded, as for abc. The
theorem says that nothing else happens. If the pattern has length m and r different letters, there is always a
full row with at most C n numbers, where C = (2rm + r^4)^(r+2). This C is far too large, but it does not
depend on n. In the examples here 6n numbers are always enough.

## The idea

Begin with a row that is as rich as possible: write down the numbers 1 to n in increasing or decreasing
order, several times, as often as this can be done without creating the pattern. (The later lists leave out a
few of the smallest and largest numbers because of the second rule.) Then add numbers, in any order, until
the row is full. For abab and n = 9 this can look like this:

    start:  1 2 3 4 5 6 7 8 9 7 6 5 4 3
    full:   3 2 1 2 3 4 5 6 7 9 8 9 7 6 5 4 3

The point is that not much can be added. If too much came into one part of the row, that part would contain
many of the numbers twice, first all of them in some order and then all of them again in some order. By a
theorem of Erdős and Szekeres [5] a few of them would form two lists, one after the other, each of them
increasing or decreasing. That is one list more than there can be without the pattern.

## Check it

    python3 verify.py

This needs Python 3.8 or later, no other packages and less than a minute. The last line has to be CONFIRMED.
The functions `contains`, `sparse`, `allowed` and `saturated` at the beginning of the program are the rules
above and nothing else. For every pattern of length up to 5 the program builds full rows in the way just
described, and tests them by trying every additional number at every place. Then it tests the longer rows in
[examples.json](examples.json). To test a row of your own:

    python3 -c "from verify import *; print(saturated(bytes([1, 2, 3, 2, 1]), 'abab', 3))"

The second program shares no code with the first one and also takes less than a minute:

    python3 second_check.py

It works in another way, compares its numbers with results from the literature, and follows the steps of the
proof on longer rows. Both programs run on GitHub after every change. They cover only examples and small
cases. That the theorem holds for every pattern and every n rests on the proof, which does not use them.

## Earlier work

- The question, the conjecture and one half of the answer are from [1]: for every pattern the least length is
  bounded, or it is at least n for every n. That paper also settles all patterns with two different letters
  and some others.
- S. Kanungo [2] settled more patterns and stated the missing half as a conjecture of its own.
- The number of lists at the beginning is one less than the formation width of the pattern, a notion of
  J. Geneson, R. Prasad and J. Tidor [3]. To cut the row into pieces and to use the theorem of Erdős and
  Szekeres twice is an argument of M. Klazar [4].
- To begin with something rich is a known idea. L. Kászonyi and Zs. Tuza [6] used it for graphs, and
  R. Fulek and B. Keszegh [7] for tables of zeros and ones.

How the work was made is stated in the Acknowledgments of the paper.

## What stays open

For which patterns is the least length bounded? It is bounded if no letter of the pattern is repeated. The
author knows no other example. The constant C can certainly be improved.

## References

1. Anand, J. Geneson, S. Kaustav and S.-F. Tsai, [Sequence saturation](https://arxiv.org/abs/2405.06202v2),
   *Discrete Applied Mathematics* 360 (2025), 382-393. Conjecture 5.1 and Lemma 3.9.
2. S. Kanungo, [Upper bounds for sequence saturation](https://arxiv.org/abs/2512.17683v1), preprint,
   19 December 2025. Conjecture 1 and Theorem 1.
3. J. Geneson, R. Prasad and J. Tidor, [Bounding sequence extremal functions with
   formations](https://arxiv.org/abs/1308.3810v3), *Electronic Journal of Combinatorics* 21 (2014), no. 3, P3.24.
4. M. Klazar, [Generalized Davenport-Schinzel sequences: results, problems, and
   applications](https://kam.mff.cuni.cz/~klazar/DSsurv1.pdf), *Integers* 2 (2002), A11. Example 5.
5. P. Erdős and G. Szekeres, [A combinatorial problem in
   geometry](http://www.numdam.org/item/CM_1935__2__463_0/), *Compositio Mathematica* 2 (1935), 463-470.
6. L. Kászonyi and Zs. Tuza, [Saturated graphs with minimal number of
   edges](https://doi.org/10.1002/jgt.3190100209), *Journal of Graph Theory* 10 (1986), 203-210.
7. R. Fulek and B. Keszegh, [Saturation problems about forbidden 0-1
   submatrices](https://arxiv.org/abs/2010.08256v2), *SIAM Journal on Discrete Mathematics* 35 (2021), 1964-1977.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper, text and data: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
