"""查询用户提供的 2025 年 1 月小红书分品类热词。"""
import argparse
import csv
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HEADER = '历史月均搜索指数（2025 年 1 月，按品类）'
DATA = Path(__file__).resolve().parents[1] / 'references/top-search-2025-01.csv'


def normalize(text):
    return unicodedata.normalize('NFKC', text).strip().casefold()


def records():
    with DATA.open(encoding='utf-8', newline='') as source:
        yield from csv.DictReader(source)


def historical_index():
    index = defaultdict(list)
    for row in records():
        index[normalize(row['关键词'])].append(row['品类'] + ' ' + row['月均搜索指数'])
    return {key: '；'.join(values) for key, values in index.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('terms', nargs='*', help='多个词取并集')
    parser.add_argument('--category', help='指定原表品类')
    parser.add_argument('--categories', action='store_true')
    parser.add_argument('--exact', action='store_true')
    parser.add_argument('--limit', type=int, default=30, help='0 表示全部')
    args = parser.parse_args()
    rows = list(records())
    counts = Counter(row['品类'] for row in rows)
    if args.categories:
        print(json.dumps(counts, ensure_ascii=False))
        return
    if args.limit < 0 or (args.category is not None and args.category not in counts):
        parser.error('数量须非负，品类须与 --categories 列表一致')
    terms = [normalize(t) for t in args.terms if t.strip()]
    hits = []
    for row in rows:
        if args.category and row['品类'] != args.category:
            continue
        word = normalize(row['关键词'])
        if terms and not any((t == word if args.exact else t in word) for t in terms):
            continue
        hits.append(row)
    hits.sort(key=lambda r: -1 if r['月均搜索指数'] == '<100' else int(r['月均搜索指数']), reverse=True)
    print(json.dumps({'历史月份': '2025-01', '命中记录数': len(hits),
                      '记录': hits[:args.limit or None]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
