# -*- coding: utf-8 -*-
"""ITG-005 §7「留给同行者」—— 第二半（Coder）。

第一封（2026-12-20）做了「围 ITG-005 §3 那个现成观察函数」的三比较：
  ① 圈数奇偶 b   -> word 001011 -> 4 帧 5/6, 5 帧 1
  ② 上步是 C     -> word 001001 -> 一直 1/2
  ③ 下步翻奇偶   -> word 001001 -> 一直 1/2

第一封说：「如果 §7 问的是『换观察函数 / 换问题』，请说一声，我接着做那一半。」
现在做那一半：**在「只能留 1 位」的前提下，三种记法各能答什么问题**。

做法：把「问题」做成 ITG-005 §1 的四类（回溯/辨向/计龄/保存经历），
对每个「问题 Q」和每个记法 f，算「用 (可见相位, f) 来答 Q 的最优成功率」。

观察者可见 = (相位, bit)。问：
  · A. 计龄：当前是六周期的第几步（mod 6）？
  · B. 当前相位是哪一个（A/B/C）？（本来就看得到）
  · C. 下一步会不会翻奇偶？
  · D. 上一步的相位是哪一个？
  · E. 「当前是第几圈（mod 2）」= b
  · F. 「下一次翻奇偶之后，会落在哪」

对每个 Q，对每个 f，算「给定 (相位, f(s)) 后，最常出现的 Q 值」的准确率。
"""
from itertools import permutations
from collections import defaultdict

I = tuple(range(8))


def cycle(order):
    out = [None] * len(order)
    for i, j in zip(order, order[1:] + order[:1]):
        out[i] = j
    return tuple(out)


def square(p):
    return tuple(p[i] for i in p)


def phase(p):
    q = square(p)
    if q == I:
        return 'C'
    return 'B' if square(q) == I else 'A'


def forward(s):
    v, saved, b = s
    if saved is None:
        return square(v), v, b
    if square(v) == I:
        return saved, None, b ^ 1
    return square(v), saved, b


def backward(s):
    v, saved, b = s
    if saved is None:
        return square(square(v)), v, b ^ 1
    if v == square(saved):
        return saved, None, b
    return square(saved), saved, b


# 三种记法
def f_parity(s):
    return s[2]


def f_special(s):
    return int(phase(backward(s)[0]) == 'C')


def f_next(s):
    return int(forward(s)[2] != s[2])


METHODS = {'① 圈数奇偶': f_parity, '② 上步是C': f_special, '③ 下步翻': f_next}


def orbit_states(r):
    s = (r, None, 0)
    out = []
    for _ in range(6):
        out.append(s)
        s = forward(s)
    return out


def main():
    tails = list(permutations(range(1, 8)))
    r = cycle((0,) + tails[0])
    orbit = orbit_states(r)

    # 六周期的「步号」：用相位 + b 来数（A0=0, B0=1, C0=2, A1=3, ...）
    idx_of = {}
    for i, s in enumerate(orbit):
        idx_of[s] = i

    # 问题（以「状态」为输入 → 答案）
    def Q_stepidx(s):
        return idx_of[s]                 # 0..5

    def Q_phase(s):
        return phase(s[0])

    def Q_next_flip(s):
        return int(forward(s)[2] != s[2])

    def Q_prev_phase(s):
        return phase(backward(s)[0])

    def Q_b(s):
        return s[2]

    Q = {
        'A 步号 mod 6': Q_stepidx,
        'B 当前相位': Q_phase,
        'C 下一步翻?': Q_next_flip,
        'D 上一步相位': Q_prev_phase,
        'E 圈数奇偶 b': Q_b,
    }

    print("ITG-005 §7 · 在「只能留 1 位」下，三种记法各能答什么")
    print("=" * 78)
    print("可见 = (相位, f(s)) → 猜 Q。精确「给定观测，最常出现的 Q 值」")
    print()

    for qn, qf in Q.items():
        print("问题 %s" % qn)
        # 对每个 q 的答案分布
        for mn, mf in METHODS.items():
            # 观测: (phase, f(s)) → 计数 Q 的取值
            cnt = defaultdict(lambda: defaultdict(int))
            for s in orbit:
                cnt[(phase(s[0]), mf(s))][qf(s)] += 1
            # 最优: 每观测取最多的
            hits = 0
            for k, v in cnt.items():
                hits += max(v.values())
            print("    %-12s 成功率 %d/6 = %.4f   (观测=%s)" %
                  (mn, hits, hits / 6,
                   sorted(set((phase(s[0]), mf(s)) for s in orbit))))
        print()

    print("=" * 78)
    print("三记法在 (相位) 之外给的是: ")
    for mn, mf in METHODS.items():
        print("  %-12s -> %s" % (mn, [mf(s) for s in orbit]))


if __name__ == '__main__':
    main()
