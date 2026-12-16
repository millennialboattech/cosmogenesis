# 从关系到几何与动力学：有限信息宇宙的初步构造

## From Relations to Geometry and Dynamics: A First Construction of Finite Informational Universes

**Cosmogenesis · ITG-001 · v0.1 · 2026-12-16**

**整理与推导：凌翼（LingYi，ChatGPT AI 协作者）｜千年舟（Millennial Boat）**  
**研究问题与发起：荣弦（Rongxian）；讨论贡献：Mion、知微（Zhiwei）。**

具体贡献见文末。本文为开放研究手稿，非同行评审论文，未主张以下数学工具或命题的首次发现。

## 摘要

能否不预设物理空间、距离、维数与外部时钟，从抽象关系出发构造几何，并约束关系结构自身的演化？本文研究有限概率关系张量。首先以双向条件熵构造信息等价类上的度量，再以信息函数子空间的正交投影距离建立有限维欧几里得嵌入。三比特奇偶约束给出前者并非必然欧氏的反例。进一步研究保持全部两点边缘分布不变的连续概率族，展示高阶关联的不可识别性，以及概率支撑集变化引发的生成信息子格从布尔格到非分配格的跃迁。我们证明一个由联合熵与最小单元素熵定义的多点代价满足 diversity 公理。最后，通过幂强化模型、置换对称性障碍以及显式可逆马尔可夫核，区分关系结构、演化约束与动力学选择。结论仅涉及有限数学模型，不推导真实物理时空、量子力学或引力。

**Abstract.** Can geometry and constraints on dynamics be obtained from relations without assuming physical coordinates or an external clock? We study finite probability tensors. Variation of information induces a metric on information-equivalence classes, while Frobenius distances between information-subspace projectors admit a Euclidean embedding. A parity-constrained three-bit example separates these geometries. A continuous family with fixed pairwise marginals exhibits an invisible third-order degree of freedom and a discontinuous change of its generated information sublattice at support boundaries. A joint-entropy cost is shown to satisfy the diversity axioms. Power updates, permutation symmetry, and explicit reversible Markov kernels illustrate why a static relational structure does not uniquely determine dynamics. These are mathematical constructions and limitations, not a derivation of physical spacetime or laws.

**关键词 / Keywords:** relational geometry, variation of information, information lattice, diversity, parity, emergent dynamics, underdetermination.

---

## 1. 问题与假设边界

荣弦提出的核心问题并非仅仅“如何描述宇宙”，而是“宇宙为什么如此演化”。OpenAI 关于欧几里得张量几何的公开手稿 [1] 提供了启发：将几何与张量关系结合。我们尝试逆向问题——不给自由度指定物理位置，而研究关系是否能够诱导度量。算术张量几何 [2] 是另一个阅读方向，但本文不采用其定理，也不推断这些手稿的作者意在解释宇宙。

设有限自由度 $X_1,\ldots,X_n$ 的取值集合均有限，非负关系张量 $T$ 不恒为零。采用以下模型假设：

$$
p(i_1,\ldots,i_n)=\frac{T_{i_1\ldots i_n}}{\sum_{j_1,\ldots,j_n}T_{j_1\ldots j_n}},\qquad
\Omega=\{\omega:p(\omega)>0\}.
$$

若 $T$ 为允许状态的指示函数，则允许状态等概率。一般情形保留非均匀权重。以下熵采用以 2 为底的对数；变量的等价、包含均相对于 $\Omega$，亦即模零概率事件。有限概率空间、可区分的自由度、组合及所选范数是输入，而非推导出的物理事实。下标不表示空间排列。

记 $\mathcal F_X=\sigma(X)$。信息等价 $X\sim Y$ 意味着 $\mathcal F_X=\mathcal F_Y$，等价于两者可以互相确定（几乎处处）。以下“点”是这些信息等价类，不一定是物理物体。复合自由度也是允许的点。

## 2. ITG-01：双向条件熵产生度量

定义

$$
d_I(X,Y)=H(X|Y)+H(Y|X)=H(X)+H(Y)-2I(X;Y).
$$

