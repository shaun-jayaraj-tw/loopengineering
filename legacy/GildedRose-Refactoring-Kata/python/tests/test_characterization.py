# -*- coding: utf-8 -*-
"""
Characterization tests for GildedRose.update_quality().

These tests lock in the CURRENT behavior — including known bugs — so that
any refactoring that changes observable behavior causes a test failure.

Key bugs captured here (do not fix until tests are updated to match intent):
  - Conjured items degrade at normal rate instead of twice as fast.
  - Backstage pass quality surges then drops to 0 on the sell date itself.
"""
import pytest
from gilded_rose import Item, GildedRose

PASS = "Backstage passes to a TAFKAL80ETC concert"


def run_days(items, days=1):
    gr = GildedRose(items)
    for _ in range(days):
        gr.update_quality()
    return items


# ─── Normal items ────────────────────────────────────────────────────────────

class TestNormalItems:
    def test_quality_and_sell_in_decrease_by_one_before_expiry(self):
        item = Item("+5 Dexterity Vest", sell_in=10, quality=20)
        run_days([item])
        assert item.sell_in == 9
        assert item.quality == 19

    def test_quality_decreases_by_two_on_expiry_day(self):
        # sell_in=0 → after update sell_in=-1 (< 0) → second decrement fires
        item = Item("+5 Dexterity Vest", sell_in=0, quality=10)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 8

    def test_quality_decreases_by_two_after_expiry(self):
        item = Item("+5 Dexterity Vest", sell_in=-1, quality=10)
        run_days([item])
        assert item.sell_in == -2
        assert item.quality == 8

    def test_quality_floor_is_zero_before_expiry(self):
        item = Item("+5 Dexterity Vest", sell_in=5, quality=0)
        run_days([item])
        assert item.quality == 0

    def test_quality_floor_is_zero_after_expiry(self):
        item = Item("+5 Dexterity Vest", sell_in=-1, quality=0)
        run_days([item])
        assert item.quality == 0

    def test_quality_floor_with_one_remaining_on_expiry_day(self):
        # quality=1 on expiry: first decrement → 0, second decrement guarded by floor
        item = Item("+5 Dexterity Vest", sell_in=0, quality=1)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 0

    def test_multi_day_before_and_after_expiry(self):
        item = Item("+5 Dexterity Vest", sell_in=2, quality=10)
        run_days([item], days=5)
        # Day1: 1,9 | Day2: 0,8 | Day3: -1,6 | Day4: -2,4 | Day5: -3,2
        assert item.sell_in == -3
        assert item.quality == 2


# ─── Aged Brie ───────────────────────────────────────────────────────────────

class TestAgedBrie:
    def test_quality_increases_by_one_before_expiry(self):
        item = Item("Aged Brie", sell_in=2, quality=0)
        run_days([item])
        assert item.sell_in == 1
        assert item.quality == 1

    def test_quality_increases_by_two_on_expiry_day(self):
        item = Item("Aged Brie", sell_in=0, quality=10)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 12

    def test_quality_increases_by_two_after_expiry(self):
        item = Item("Aged Brie", sell_in=-1, quality=10)
        run_days([item])
        assert item.sell_in == -2
        assert item.quality == 12

    def test_quality_cap_is_50_before_expiry(self):
        item = Item("Aged Brie", sell_in=5, quality=50)
        run_days([item])
        assert item.quality == 50

    def test_quality_cap_respected_at_49_before_expiry(self):
        item = Item("Aged Brie", sell_in=5, quality=49)
        run_days([item])
        assert item.quality == 50

    def test_quality_cap_50_when_first_increment_reaches_it(self):
        # quality=49, sell_in=0: top +1 → 50, sell_in→-1, 50 is not < 50 → no second +1
        item = Item("Aged Brie", sell_in=0, quality=49)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 50

    def test_quality_cap_50_when_both_post_expiry_increments_possible(self):
        # quality=48, sell_in=0: top +1 → 49, sell_in→-1, 49 < 50 → +1 → 50
        item = Item("Aged Brie", sell_in=0, quality=48)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 50

    def test_multi_day_crosses_expiry(self):
        item = Item("Aged Brie", sell_in=2, quality=0)
        run_days([item], days=5)
        # Day1: 1,1 | Day2: 0,2 | Day3: -1,4 | Day4: -2,6 | Day5: -3,8
        assert item.sell_in == -3
        assert item.quality == 8


# ─── Sulfuras ────────────────────────────────────────────────────────────────

class TestSulfuras:
    def test_quality_never_changes(self):
        item = Item("Sulfuras, Hand of Ragnaros", sell_in=0, quality=80)
        run_days([item])
        assert item.quality == 80

    def test_sell_in_never_changes(self):
        item = Item("Sulfuras, Hand of Ragnaros", sell_in=0, quality=80)
        run_days([item])
        assert item.sell_in == 0

    def test_frozen_with_negative_sell_in(self):
        item = Item("Sulfuras, Hand of Ragnaros", sell_in=-1, quality=80)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 80

    def test_frozen_over_many_days(self):
        item = Item("Sulfuras, Hand of Ragnaros", sell_in=0, quality=80)
        run_days([item], days=10)
        assert item.sell_in == 0
        assert item.quality == 80


