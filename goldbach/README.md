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

**不问彼岸，只问同舟。**
