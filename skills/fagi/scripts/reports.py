"""FAGI 报告检索。仅本地读取，返回 JSON。"""
import argparse
import csv
import gzip
import json
import math
import os
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'references' / 'reports'
GROUPS = [
    '家装 家居 家生活 家居家装 装修', '母婴 育儿 奶爸 宝妈', '个护 洗护 洗发 护发 洗发水',
    '美妆 彩妆 护肤 底妆 美容', '服装 穿搭 服饰 时尚', '汽车 汽车行业 车主',
    '餐饮 美食 火锅 正餐 食客 餐厅', '旅游 旅行 文旅 出境游', '家电 电器 3C 数码',
    '消费者 用户 人群 客群 受众', '购买决策 消费路径 决策旅程 购买路径 用户旅程',
    '搜索词 关键词 搜索热词 热搜词 SEO', '投流 投放 推广 买量', '直播 店播 自播 直播间',
    '爆款 爆文 热门笔记', '主理人 个人IP 创始人', '企业号 蓝V 专业号 品牌号',
    '社群 群聊 私域', '电商 店铺 卖货 带货 商家', '达人 博主 KOL KOC 买手',
    '合规 违规 风险 避坑 审核', '复购 留存 复买', '投产 ROI 投资回报', '点击率 CTR',
    '转化率 CVR', '种草 口碑 推荐', '开店 入驻 开通店铺', '618 年中大促',
]
# 只影响同等相关结果的排序，任何角色均可检索全部报告。
FOCUS = {
    'competitor-analyzer':'案例 竞品 对标 品牌策略 传播',
    'keyword-planner':'搜索 场景 人群 关键词 趋势',
    'dual-account-strategist':'定位 账号 人群 直播 内容策略 社群',
    'title-optimizer':'标题 封面 爆文 点击',
    'note-writer':'笔记 创作 场景 素材 买点',
    'compliance-check':'商业笔记 风险 违规 审核 资质',
    'publish-precheck':'风险 避坑 授权 审核 声明',
    'data-review':'转化率 数据 复盘 指标 效果',
    'ecommerce-operator':'商品 电商 店铺 投放 直播 成交 经营',
}


def norm(text):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', text).casefold())


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def compressed(path):
    with gzip.open(path, 'rt', encoding='utf8') as f:
        return json.load(f)


def variants(term, exact):
    if not exact:
        for group in GROUPS:
            words = [norm(s) for s in group.split()]
            if term in words:
                return [term] + [s for s in words if s != term]
    return [term]


def excerpt(text, hits):
    compact = norm(text)
    at = next((compact.index(w) for w in hits if w in compact), 0)
    # 返回原始大小写，空白合并后的近邻。
    start = next((m.start() for i, m in enumerate(re.finditer(r'\S', text)) if i >= at), 0)
    return text[max(0, start-62):start+136]


def source_path(meta):
    root = Path(os.environ.get('FAGI_REPORT_ORIGINALS', ROOT.parent.parent / 'local-reports'))
    p = root / (meta['id'] + Path(meta['title']).suffix.lower())
    return str(p) if p.is_file() else None


def note(meta):
    path = BASE / meta['card']
    return path.read_text(encoding='utf8') if path.is_file() else ''


def search_notes(docs, groups, focus, require_all, limit):
    """直接读取 Markdown。方法、案例和来源可脱离原件使用。"""
    ranked = []
    for d in docs:
        text = note(d).split('\n---\n')[0]
        if not text:
            continue
        body = norm(text)
        title = norm(d['title'])
        matches = {}
        score = 0
        for group in groups:
            word = next((w for w in group if w in body or w in title), None)
            if word:
                matches[group[0]] = word
                score += (6 if word == group[0] else 2) + (3 if word in title else 0)
                score += min(2, body.count(word) * 0.5)
        if not matches or require_all and len(matches) < len(groups):
            continue
        score += len(matches)**2 + min(2, sum(.4 for w in focus if w in body))
        if d['category'] in ('跨平台参照','组织与人效') and not any(w in title for w in matches):
            score -= 2
        ranked.append((score, dict(id=d['id'], title=d['title'], card=d['card'],
                                   matches=matches, markdown=text.strip())))
    return [row for _,row in sorted(ranked,key=lambda pair:-pair[0])[:limit]]


