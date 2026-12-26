"""Offline replay of the supplied WooCommerce sample. No dependencies or uploads."""
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ID = '{http://base.google.com/ns/1.0}id'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def table(name):
    with (HERE / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def ids(name):
    if name.endswith('.csv'):
        values = [row['id'] for row in table(name)]
    else:
        items = ET.parse(HERE / name).findall('./channel/item')
        check(all(len(row.findall(ID)) == 1 for row in items), name + ': expected one g:id per item')
        values = [row.findtext(ID) for row in items]
    check(values and all(v and v == v.strip() for v in values), name + ': empty or padded ID')
    check(len(set(values)) == len(values), name + ': duplicate ID')
    return set(values)


def catalog(name):
    rows = table(name)
    unique = {row['SKU']: row for row in rows}
    check(len(unique) == len(rows) == 5, name + ': expected 5 distinct SKUs')
    check(unique['SUMMIT']['Published'] == '1', name + ': parent status')
    for sku in ('001', '002', '003', '004'):
        row = unique[sku]
        check(row['Parent'] == 'SUMMIT' and row['Type'] == 'variation', name + ': ' + sku)
        check(row['In stock?'] == '1' and row['Regular price'] == '14.90', name + ': ' + sku)
    return unique


def main():
    first, second = catalog('catalog.csv'), catalog('catalog-swap.csv')
    base = ids('all.xml')
    check(base == ids('all.csv') == {'001', '002', '003'}, 'Baseline mismatch')
    swap = ids('swap.xml')
    check(swap == ids('swap.csv') == {'001', '003', '004'}, 'Swap mismatch')
    check(first['002']['Published'] == second['004']['Published'] == '1', 'Enabled sizes')
    check(first['004']['Published'] == second['002']['Published'] == '0', 'Disabled sizes')
    print('SWAP     3 to 3    -002 +004    Medium now has Published=0')
    one = ids('default-only.xml')
    check(one == {'001'} and all(first[s]['Published'] == '1' for s in base), 'Default-only case')
    print('DEFAULT  3 to 1    -002 -003    Both still published in the original catalog')
    mapped = {first[sku]['ID'] for sku in base}
    check(mapped == ids('same-products-by-id.xml') and mapped.isdisjoint(base), 'ID control')
    print('KEY      3 to 3    Same products after explicit SKU to ID mapping')
    check(ids('restored.xml') == base, 'Restoration mismatch')
    print('RESTORE  3 to 3    Original IDs restored')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, ET.ParseError, csv.Error) as exc:
        sys.exit('Fixture check failed: ' + str(exc))