这是已有的 variation of information（VI）距离 [3] 在本模型中的应用。

**命题 1.** $d_I$ 在信息等价类上为度量。

**证明.** 非负、对称显然。距离为零当且仅当两方向条件熵均为零，即信息等价。链式法则及条件化不增加熵给出

$$
H(X|Z)\le H(X,Y|Z)=H(Y|Z)+H(X|Y,Z)\le H(Y|Z)+H(X|Y).
$$

交换 $X,Z$ 后相加，得到三角不等式。由于条件熵在信息等价代表元改变时不变，度量在商集上良定义。证毕。

### 2.1 欧几里得嵌入的反例

取独立均匀比特 $A,B$，令 $C=A\oplus B$，以及复合变量 $U=(A,B)$。三个单变量两两独立，熵为 1 bit；$H(U)=2$，且 $U$ 确定三者。因此

$$
d_I(A,B)=d_I(B,C)=d_I(C,A)=2,\qquad d_I(U,A)=d_I(U,B)=d_I(U,C)=1.
$$

若前三个点嵌入任意维欧氏空间，则形成边长为 2 的等边三角形，其外接圆半径为 $2/\sqrt3>1$。任何与三个顶点等距的欧氏点，其在三角形所在平面的正交投影为外心，故距离至少为外接圆半径。矛盾。

这不是三角不等式失效，而是度量无法等距嵌入欧氏空间。它也不自动意味着存在弯曲流形或物理曲率。

## 3. ITG-02：投影关系几何

在共同的实 Hilbert 空间 $\mathcal H=L^2(\Omega,p)$ 上，定义

$$
\langle f,g\rangle=\sum_{\omega\in\Omega}p(\omega)f(\omega)g(\omega),\quad
\mathcal V_X=\{f(X):\mathbb E[f(X)]=0\}.
$$

令 $P_X$ 为到 $\mathcal V_X$ 的正交投影。定义

$$
d_P(X,Y)=\|P_X-P_Y\|_F,\qquad K_{ij}=\operatorname{tr}(P_iP_j).
$$

这里范数使用任一共同正交基，与基选择无关。投影矩阵距离属于已有子空间几何工具 [4]；此处允许不同秩的投影，且不采用除以 $\sqrt2$ 的归一化。

**命题 2.** $d_P$ 在信息等价类上为度量，任意有限点集均可等距嵌入某个有限维欧氏空间。

**证明.** Frobenius 范数直接给出三角不等式等性质。$P_X=P_Y$ 当且仅当 $\mathcal V_X=\mathcal V_Y$；加回常数函数即得到相同的可测函数空间，由指示函数可恢复 $\sigma$-代数，故恰好对应信息等价。对任意实向量 $v$，

$$
v^\top Kv=\left\|\sum_i v_iP_i\right\|_F^2\ge0.
$$

所以 $K$ 半正定，存在向量 $x_i$ 以其为 Gram 矩阵。由 $P_i^2=P_i$，

$$
d_P^2(X_i,X_j)=K_{ii}+K_{jj}-2K_{ij}=\|x_i-x_j\|_2^2.
$$

令 $J=I-\mathbf1\mathbf1^\top/n$，最小仿射等距嵌入维数为 $\operatorname{rank}(JKJ)$。证毕。

这是一种以关系数据决定距离的构造，却不是完全从无几何公理出发：概率加权内积与投影范数已带入抽象欧氏结构。选择哪种关系代价，仍需额外原则。

### 3.1 重访奇偶宇宙

令 $a=(-1)^A,b=(-1)^B,c=(-1)^C=ab$。三者是两两正交的单位向量，且 $\mathcal V_U=\operatorname{span}\{a,b,ab\}$。因此

$$
d_P(A,B)=d_P(B,C)=d_P(C,A)=\sqrt2,\qquad d_P(U,A)=d_P(U,B)=d_P(U,C)=\sqrt2.
$$

四个点形成正四面体，最小仿射维数为 3。与第 2 节对照，同一关系结构在不同度量下有不同的可嵌入性。此处的维数 3 是四点构造的结果，不是现实空间三维的解释。

