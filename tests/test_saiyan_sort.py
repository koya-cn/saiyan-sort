from fractions import Fraction

import pytest

from saiyan_sort import ScouterOverflowError, ZenkaiLog, saiyan_sort


def assert_guarantees(arr, out, logs):
    """Acceptance criteria from the spec, checked on every successful result."""
    assert len(out) == len(arr)
    assert all(out[i] >= out[i - 1] for i in range(1, len(out)))
    boosted = {log.index for log in logs}
    for i, (original, result) in enumerate(zip(arr, out)):
        if i in boosted:
            assert result > original
        else:
            assert result == original
    assert [log.index for log in logs] == sorted(boosted)


class TestExamples:
    def test_non_dying_power_is_kept(self):
        out, logs = saiyan_sort([100, 5, 200, 1])
        assert out == [100, 150, 200, 300]
        assert logs == [ZenkaiLog(1, 5, 100, 150), ZenkaiLog(3, 1, 200, 300)]

    def test_zenkai_chain(self):
        out, logs = saiyan_sort([100, 5, 20, 1])
        assert out == [100, 150, 225, 337]
        assert [log.after for log in logs] == [150, 225, 337]

    def test_equal_power_is_not_dying(self):
        assert saiyan_sort([2, 2]) == ([2, 2], [])

    def test_negative_values_use_plus_one_floor(self):
        out, _ = saiyan_sort([-2, -3, -4, -5])
        assert out == [-2, -1, 0, 1]

    def test_zero_rival(self):
        out, _ = saiyan_sort([0, -7])
        assert out == [0, 1]

    @pytest.mark.parametrize(
        "arr",
        [[100, 5, 200, 1], [100, 5, 20, 1], [5, 4, 3, 2, 1], [-2, -3, -4, -5], [1, 1, 0, 1], [7]],
    )
    def test_guarantees_hold(self, arr):
        out, logs = saiyan_sort(arr)
        assert_guarantees(arr, out, logs)


class TestNoZenkai:
    @pytest.mark.parametrize("arr", [[], [42], [1, 2, 3], [1, 1, 2], [-5, 0, 5]])
    def test_already_sorted_input_is_unchanged(self, arr):
        assert saiyan_sort(arr) == (arr, [])

    def test_input_is_not_mutated(self):
        arr = [100, 5, 200, 1]
        saiyan_sort(arr)
        assert arr == [100, 5, 200, 1]

    def test_returns_a_new_list(self):
        arr = [1, 2, 3]
        out, _ = saiyan_sort(arr)
        assert out is not arr


class TestMultiplier:
    @pytest.mark.parametrize("multiplier", [1.5, "3/2", Fraction(3, 2)])
    def test_equivalent_forms(self, multiplier):
        out, _ = saiyan_sort([100, 5, 20, 1], multiplier=multiplier)
        assert out == [100, 150, 225, 337]

    def test_integer_multiplier(self):
        out, _ = saiyan_sort([10, 1, 1], multiplier=2)
        assert out == [10, 20, 40]

    def test_boost_is_floored(self):
        # 5 * 1.5 = 7.5 is floored to 7 (ceiling would give 8, prev + 1 would give 6)
        out, _ = saiyan_sort([5, 0])
        assert out == [5, 7]

    def test_huge_values_stay_exact(self):
        big = 10 ** 30 + 1
        out, _ = saiyan_sort([big, 0])
        assert out[1] == big * 3 // 2

    @pytest.mark.parametrize("multiplier", [1, 0.5, 0, -2, Fraction(1, 1)])
    def test_not_a_zenkai(self, multiplier):
        with pytest.raises(ValueError):
            saiyan_sort([1, 0], multiplier=multiplier)

    @pytest.mark.parametrize("multiplier", [None, [1.5], "super saiyan", float("nan"), float("inf")])
    def test_invalid_multiplier_type(self, multiplier):
        with pytest.raises(TypeError):
            saiyan_sort([1, 0], multiplier=multiplier)


class TestScouter:
    def test_power_equal_to_cap_is_allowed(self):
        assert saiyan_sort([3, 0], cap=4) == ([3, 4], [ZenkaiLog(1, 0, 3, 4)])

    def test_scouter_explodes(self):
        with pytest.raises(ScouterOverflowError) as excinfo:
            saiyan_sort([10, 1], cap=8)
        err = excinfo.value
        assert (err.index, err.power, err.cap) == (1, 15, 8)
        assert isinstance(err, ValueError)

    def test_cap_ignores_original_values(self):
        # The scouter only reacts to a power surge, not to values already in the input.
        assert saiyan_sort([110, 120], cap=100) == ([110, 120], [])

    def test_explodes_on_first_overflow_in_chain(self):
        with pytest.raises(ScouterOverflowError) as excinfo:
            saiyan_sort([100, 5, 20, 1], cap=200)
        assert excinfo.value.index == 2

    def test_input_is_not_mutated_on_explosion(self):
        arr = [10, 1]
        with pytest.raises(ScouterOverflowError):
            saiyan_sort(arr, cap=8)
        assert arr == [10, 1]

    @pytest.mark.parametrize("cap", [8.0, "8", True])
    def test_invalid_cap_type(self, cap):
        with pytest.raises(TypeError):
            saiyan_sort([10, 1], cap=cap)


class TestInputValidation:
    @pytest.mark.parametrize(
        "arr",
        [(3, 1), "31", None, [1, 2.0], [1.5], [True, 0], [1, None], [float("nan")], [float("inf")]],
    )
    def test_rejects_non_int_lists(self, arr):
        with pytest.raises(TypeError):
            saiyan_sort(arr)

    def test_validation_runs_even_for_empty_input(self):
        with pytest.raises(ValueError):
            saiyan_sort([], multiplier=1)
        with pytest.raises(TypeError):
            saiyan_sort([], cap="9000")
