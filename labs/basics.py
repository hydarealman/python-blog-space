"""基础题的纯函数实现，包含明确的边界校验。"""
import itertools
import math
import random
import string
from .common import save_json


def factorial_sum(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError('n 必须是非负整数')
    term, total = 1, 0
    for k in range(1, n + 1):
        term *= k
        total += term
    return total


def bmi(height, weight):
    if not all(math.isfinite(x) and x > 0 for x in (height, weight)):
        raise ValueError('身高和体重必须是有限正数')
    return weight / height ** 2


def combinations():
    return [100*a + 10*b + c for a, b, c in itertools.permutations([1, 2, 3, 4], 3)]


def run():
    rng = random.Random(2026)
    result = {
        'receipt': '校园文具店\n笔记本 2 × 8.50 = 17.00\n签字笔 3 × 2.00 = 6.00\n合计：23.00 元',
        'temperature': {'celsius': 25, 'fahrenheit': 25 * 1.8 + 32},
        'bmi': round(bmi(1.75, 68), 6),
        'factorial_sum_10': factorial_sum(10),
        'three_digit_numbers': combinations(),
        'seeded_numbers': [rng.randint(1, 100) for _ in range(10)],
        'demo_password': ''.join(rng.choice(string.ascii_letters + string.digits) for _ in range(12)),
        'geometry': '第八题：18 个方形依次旋转 20°，由 geometry 实验生成。',
        'note': '随机密码仅演示 random；真实密码应使用 secrets。八题的具体数值为自行补全。',
    }
    save_json('basics', result)
    return result