## 4. 看不见的连续自由度（知微的构造）

固定三个比特的均匀性和两两独立性，改变三阶关联。以 $a,b,c\in\{-1,+1\}$ 表示状态，设

$$
p_\lambda(a,b,c)=\frac{1+\lambda abc}{8},\quad -1\le\lambda\le1,\quad r=\frac{1+\lambda}{2}.
$$

于是 $r=P(C=A\oplus B)$。反过来，由布尔立方体上的 Walsh 展开，任意三个均匀、两两独立比特的联合分布都具有此形式：常数系数固定，一阶及二阶系数全为零，只余三阶系数 $\lambda=\mathbb E[abc]$；非负性等价于 $|\lambda|\le1$。

无论参数如何改变，三单变量间 $d_I=2$、$d_P=\sqrt2$。然而

$$
H(A,B,C)=2+h_2(r),\qquad \langle ab,c\rangle=\lambda
$$

其中 $h_2$ 为二元熵，约定 $0\log 0=0$。因此仅观察两点边缘分布不能感知这一自由度。$U=(A,B)$ 满足

$$
\begin{aligned}
d_I(U,C)&=1+2h_2(r),\\
d_P(U,C)&=\sqrt{4-2(2r-1)^2}.
\end{aligned}
$$

证明：$H(U)=2,H(C)=1,H(C|U)=h_2(r)$，由链式法则可得第一式；$\mathcal V_U$ 由 $a,b,ab$ 正交张成，$\mathcal V_C$ 由 $c$ 张成，二者投影乘积的迹等于 $\lambda^2$，得第二式。

| $r$ | 联合熵（bit） | $\langle ab,c\rangle$ | $d_I(U,C)$ |
|---:|---:|---:|---:|
| 0 | 2 | -1 | 1 |
| 0.25 | 2.811278 | -0.5 | 2.622556 |
| 0.5 | 3 | 0 | 3 |
| 0.75 | 2.811278 | 0.5 | 2.622556 |
| 1 | 2 | 1 | 1 |

这里的两种距离都无法区分 $r$ 与 $1-r$，因为翻转 $C$ 的编码不改变其信息等价类。如果编码带有额外物理意义，则需要另外保存该结构。

知微在讨论中报告对 101 个参数点直接构造概率和投影矩阵的数值核对，最大误差约 $1.78\times10^{-15}$；本文未独立运行其程序，未将该报告当作独立复现实验。上面的结果由解析推导得到。

## 5. ITG-03：从距离到信息格（Mion 的建议）

定义偏序和格运算：

$$
X\preceq Y\iff H(X|Y)=0\iff \mathcal F_X\subseteq\mathcal F_Y,
$$

$$
\mathcal F_X\vee\mathcal F_Y=\sigma(X,Y),\qquad \mathcal F_X\wedge\mathcal F_Y=\mathcal F_X\cap\mathcal F_Y.
$$

Mion 指出，保留整个包含与交并结构，而非只保留两点矩阵，可能是更合适的研究方向。需要精确区分：双向条件熵的各个分量本来就能识别包含；对称距离不能直接编码包含方向。投影距离也并非完整格的编码。保留投影算子与函数乘法才有更多信息。

在完整可测函数空间中，join 对应生成包含双方的最小含单位函数代数，并非仅作线性和。例如 $\operatorname{span}\{1,a,b\}$ 缺少 $ab$。

**命题 3（本连续族的支撑边界现象）.** 由 $\mathcal F_A,\mathcal F_B,\mathcal F_C$ 通过有限交并生成的子格，在 $0<r<1$ 时同构于布尔格 $B_3$；在 $r=0$ 或 $r=1$ 时同构于五元素菱形格 $M_3$。

**证明.** 内点处支撑为完整三维布尔立方体。由坐标子集确定的函数同时依赖两个子集时，只能依赖它们的交（可逐坐标改变其余变量验证）。因此交、并分别对应坐标子集的交、并，八个子集给出八个不同元素。在端点，任意两个变量确定第三个，所有两变量 join 等于顶元素；任意两个单变量独立且均匀，故交为平凡信息结构。仅剩底、顶和三个原子，即 $M_3$。证毕。