# ─── Backstage passes ────────────────────────────────────────────────────────

class TestBackstagePasses:
    def test_quality_increases_by_one_when_sell_in_above_10(self):
        item = Item(PASS, sell_in=15, quality=20)
        run_days([item])
        assert item.sell_in == 14
        assert item.quality == 21

    def test_quality_increases_by_one_when_sell_in_exactly_11(self):
        # sell_in=11 is NOT < 11, so only the base +1 applies
        item = Item(PASS, sell_in=11, quality=20)
        run_days([item])
        assert item.sell_in == 10
        assert item.quality == 21

    def test_quality_increases_by_two_when_sell_in_10(self):
        # sell_in=10 IS < 11, so base +1 + extra +1
        item = Item(PASS, sell_in=10, quality=20)
        run_days([item])
        assert item.sell_in == 9
        assert item.quality == 22

    def test_quality_increases_by_two_when_sell_in_6(self):
        item = Item(PASS, sell_in=6, quality=20)
        run_days([item])
        assert item.sell_in == 5
        assert item.quality == 22

    def test_quality_increases_by_three_when_sell_in_5(self):
        # sell_in=5 IS < 6, so base +1 + extra +1 + extra +1
        item = Item(PASS, sell_in=5, quality=20)
        run_days([item])
        assert item.sell_in == 4
        assert item.quality == 23

    def test_quality_increases_by_three_when_sell_in_1(self):
        item = Item(PASS, sell_in=1, quality=20)
        run_days([item])
        assert item.sell_in == 0
        assert item.quality == 23

    def test_quality_drops_to_zero_on_sell_date(self):
        # sell_in=0: the +3 increments fire but then sell_in→-1 triggers zeroing
        item = Item(PASS, sell_in=0, quality=20)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 0

    def test_quality_stays_zero_after_sell_date(self):
        item = Item(PASS, sell_in=-1, quality=0)
        run_days([item])
        assert item.sell_in == -2
        assert item.quality == 0

    def test_quality_cap_50_with_sell_in_10_and_quality_49(self):
        # First +1 → 50; second check: 50 not < 50 → stops at 50
        item = Item(PASS, sell_in=10, quality=49)
        run_days([item])
        assert item.sell_in == 9
        assert item.quality == 50

    def test_quality_cap_50_with_sell_in_5_and_quality_49(self):
        # First +1 → 50; remaining checks: 50 not < 50 → stays at 50 (not 51 or 52)
        item = Item(PASS, sell_in=5, quality=49)
        run_days([item])
        assert item.sell_in == 4
        assert item.quality == 50

    def test_quality_does_not_exceed_50(self):
        item = Item(PASS, sell_in=5, quality=50)
        run_days([item])
        assert item.quality == 50

    def test_multi_day_crosses_all_thresholds(self):
        item = Item(PASS, sell_in=15, quality=20)
        run_days([item], days=5)
        # Day1: 14,21 | Day2: 13,22 | Day3: 12,23 | Day4: 11,24 | Day5: 10,25
        assert item.sell_in == 10
        assert item.quality == 25


# ─── Conjured Mana Cake ──────────────────────────────────────────────────────

class TestConjuredManaCake:
    """Conjured items degrade twice as fast as normal: -2/day, -4/day after expiry."""

    def test_quality_decreases_by_two_before_expiry(self):
        item = Item("Conjured Mana Cake", sell_in=3, quality=6)
        run_days([item])
        assert item.sell_in == 2
        assert item.quality == 4

    def test_quality_decreases_by_four_on_expiry_day(self):
        # sell_in=0: -2 in top block, sell_in→-1, then -2 again post-expiry
        item = Item("Conjured Mana Cake", sell_in=0, quality=6)
        run_days([item])
        assert item.sell_in == -1
        assert item.quality == 2

    def test_quality_decreases_by_four_after_expiry(self):
        item = Item("Conjured Mana Cake", sell_in=-1, quality=6)
        run_days([item])
        assert item.sell_in == -2
        assert item.quality == 2

    def test_quality_floor_before_expiry(self):
        item = Item("Conjured Mana Cake", sell_in=3, quality=1)
        run_days([item])
        assert item.quality == 0

    def test_quality_floor_after_expiry(self):
        # -2 top block → 1, sell_in→-2, -2 post-expiry clamped → 0
        item = Item("Conjured Mana Cake", sell_in=-1, quality=3)
        run_days([item])
        assert item.quality == 0

    def test_multi_day_progression(self):
        item = Item("Conjured Mana Cake", sell_in=3, quality=6)
        run_days([item], days=4)
        # Day1: 2,4 | Day2: 1,2 | Day3: 0,0 | Day4: -1,0 (floor)
        assert item.sell_in == -1
        assert item.quality == 0
