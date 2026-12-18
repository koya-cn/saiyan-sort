# Saiyan Sort

**English** | [日本語](README.ja.md)

> The array is sorted. The original power levels (your data) are gone.

![Saiyan Sort demo: elements that fall behind their rival get a Zenkai boost until the array is sorted](assets/saiyan-sort-demo.gif)

Saiyan Sort is a **joke sorting algorithm** in the tradition of [Stalin Sort](https://github.com/gustavo-depaula/stalin-sort).

Stalin Sort deletes every element that is out of order. Saiyan Sort deletes nothing and swaps nothing.
An element that falls behind the one before it is *nearly dead*, and like a Saiyan it comes back
stronger (a **Zenkai boost**) until it beats its rival.

The result is always sorted. It is just not your data anymore.

## How it works

Scan the list from left to right. When an element is smaller than the previous output value (its *rival*),
replace it with:

```
max(rival + 1, floor(rival * multiplier))      # multiplier defaults to 1.5
```

Elements that are not nearly dead keep their original value. Equal values are not nearly dead.

| Input | Output | What happens |
|---|---|---|
| `[100, 5, 200, 1]` | `[100, 150, 200, 300]` | `200` is already stronger than `150`, so it stays |
| `[100, 5, 20, 1]` | `[100, 150, 225, 337]` | Zenkai chain: each survivor has to beat a freshly boosted rival |
| `[2, 2]` | `[2, 2]` | A tie is not a near-death experience |
| `[-2, -3, -4, -5]` | `[-2, -1, 0, 1]` | For negative rivals, the `rival + 1` floor does the work |

## Usage

Copy [`saiyan_sort.py`](saiyan_sort.py) into your project. It has no dependencies (Python 3.9+).

```python
from saiyan_sort import saiyan_sort

out, logs = saiyan_sort([100, 5, 20, 1])
print(out)
# [100, 150, 225, 337]

for log in logs:
    print(log)
# ZenkaiLog(index=1, before=5, rival=100, after=150)
# ZenkaiLog(index=2, before=20, rival=150, after=225)
# ZenkaiLog(index=3, before=1, rival=225, after=337)
```

### Scouter limit

Pass `cap` to set the scouter's limit. If a boosted power level goes over it, the scouter explodes.

```python
saiyan_sort([10, 1], cap=8)
# ScouterOverflowError: It's over 8! (index 1 reached a power level of 15)
```

A boosted value equal to `cap` is allowed. Values that were already in the input are never measured:
the scouter only reacts to a sudden power surge.

## API

```python
saiyan_sort(arr, multiplier=Fraction(3, 2), cap=None) -> tuple[list[int], list[ZenkaiLog]]
```

| Parameter | Accepts | Errors |
|---|---|---|
| `arr` | a `list` of `int` (negative numbers and zero are fine) | `TypeError` for anything else, including `bool` and `float` |
| `multiplier` | anything `Fraction()` accepts: `1.5`, `"3/2"`, `Fraction(3, 2)`, `2` | `TypeError` if not a finite number, `ValueError` if `<= 1` (that is not a Zenkai boost) |
| `cap` | an `int`, or `None` for no limit | `TypeError` for anything else, `ScouterOverflowError` (a `ValueError`) when exceeded |

- The input list is never modified, even when an error is raised.
- Arithmetic is exact (`Fraction` and integer floor division), so huge power levels never lose precision.
- Each `ZenkaiLog(index, before, rival, after)` records one boost, in scan order.

## Guarantees

On success:

- `len(out) == len(arr)`
- `out` is non-decreasing
- Elements that were not boosted keep their original value; boosted elements are strictly greater than before
- An already sorted input comes back unchanged, with no logs

Not guaranteed: that `out` contains your original values. That is the joke.

## Complexity

- Time: `n - 1` comparisons and at most `n - 1` boosts, so O(n) arithmetic operations.
  Consecutive near-death experiences make the numbers grow, so big-integer arithmetic gets slower.
- Space: O(n) for the output list and the logs.

Values grow exponentially in the number of *consecutive* boosts. An already sorted list does not grow at all.
A strictly decreasing list does:

```python
saiyan_sort([10, 9, 8, 7, 6, 5, 4, 3, 2, 1])[0]
# [10, 15, 22, 33, 49, 73, 109, 163, 244, 366]
```

## Do not use this in production

This is not a sorting algorithm. It is a data tampering device that happens to produce sorted output.

## Running the tests

```bash
python -m pytest
```

## Regenerating the demo GIF

The GIF above is drawn from the real `saiyan_sort` output. To rebuild it (optionally with your own values):

```bash
pip install pillow
python scripts/make_demo_gif.py                 # default: 20 5 40 80 10 200 150 400
python scripts/make_demo_gif.py 9 1 8 2 7 3
```

## Disclaimer

This is an unofficial fan joke inspired by the Saiyans of *Dragon Ball*.
It is not affiliated with or endorsed by the rights holders of *Dragon Ball*.

## License

[MIT](LICENSE)