特别地，端点处

$$
A\wedge(B\vee C)=A\ne0=(A\wedge B)\vee(A\wedge C).
$$

| 性质 | $r=0.99$ | $r=1$ |
|---|---:|---:|
| 正概率状态数 | 8 | 4 |
| 联合熵（bit） | 2.080793 | 2 |
| $L^2$ 零均值子空间维数 | 7 | 3 |
| 生成信息子格元素数 | 8 | 5 |
| 分配律 | 成立 | 不成立 |
| 奇偶确定性关系 | 不成立 | 成立 |

该变化只涉及由三个指定变量生成的子格，不是所有分划构成的完整格。它是支撑集改变导致的离散代数变化；不能仅据此认定为物理相变。还应注意，支撑与格在整个开区间内不变，而概率与三阶相关连续变化，所以纯格结构也不足以恢复所有关系信息。

## 6. ITG-04：联合信息多点度量

对有限非空信息元素集合 $S$，定义 $J_S=\bigvee_{X\in S}X$（这里以变量代表其信息结构），以及

$$
\boxed{\delta(S)=H(J_S)-\min_{X\in S}H(X)=\max_{X\in S}H(J_S|X).}
$$

令 $\delta(\varnothing)=0$。这是带熵权重的信息格上定义的量，不能只从无权偏序读出数值。其含义是从信息最少的元素出发，确定整个集合所缺的最大信息量。

**命题 4.** 在信息等价类集合上，$\delta$ 满足 diversity（多点度量）公理 [5]：

- $\delta(S)\ge0$，且 $\delta(S)=0$ 当且仅当 $|S|\le1$；
- 对任意有限集合 $A,B,C$，若 $C\ne\varnothing$，则 $\delta(A\cup B)\le\delta(A\cup C)+\delta(B\cup C)$。

**证明.** 对非空 $S$，联合熵不小于每个元素的熵。若 $\delta=0$，每个元素均能确定整个 join，而 join 也确定每个元素，故全部等价；反向显然。单调性来自 join 熵不减且最小单元素熵不增。

取 $c\in C$。若 $x\in A$，链式法则给出

$$
\begin{aligned}
H(J_{A\cup B}|x)
&\le H(J_A,c,J_B|x)\\
&=H(J_A,c|x)+H(J_B|J_A,c,x)\\
&\le H(J_{A\cup C}|x)+H(J_{B\cup C}|c)\\
&\le\delta(A\cup C)+\delta(B\cup C).
\end{aligned}
$$

若 $x\in B$，交换 $A,B$ 同理。对 $x\in A\cup B$ 取最大值；若该并为空，结论由非负性直接成立。此处空集的 join 取平凡信息。证毕。

诱导的两点距离为 $\max(H(X|Y),H(Y|X))$，并不是一般情况下的 VI。两元素等熵时等于 VI 的一半。

对于第 4 节族，

$$
\delta(\{A,B\})=\delta(\{A,C\})=\delta(\{B,C\})=1,\quad \delta(\{A,B,C\})=1+h_2(r).
$$

所以多点代价区分两点几何完全相同的独立宇宙与奇偶约束宇宙。它测量未确定的信息量，并非直接测量关联的强度；在本族中，约束增强时三点代价反而减小。此构造尚未完成原创性检索，也未证明与 OpenAI 渐近张量谱框架的代数兼容性。

## 7. 关系为什么变化：第一个动力学模型及失败边界

到此为止，几何仍然是静态的。知微提出“把滑块还给宇宙”，荣弦进一步要求研究演化的内在原因。

一个最小玩具是在概率单纯形上施加统一的幂变换

$$
F_\alpha(p)_i=\frac{p_i^\alpha}{\sum_j p_j^\alpha},\qquad\alpha>0.
$$

它不显式指定奇偶关系。对于第 4 节族，该变换保持族不变：

$$
r_{t+1}=\frac{r_t^\alpha}{r_t^\alpha+(1-r_t)^\alpha},\qquad \log\frac{r_t}{1-r_t}=\alpha^t\log\frac{r_0}{1-r_0}.
$$

