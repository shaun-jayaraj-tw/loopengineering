# -*- coding: utf-8 -*-


def _clamp(value, lo=0, hi=50):
    return max(lo, min(hi, value))


def _update_sulfuras(item):
    pass  # quality and sell_in are permanently frozen


def _update_aged_brie(item):
    item.quality = _clamp(item.quality + 1)
    item.sell_in -= 1
    if item.sell_in < 0:
        item.quality = _clamp(item.quality + 1)


def _update_backstage_pass(item):
    bonus = 1
    if item.sell_in < 11:
        bonus += 1
    if item.sell_in < 6:
        bonus += 1
    item.quality = _clamp(item.quality + bonus)
    item.sell_in -= 1
    if item.sell_in < 0:
        item.quality = 0


def _update_normal(item):
    item.quality = _clamp(item.quality - 1)
    item.sell_in -= 1
    if item.sell_in < 0:
        item.quality = _clamp(item.quality - 1)


def _update_conjured(item):
    item.quality = _clamp(item.quality - 2)
    item.sell_in -= 1
    if item.sell_in < 0:
        item.quality = _clamp(item.quality - 2)


_UPDATERS = {
    "Sulfuras, Hand of Ragnaros": _update_sulfuras,
    "Aged Brie": _update_aged_brie,
    "Backstage passes to a TAFKAL80ETC concert": _update_backstage_pass,
    "Conjured Mana Cake": _update_conjured,
}


class GildedRose(object):

    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            updater = _UPDATERS.get(item.name, _update_normal)
            updater(item)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
