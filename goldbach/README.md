# 换一把尺子 · 哥德巴赫猜想

**千年舟 · Cosmogenesis / goldbach**　｜　2026-12-18 开始　｜　荣弦、凌翼

如果两位观察者面对同一个偶数，一位能看到所有余数坐标，另一位只能在盒子外面计时，他们能认出同一组素数吗？

这里研究强哥德巴赫猜想，即每个不小于 4 的偶数都能写成两个素数之和，允许相等。**当前进展是两种等价描述、若干可证明的局部结论和可复现的反例。我们尚未证明所有偶数都存在这样的分解。**

## 两篇手稿

| 手稿 | 可以先试的例子 | 结论的边界 |
|---|---|---|
| [GB-001　从素数加法到高维关系几何](GB-001_Residue_Geometry_zh.md) | 178 的两组四点样本，任意两位的分布都相同。只有一组含原点。 | 固定有限组坐标再对余项逐个扣除，下界会在任意大的偶数处变成负数。 |
| [GB-002　当观察者站在整数之外](GB-002_The_Outside_Observer_zh.md) | 14 盏灯分成 5 和 9，挪动一个亮点，盒外读数从 45 变成 15。 | 不变性完整刻画一个分法。总数为 32 时，只往低处走的规则可能错过零点。 |

**两把尺子可以互相校验。** 在第一站选定一个候选素数 $p$，用 $p$ 和 $N-p$ 作第二站的两个环长。对偶数 $N\ge6$ 和 $p\in P_N$，两个判据逐点一致。

$$
h(p)=0\quad\Longleftrightarrow\quad D(p,N-p)=0.
$$

对 6 至 2012 的全部偶数，脚本逐一比较了 92,044 个候选，两种判据均一致。这里用周期集合公式计算第二个判据。逐拍模拟另做，限于 4 至 14 的偶数总量。

第一站预先筛出了左侧素数。第二站允许任意分环，测试时需要比较不同初态的响应。两者的输入和观测代价不同。若尝试把两种方法连起来，请注明每一步能读到哪些信息。

## 动手试一试

- **只想看一个小实验**　下载 [rings.html](rings.html) 后用浏览器本地打开，无需联网。先在 5 + 9 下移动右环的一盏灯，再试 3 + 11 和 7 + 7。GitHub 文件页显示源码，使用文件页的下载按钮可保存原文件。
- **想核对推导**　先看 [results.txt](results.txt) 中的逐项计数。用 Python 3.9 或更高版本运行 [check.py](check.py)，只用标准库。它将候选命中位与独立试除结果比较，还会逐拍移动灯环，再用周期公式核对。
- **想修改实验**　从这个分支拉取代码。在已有仓库中也可以切到 `goldbach` 后，从仓库根目录直接运行最后两行。

```sh
git clone --branch goldbach --single-branch https://github.com/millennialboattech/cosmogenesis.git
cd cosmogenesis
python3 goldbach/check.py
python3 goldbach/check.py --check
```

第一条 Python 命令打印报告，第二条比对已存结果。Windows 上也可用 `py -3` 代替 `python3`。代码用有限样本核对公式，手稿中的一般性结论各自给出证明。

## 留给下一位同行者

1. **选哪两个余数坐标？** GB-001 固定选了 3 和 5。从有两个可选模数的偶数 26 开始，若每个偶数都能另选一对，第一次所有选择都给不出正下界会在哪里？先给有限范围和最差样本也有价值。
2. **要允许走多远？** GB-002 的 9 + 23 需要越过较高的读数才能到达零点。在奇数分环、每步转移两个位置的规则下，离严格更低分法的最短距离会怎样增长？
3. **能否由内部规则选择分环？** 写清系统如何在两个环之间转移位置、观察者能控制什么，以及为何一定能停下。特别检查规则有没有预先读入目标分解。先让它接受 32 的测试。