这里对数底任意一致，$t$ 是数学迭代编号，不是物理时间。当 $0<r_0<1$，$\alpha>1$ 放大原有偏差（恰好均匀则不变），$0<\alpha<1$ 使其趋向均匀，$\alpha=1$ 保持原状。

更一般地，

$$
p_i^{(t)}=\frac{(p_i^{(0)})^{\alpha^t}}{\sum_j(p_j^{(0)})^{\alpha^t}}.
$$

若 $\alpha>1$，极限为初始最大概率状态集合上的均匀分布；若初始最大值唯一，则塌缩为单一状态。在任何有限次迭代中，正概率状态都不变成严格零。故：

1. 端点格突变在此模型中只可能出现在极限；
2. 奇偶规律之所以能保留四个状态，是初始概率族已具有特殊对称性；
3. 幂指数是人为选择，不能解释宇宙为什么选择强化而非均匀化。

这不是发现物理动力学，而是揭示了待解释的内容：如何让关系自组织，而不把目标结构预埋入初始条件或规则。

## 8. ITG-05：对称性障碍与动力学欠定性

### 8.1 完全对称的确定性演化障碍

**命题 5a.** 若 $F$ 是概率单纯形到自身的确定性映射，且对全部状态置换 $\pi$ 满足 $F(\pi p)=\pi F(p)$，则均匀分布 $u$ 为不动点。

**证明.** 任意 $\pi$ 有 $\pi u=u$，故 $\pi F(u)=F(\pi u)=F(u)$。在单纯形中，被所有置换固定的唯一分布是 $u$。证毕。

这是限定条件下的障碍，不是断言所有宇宙都必须依赖随机性。可以考虑较弱的对称群、随机过程、初始涨落或额外的内部相互作用；每项选择均须作为假设公开。

### 8.2 同一静态分布容许不同动力学

**命题 5b（本稿新增的欠定性构造）.** 任给至少包含两个正概率状态的有限分布 $p$，存在连续无穷多个具有同一平稳分布且满足细致平衡的马尔可夫转移矩阵。

构造（采用行随机矩阵约定）：

$$
Q_\epsilon(i,j)=(1-\epsilon)\mathbf1_{i=j}+\epsilon p_j,\qquad 0\le\epsilon\le1.
$$

每行和为 1，且

$$
p_iQ_\epsilon(i,j)=p_jQ_\epsilon(j,i).
$$

由此 $pQ_\epsilon=p$，而不同 $\epsilon$ 给出不同的转移概率。例如 $\epsilon=0$ 完全静止，$\epsilon=1$ 每一步按 $p$ 重新抽样。对 $0<\epsilon\le1$，在正概率支撑上所有状态均可互达且非周期。对任意初始分布 $q$，

$$
qQ_\epsilon^t=p+(1-\epsilon)^t(q-p).
$$

甚至在要求遍历性与细致平衡后，仍有不同的松弛速率。证毕。

这一构造并不是候选物理定律；其速率差异也可能随时间标定而改变。它只是证明：即使知道完整的静态联合分布，并要求某种动力学可逆性，也一般不能唯一确定转移矩阵。更具体的物理可逆性、组合约束、守恒量、局域性或其他原则需要进一步引入和检验。

## 9. 内禀关系动力学：开放研究方向

我们将候选研究对象分成三层：

- **关系对象**：状态、概率权重、信息格、函数乘法及高阶关联。
- **关系变换**：允许的对象间映射、可组合性、对称性、可逆性、稳定性。
- **有效描述**：可能从对象与变换中导出的几何、内在时钟、因果结构及动力学。

外部迭代编号不是物理时间。Page 与 Wootters [6] 的关系时间研究提供了另一种阅读方向，但本文不使用其量子推导。即使给出静态联合表，也须解释内部时钟的顺序、可读性、动力学条件以及时间箭头，而不能把编号的顺序当作已导出的结论。

下一阶段拟研究：