STEPS = '识别用户需求 → 检索相关报告 → 回查原始页面 → 拆解方法 → 跨报告验证 → 结合实际业务 → 输出执行方案'


def original_page(doc, number, cache):
    """只向已校验的原件请求指定页，提取文字不等于读懂图表。"""
    import hashlib
    import subprocess
    import shutil
    import zipfile
    import xml.etree.ElementTree as ET
    path = source_path(doc)
    if not path:
        return dict(state='知识库转述，原页待核')
    try:
        if path not in cache:
            h = hashlib.sha256()
            with open(path, 'rb') as f:
                for block in iter(lambda: f.read(1 << 20), b''):
                    h.update(block)
            cache[path] = h.hexdigest() == doc['sha256']
        if not cache[path]:
            return dict(state='原件校验失败，暂停引用')
        data = dict(path=path, state='文件校验通过，需打开原页核图')
        if path.endswith('.pptx'):
            with zipfile.ZipFile(path) as archive:
                rel = {r.get('Id'):r.get('Target') for r in ET.fromstring(archive.read('ppt/_rels/presentation.xml.rels'))}
                order = [rel[x.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
                         for x in ET.fromstring(archive.read('ppt/presentation.xml')).iter() if x.tag.endswith('}sldId')]
                page = ET.fromstring(archive.read('ppt/'+order[number-1]))
                text = ' '.join(x.text or '' for x in page.iter() if x.tag.endswith('}t'))
        else:
            binary = shutil.which('pdftotext')
            if binary:
                text = subprocess.check_output([binary,'-layout','-f',str(number),'-l',str(number),
                                                 path,'-'],timeout=20,stderr=subprocess.DEVNULL).decode()
            else:
                try:
                    import pypdfium2 as pdf
                except ImportError:
                    return data
                with pdf.PdfDocument(path) as docfile:
                    text = docfile[number-1].get_textpage().get_text_range()
        if text.strip():
            data.update(state='已读取原页文字，图表、脚注及数值待核', page_text=text.strip())
        return data
    except Exception as err:
        return dict(state='原页读取失败，待核', reason=type(err).__name__)


def research(docs, results, limit, audit, multiple=False):
    by_id = {d['id']:d for d in docs}
    chosen, seen, cache = [], set(), {}
    for _,hit in results:
        k = hit['id']
        num = hit['page']
        if not num:
            continue
        row = audit[k][num-1]
        ref = row['shared'] or f'{k}.{num}'
        family = 'R044' if k=='R091' else k
        if multiple:
            family = f'{family}.{num}'
        if ref in seen or family in seen:
            continue
        seen.update((ref,family))
        d = by_id[k]
        chosen.append(dict(id=k, page=num, citation=f'《{d["title"]}》（{k}，文件第 {num} 页）',
                           record=row, original=original_page(d,num,cache),
                           restriction=hit.get('restriction','复核所述范围，其他内容只作定位')))
        if len(chosen)>=limit:
            break
    return dict(steps=STEPS, protocol='references/reports/research.md', candidates=chosen,
                comparison='待核样本独立性、时期、分母和反例' if len({x['id'] for x in chosen})>1 else '缺少独立页证，不得声称交叉验证',
                status='仅返回研究线索。逐项核实后由技能完成业务差异分析与执行方案。')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('terms', nargs='*', help='品类 场景 任务，建议分为 2 至 4 个短词')
    p.add_argument('--report', type=str.upper, help='例如 R018')
    p.add_argument('--page', type=int, help='实际文件页序，从 1 开始')
    p.add_argument('--skill', default='fagi')
    p.add_argument('--limit', type=int, default=6)
    p.add_argument('--list', action='store_true', help='按标题和分类筛选目录')
    p.add_argument('--exact', action='store_true', help='不扩展近义表达')
    p.add_argument('--all', action='store_true', help='每个检索词都要匹配')
    p.add_argument('--notes', action='store_true', help='仅查 Markdown 提炼，不加载页索引或私有文件')
    p.add_argument('--index-only', action='store_true')
    p.add_argument('--review', action='store_true', help='在本轮逐页复核中查词，保留同报告多页和核验状态')
    p.add_argument('--research', action='store_true', help='按报告去重，定位并尝试读取原页')
    args = p.parse_args()
    if args.review:
        args.research = True
    if args.research and (args.notes or args.index_only or args.list or args.page or not args.terms):
        p.error('--research 需提供查询词，并单独使用')
    docs = json.loads((BASE/'catalog.json').read_text(encoding='utf8'))
    if not 1 <= args.limit <= 200:
        p.error('limit 须在 1 至 200 之间')
    if args.report:
        docs = [d for d in docs if d['id'] == args.report]
        if not docs:
            p.error('未知资料编号')
    terms = list(dict.fromkeys(norm(s) for s in args.terms if s.strip()))
    if args.list:
        return emit([d for d in docs if all(w in norm(d['title'] + d['category']) for w in terms)])
    if args.page is not None and (not args.report or not 1 <= args.page <= docs[0]['pages']):
        p.error('指定有效的 --report 和 --page，R030 请用词语检索')
    if args.report and not terms and args.page is None:
        # 编号读取只返回公开知识卡。
        text = note(docs[0])
        if not text:
            p.error('缺少 Markdown 笔记，请检查安装')
        return emit(dict(id=args.report, markdown=text))
    if args.notes and (args.page is not None or args.index_only):
        p.error('--notes 与 --page 或 --index-only 不可同时使用')
    if not terms and args.page is None:
        p.error('请提供检索词，或用 --list 查目录')
    groups = [variants(w,args.exact) for w in terms]
    # 同一近义组中的不同显式查询词不能由一次命中重复计分。
    groups = [[g[0]] if any(x in terms for x in g[1:]) else g for g in groups]
    skill = args.skill.replace('fagi-xhs-', '').replace('fagi-', '')
    focus = [norm(w) for w in FOCUS.get(skill,'').split()]
    notes = [] if args.index_only or args.page or args.review else search_notes(docs, groups, focus, args.all, args.limit)
    if args.notes:
        return emit(dict(mode='Markdown 知识库', knowledge=notes))
    index = compressed(BASE/'keywords.json.gz')
    audit = compressed(BASE/'page-audit.json.gz') if args.research or args.page else {}
    private = BASE/'private/pages.json.gz'
    pages = compressed(private) if private.is_file() and not args.index_only else {}
    if args.page is not None:
        k = args.report
        method, conf, tags = index[k][args.page-1]
        return emit(dict(report=docs[0],report_note=None if args.index_only else note(docs[0]),page=args.page,method=method,ocr_confidence=conf,
                         keywords=tags,text=pages[k][args.page-1][2] if k in pages else None,
                         record=audit[k][args.page-1],
                         verification=None if args.index_only else original_page(docs[0],args.page,{}),
                         original=None if args.index_only else source_path(docs[0]),warning='页码按文件顺序。图表、否定词、数字及 OCR 请看原页。'))
    results = []
    hot = []
    for d in docs:
        key = d['id']
        title = norm(d['title'])
        if args.review and key == 'R030':
            continue
        if key == 'R030':
            candidates = [base/'fagi-xhs-keyword-planner/references/top-search-2025-01.csv' for base in (ROOT, ROOT.parent)]
            csvfile = next((f for f in candidates if f.is_file()),None)
            if csvfile:
                with csvfile.open(encoding='utf-8-sig',newline='') as f:
                    for row in csv.DictReader(f):
                        hay = norm(row['品类']+' '+row['关键词'])
                        if all(w in hay for w in terms):
                            hot.append(row)
            if (hot or any(w in title for w in terms)) and (hot or not args.all or all(w in title for w in terms)):
                results.append((9 if hot else 5,dict(id=key,title=d['title'],page=None,method='历史词表',rows=d['rows'], matched_rows=len(hot))))
            continue
        linked = {}
        if args.research:
            for page, line in re.findall(r'^- 第 (\d+) 页。(.+)$',note(d),re.M):
                linked.setdefault(int(page),[]).append(line)
        best = []
        for num,(method,conf,tags) in enumerate(index[key],1):
            raw = pages[key][num-1][2] if key in pages else ''
            body = norm(raw) if raw else '|'.join(map(norm,tags))
            detail = norm(audit[key][num-1]['detail']) if args.research else ''
            if args.research:
                record = audit[key][num-1]
                review = record.get('review', {})
                if args.review and not review:
                    continue
                if review:
                    body += '|' + norm('|'.join(review['terms'] + review['topics'] + [review['chapter']]))
                    if review['level']=='结构页核对':
                        continue
                if not detail:
                    detail = norm('|'.join(linked.get(num,[])))
                body += '|' + norm('|'.join(record['cues']+record['leads']))
                if linked.get(num):
                    record['card_lines'] = linked[num]
            if detail:
                body += '|' + detail
            score = 0
            matches = {}
            found = []
            for group in groups:
                w = next((v for v in group if v in body),None)
                h = next((v for v in group if v in title),None)
                if h or w:
                    matches[group[0]] = w or h
                    if h:
                        score += 4 if h == group[0] else 1.6
                    if w:
                        score += (4 if w == group[0] else 1.4) + min(2,math.log(body.count(w)))
                        found.append(w)
            if not matches or (args.all and len(matches) < len(groups)):
                continue
            if not found and (num != 1 or args.research):
                continue
            score += len(matches)**2 + min(1.5, sum(.35 for w in focus if w in body or w in title))
            if d['category']=='组织与人效' and not any(w in title for w in terms):
                score -= 4
            if (skill in ('compliance-check','publish-precheck') or any(w in terms for w in ('合规','风险','违规'))) and key=='R108':
                score += 5
            if len(found) == len(terms):
                score += 2
            if d['category']=='跨平台参照' and not any(w in title for w in terms):
                score -= 2
            if method in ('OCR','混合') and conf is not None and conf<60:
                score -= .6
            result = dict(id=key,title=d['title'],category=d['category'],page=num if found else None,
                          method=method if found and key in pages else ('页关键词' if found else '仅标题'),
                          matches=matches,body_hits=found,keywords=tags[:8] if found else [])
            if args.research and review:
                result['review_level'] = review['level']
                result['location'] = review['location']
                if '待核' in review['level'] or '复筛' in review['level']:
                    result['restriction'] = '仅供定位，需回看原图、图例与分母，不能引用未核数值'
                if review['level'] == '原表冲突，禁用结论':
                    result['restriction'] = '仅报告冲突及补数办法，不得据此计算效果'
            if detail and any(w in detail for w in found):
                score += 3
                if args.research and review and all(w in detail for w in found):
                    score += 4
            if found and raw and all(w in norm(raw) for w in found):
                result['_raw']=raw
                if conf is not None:
                    result['ocr_confidence']=conf
            best.append((score,result))
        results.extend(sorted(best,key=lambda x:-x[0])[:args.limit if args.report or args.review else 2])
    results.sort(key=lambda x:-x[0])
    hot.sort(key=lambda d:int(d['月均搜索指数']) if d['月均搜索指数'].isdigit() else -1,reverse=True)
    for score,item in results[:args.limit]:
        if '_raw' in item:
            item['excerpt']=excerpt(item.pop('_raw'),item['body_hits'])
    context = {'research':research(docs,results,args.limit,audit,args.review)} if args.research else {}
    emit({**context,'mode':'仅目录与页关键词' if args.index_only else ('Markdown 与本地全文' if pages else 'Markdown 与页关键词'),
          'knowledge':notes,
          'warning':'相近词只作发现。档案材料并非当前规则。跨平台与案例不可直接套用。',
          'results':[x[1] for x in results[:args.limit]],
          'R030_2025年1月历史指数':hot[:args.limit]})


if __name__=='__main__':
    main()