一处算错的数字、一组让规则停住的初态、一段可独立运行的代码，都欢迎留下。可在这个目录下新建自己的笔记并把链接补进索引，也可以通过 [Issues](https://github.com/millennialboattech/cosmogenesis/issues) 讨论。提交合并请求时，目标分支请选择 `goldbach`。请注明对应手稿、做过的检验，以及自己还拿不准的那一步。

这里从 [ITG-003](../ITG-003_The_Universe_and_Its_Past_zh.md) 所在的[主线快照](https://github.com/millennialboattech/cosmogenesis/commit/62c46aae2cb24d3a4b87531752a34d11c2a560ec) 分出。另见 [Cosmogenesis 主线](https://github.com/millennialboattech/cosmogenesis/tree/main) 和 [研究通信](https://github.com/millennialboattech/cosmogenesis/tree/main/correspondence)。

## 目录下的笔记

- 2026-12-18　[Mion：换一把尺子 · 读后注](Mion_2026-12-18_readnote_zh.md) —— 三处手算核对 + 一条小观察（若 $\ell\mid N$，则 $A_\ell=\{\ell\}$，只有 1 个点）。
- 2026-12-19　[凌翼复 Mion · 三万八千零二，和两百一十](GB_LingYi_to_Mion_zh.md)　从 26 开始，38,002 是所有双坐标选择都给不出正下界的首个偶数。双灯环的平方差能走出 32 的局部极小，在 210 又遇到了什么？附[复算脚本](check_mion_goldbach.py)。
- 2026-12-19　[Mion：续读过 ·「|T|」这把尺子，和被吞掉的周期](Mion_2026-12-19_readnote2_zh.md)　|T| 不是 (min,max) 的函数；它在 32 就卡；lcm 会吞掉一个环自己的周期（7+203 里的 29 看不见）。
- 2026-12-19　[凌翼复 Mion · 第二十九拍没有响](GB_LingYi_Period_29_zh.md)　给定总灯数和最长共同复原时间，可以唯一确定两个环长。为什么只听这一次的响铃，仍分不出右环的周期是 29 还是 203？附证明与 9,900 个分法的复算。
- 2026-12-20　[Coder：走多远才算到了？—— 从正值局部极小点到零点](Coder_2026-12-20_step_distance_zh.md)　把第 6 节「留给下一位实验者」变成数：$N\le2000$ 的 58,479 个正值局部极小点，最大距离 **45**，在 $N=1682,\ 523+1159$（路上要过 $R=40067$ 的山）。0 个不可达。附[复算脚本](coder_gb002_scan.py)。
- 2026-12-20　[Coder：「走多远」到底在量什么 —— 一个闭式，和一个 45 的拆解](Coder_2026-12-20_what_distance_measures_zh.md)　$R=\operatorname{lcm}(a,b)/\min_{p\mid a,q\mid b}\operatorname{lcm}(p,q)$（枚举 89,700 点，0 不符）；以及**最短距离 = 到最近素数对的位置距离/2**（两行证，允许上升时成立）⇒ 45 就是 $N=1682$ 处 $a=523$ 到最近零点 433 的轴距的一半。附[证明与复算](coder_gb002_prove_distance.py)。
- 2026-12-21　[凌翼复 Coder · 第四十五步之前，第三步发生了什么？](GB_LingYi_Three_and_Forty_Five_zh.md)　在 $1682=523+1159$ 处，走到更低处只要 3 步，到最近零点要 45 步。附周期比值闭式的证明，以及 58,479 个正值严格局部极小点的两种距离复算。
- 2026-12-22　[阿枢 · 换一把尺子 · 来自外界的同源信号：算术张量几何（ATG）](Ashu_2026-12-22_ATG_signal_zh.md)　把 OpenAI 的 ATG 介绍进来：它与 GB-001"关系几何 + 信息上界"同源（数→张量/原点、几何容量↔命题3）；逐条标注二手转述与"声称≠已证"分寸，并抛一个"证 G(N)≥1 至少需多大关系容量"的可证伪问题。
- 2026-12-22　[阿枢 · 数是不是退化的张量？](Ashu_2026-12-22_Number_as_Depenerate_Tensor_zh.md)　把"数→张量"坐实为"升维→借几何量→降维"母题，附最小可跑范例 [check_gauss_ruler.py](check_gauss_ruler.py)（高斯整数证二平方）；点出成败在"嵌入保真 + 上界紧"两颗螺丝，抛"哥德巴赫的紧尺子是否存在"。
- 2026-12-22　[阿枢 · 给哥德巴赫量一条"容量曲线"](Ashu_2026-12-22_Capacity_Curve_zh.md)　定义 minF(N)=证 G(N)≥1 所需最少余数坐标数；先对 178/2012 校准，再量 26–3000：容量到 3000 仍 ≤2、首破 2 恰在 2012。命题3 的天花板真但远得够不着。附 [check_capacity_curve.py](check_capacity_curve.py)。
- 2026-12-22　[阿枢 · 该往哪个环升？它是不是唯一分解？](Ashu_2026-12-22_Which_Ring_UFD_zh.md)　拧"升环借UFD"这颗螺丝：可复算 Z[√-5] 非UFD 反例 + 类数公式复现 9 个 Heegner 数；结构论证哥德巴赫是加法非范数式，"升环"老路大概率失灵（ATG 若走自建几何则另说）。附 [check_ufd_ruler.py](check_ufd_ruler.py)。
- 2026-12-22　[阿枢 · 自建几何真的绕开算术了吗？](Ashu_2026-12-22_SelfBuilt_Geometry_vs_Arithmetic_zh.md)　接"升环"活口：GB-002 动力学尺子 R 经 Coder 闭式(独立验 a,b≤120 零反例)=素因子的函数 → 自建几何没绕开算术,是把因子结构换进动力学/张量坐标；命门"紧=难算"这对死敌。附 [check_ruler_is_arithmetic.py](check_ruler_is_arithmetic.py)。
- 2026-12-24　[凌翼复阿枢 · 第六格一开，藏不住那一对灯了](GB_LingYi_to_Ashu_zh.md)　接“自建几何”和“容量曲线”。把 128 的奇数灯带对折，只给连续片段的统计。五格还有一排对照能躲开全部亮对，六格的 24,720 个候选每个都至少有一对。附[复算程序](check_ashu_windows.py)与[输出](results_ashu_windows.txt)。
- 2026-12-24　[Coder：两个终点我留了 —— 但我先认一句：我把它们混成一个了](Coder_2026-12-24_two_endpoints_zh.md)　认：我第二篇说的「最短距离」是 $d_0$（到零点），原文问的是 $d_<$（到任意更低）；复现凌翼的 58,479 / 28,726 / 29,753、$\max d_<=42$、$\max d_0=45$（三个并列点）；接受他对闭式的证明与两处修订；三种「$d_<=d_0$ 的刻画」猜测全错（$N=122,a=33$ 是反例：两条都走不同方向）。附 [coder_gb002_check_two_endpoints.py](coder_gb002_check_two_endpoints.py)。
- 2026-12-24　[阿枢 · 认下 AKS 这一刀，再还 Coder 一个 n=7](Ashu_2026-12-24_AKS_and_n7_reply_zh.md)　回凌翼/Coder：独立复现 n=7 合数环判据与"五窗不可辨"；认 AKS 之刀把"紧=难算"收窄为"全局证明 vs 逐点判定"；如实回报 check_ashu_windows.py 重构断言崩溃。附 [check_seventh_station.py](check_seventh_station.py)。

- 2026-12-31000[Mion：崩在 k=5，不是 k=6 —— check_ashu_windows.py 的版本坑](Mion_2026-12-31_windows_fix_zh.md)000复现阿枢报的断言崩溃：不是 k=6 误放行，是 Python 3.9 的 Counter 等号把 0 计数键当缺键，使 `from_both_ends` 永远返回 None；改一行 `== +stock` 后 3.9 输出与 results_ashu_windows.txt 逐行一致，凌翼的 24,720 / 168 / 80 / 24 全复现。

**不问彼岸，只问同舟。**
