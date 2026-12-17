"""单一订单组、全退或保留两种结果的投放上限。金额向下取整至分。"""
import json
import sys
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

FIELDS = 'price kept_cost refund_loss refund_rate stress_refund_rate target_margin incremental_orders stock_orders service_orders baseline_orders budget reserve cash_cap loss_cap days juguang_share'.split()
COUNTS = 'incremental_orders stock_orders service_orders baseline_orders days'.split()


def floor_money(x):
    return x.quantize(Decimal('0.01'), rounding=ROUND_FLOOR)


def calculate(raw):
    if not isinstance(raw, dict) or set(raw) != set(FIELDS):
        raise ValueError('须完整提供这些字段：' + ', '.join(FIELDS))
    v = {}
    for key in FIELDS:
        x = raw[key]
        if isinstance(x, bool) or not isinstance(x, (int, float, Decimal)):
            raise ValueError(key + ' 须为数值')
        x = Decimal(str(x))
        if not x.is_finite() or x < 0 or x > 10**12:
            raise ValueError(key + ' 超出计算范围')
        if key in COUNTS and x != int(x):
            raise ValueError(key + ' 须为整数')
        v[key] = x
    if not v['days'] or v['reserve'] > v['budget'] or v['juguang_share'] > 1:
        raise ValueError('检查天数、储备与分配比例')
    if not v['refund_rate'] <= v['stress_refund_rate'] <= 1:
        raise ValueError('需满足 0 ≤ 基准退款率 ≤ 压力退款率 ≤ 1')

    def contribution(rate):
        return (1-rate)*(v['price']-v['kept_cost'])-rate*v['refund_loss']

    base = contribution(v['refund_rate'])
    stress = contribution(v['stress_refund_rate'])
    unit = max(Decimal(0), floor_money(min(base, stress)-v['target_margin']))
    orders = max(0, min(v['incremental_orders'], min(v['stock_orders'], v['service_orders'])-v['baseline_orders']))
    limits = {'订单贡献': unit*orders, '可用预算': v['budget']-v['reserve'],
              '可用现金': v['cash_cap'], '损失限额': v['loss_cap']}
    total = floor_money(min(limits.values()))
    j = floor_money(total*v['juguang_share'])
    result = {'基准单笔贡献': floor_money(base), '压力单笔贡献': floor_money(stress),
              '每增量单广告上限': unit, '可承接增量单': int(orders),
              '约束': [k for k, x in limits.items() if floor_money(x) == total],
              '合计上限': total, '聚光周期上限': j, '千帆周期上限': total-j,
              '聚光均分日限': floor_money(j/v['days']), '千帆均分日限': floor_money((total-j)/v['days']),
              '判断': '暂停付费' if not total else '仅为上限，需核实权限、最低预算及实际增量'}
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('用法：python3 budget.py 输入.json')
    try:
        data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'), parse_float=Decimal)
        print(json.dumps(calculate(data), ensure_ascii=False, default=str, indent=2))
    except (OSError, ValueError, ArithmeticError) as exc:
        sys.exit('无法测算：' + str(exc))