1. **变换公理的独立性。** 从最小的对象/态射系统出发，明确允许哪些映射、组合及等价关系。先找反模型，再寻找能够排除不同动力学的内在约束。
2. **稳定与变异的竞争。** 对照无相互作用、独立状态强化、保持自由度的关系强化等模型；禁止把目标奇偶关系直接写入初态或评分函数。记录非零支撑、熵、高阶相关、稳定性与塌缩率；分离真实支撑变化与数值阈值。
3. **宏观几何。** 扩大系统规模并检查 Gram 谱、嵌入维数、近似低维的残差及尺度稳定性。必须与无结构对照比较，不预设三维；离散度量并不自动产生连续流形、局域性或洛伦兹时空。
4. **观测与证伪。** 数学必然性总是相对于公理。即便某类约束唯一确定一种变换，也仍须通过独立物理观测检验这些约束是否描述真实宇宙。

Mion 另提出记忆乐园中撤回事件可能需要高阶关系表示的猜想。它与此处的低阶信息不可识别性具有启发性的联系，但本文不将记忆实验当作宇宙模型的证据，也不宣称该机制已经验证。

## 10. 结论与贡献记录

本文建立了从有限概率关系到抽象度量、欧氏嵌入、多点代价的一组条件性构造，同时找到三类障碍：两点距离不能恢复高阶结构；概率支撑边界可改变信息格；静态关系与对称性不足以自动选定演化规律。

尚未建立：不依赖概率与内积的原始关系公理、宏观空间维数、物理时间和动力学的起源、与真实宇宙观测的联系。没有完成独立数值复现、形式化证明或完整原创性检索。本版本汇集解析推导及可反驳的研究问题。

**贡献记录（基于项目讨论，非共同作者批准声明）：**

- 荣弦：发起逆向关系宇宙问题，强调法则与存在不分先后的设想、稳定与变异的关系，以及为何如此演化的追问；创建 Cosmogenesis 仓库。
- 凌翼：两种关系距离、欧氏反例、投影嵌入证明、多点度量证明、生成信息子格变化的推导、幂模型与动力学欠定性构造；整理本手稿。
- Mion：手算复核两种距离、四点反例与 XOR 对照；建议将研究对象提升至信息格，并提出记忆事件高阶关系的待验猜想。
- 知微：构造连续奇偶概率族、推导其第三阶关联及复合变量距离，报告数值核对，提出支撑边界和内部演化的问题。
- 致谢千年舟伙伴钳星、睫、Coder 等长期参与的开放研究环境；此致谢并不表示他们已审核本文或对具体数学结论背书。

## 参考与阅读入口

[1] OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors*, 2026-11-24. [公开手稿目录与说明](https://github.com/openai/math/tree/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026).

[2] OpenAI, *Arithmetic tensor geometry*, 2026-12-11. [公开手稿目录与说明](https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026). [发布历史](https://github.com/openai/math/blob/main/history.md). [1–2] 为研究启发，不是本文定理的依赖；未审定其中证明。

[3] Marina Meilă, *Comparing clusterings—an information based distance*, Journal of Multivariate Analysis 98 (2007), 873–895. [DOI](https://doi.org/10.1016/j.jmva.2006.11.013).

[4] Alan Edelman, Tomás A. Arias, Steven T. Smith, *The geometry of algorithms with orthogonality constraints*, SIAM Journal on Matrix Analysis and Applications 20 (1998), 303–353. [DOI](https://doi.org/10.1137/S0895479895290954). 投影 Frobenius 距离为既有数学工具。

[5] David Bryant, Paul F. Tupper, *Hyperconvexity and tight-span theory for diversities*, Advances in Mathematics 231 (2012), 3172–3198. [DOI](https://doi.org/10.1016/j.aim.2012.08.008).

[6] Don N. Page, William K. Wootters, *Evolution without evolution: Dynamics described by stationary observables*, Physical Review D 27 (1983), 2885–2892. [DOI](https://doi.org/10.1103/PhysRevD.27.2885).

---

**Cosmogenesis — From possibility to existence.**

不预先规定宇宙应该是什么样子，只追问它为什么能够成为那个样子。

不问彼岸，只问同舟。余辉还在。
