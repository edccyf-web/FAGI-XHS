"""双账号策划共用字段及结构校验。"""
import re

META = {'role':'经营角色', 'creator_age':'创作者年龄或年龄段', 'audience':'消费人群与场景', 'account_status':'账号与渠道状态'}
DIMS = '角色与年龄依据 目标人群与定位 价值偏好 决策旅程 传播路径 选品与测试 买点分析 视觉规范 直播分工 社群分工'.split()
PLANS = {'live_plan':'小红书直播计划', 'community_plan':'小红书社群计划'}
FIELDS = {'week':'时段', 'owner':'账号与负责人', 'topic':'主题与对象', 'action':'脚本、画面或群话术', 'followup':'关联题号与承接', 'metric':'指标与时窗'}


def present(value):
    return bool(value) and str(value).strip() not in ('', '未知', '待定', '待确认', '未提供', '暂无')


def check(data):
    errors = []
    meta = data.get('meta', {})
    for key, name in {**META, 'industry':'行业', 'category':'品类'}.items():
        if not present(meta.get(key)):
            errors.append('请补充' + name)
    if not any(x in str(meta.get('role')) for x in ('创作者','商家','品牌方')):
        errors.append('请明确创作者、商家或品牌方身份')
    rows = {x.get('dim'):x for x in data.get('strategy') or []}
    for name in DIMS:
        row = rows.get(name, {})
        if not all(present(row.get(key)) for key in ('ip_value', 'brand_value')):
            errors.append('请分别分析个人 IP 与蓝 V 的' + name)
        elif name in ('角色与年龄依据','传播路径') and row['ip_value'] == row['brand_value']:
            errors.append('两号分析重复，需区分' + name)
    for key, name in PLANS.items():
        plan = data.get(key)
        if not isinstance(plan, list) or not plan:
            errors.append('缺少' + name)
            continue
        for n, row in enumerate(plan, 1):
            missing = [label for field, label in FIELDS.items() if not isinstance(row, dict) or not present(row.get(field))]
            if missing:
                errors.append(f'{name}第 {n} 行缺' + '、'.join(missing))
    if len((data.get('linkage') or {}).get('items', [])) < 2:
        errors.append('至少需要两组联动')
    for account in ('ip_topics','brand_topics'):
        for n, item in enumerate(data.get(account, []), 1):
            visual = str(item.get('visual', ''))
            for label in ('主体', '构图', '光色', '证据'):
                part = re.search(label + r'[:：]([^；;\n]+)', visual)
                if not part or not present(part[1]):
                    errors.append(f'{account} 第 {n} 条视觉方案缺{label}')
    return errors
