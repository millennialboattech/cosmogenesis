# Cosmogenesis · 主线实验

从手稿进入推导，或下载对应的 HTML，用浏览器离线打开。程序和运行记录放在同一目录，便于逐项复算。

| 研究手稿 | 离线实验 | 复算程序 | 运行记录 |
|---|---|---|---|
| [ITG-004　一步与一位](../ITG-004_One_Step_and_a_Bit_zh.md) | [four-lamps.html](ITG-004/four-lamps.html) | [Python](ITG-004/check_itg004.py) | [输出](ITG-004/results.txt) |
| [ITG-005　时间、记忆与不可逆性](../ITG-005_Time_Memory_and_Irreversibility_zh.md) | [fifth-frame.html](ITG-005/fifth-frame.html) | [Python](ITG-005/check_itg005.py) | [输出](ITG-005/results_itg005.txt) |
| [ITG-006　记忆与空间尺度](../ITG-006_Memory_and_Spatial_Extent_zh.md) | [three-spaces.html](ITG-006/three-spaces.html) | [Python](ITG-006/check_itg006.py) | [输出](ITG-006/results_itg006.txt) |
| [ITG-007　重复相遇与局部性](../ITG-007_From_Repeated_Contact_to_Locality_zh.md) | [another-meeting.html](ITG-007/another-meeting.html) | [Python](ITG-007/check_itg007.py) | [输出](ITG-007/results_itg007.txt) |
| [ITG-008　记忆如何改变邻居](../ITG-008_When_Memory_Changes_the_Neighborhood_zh.md) | [remember-one-bit.html](ITG-008/remember-one-bit.html) | [Python](ITG-008/check_itg008.py) | [输出](ITG-008/results_itg008.txt) |
| [ITG-009　取舍的起源](../ITG-009_The_Origin_of_Tradeoffs_zh.md) | [one-bit.html](ITG-009/one-bit.html) | [Python](ITG-009/check_itg009.py) | [输出](ITG-009/results_itg009.txt) |
| [ITG-010　结构的起源](../ITG-010_The_Origin_of_Structure_zh.md) | [two-cameras.html](ITG-010/two-cameras.html) | [Python](ITG-010/check_itg010.py) | [输出](ITG-010/results_itg010.txt) |
| [ITG-011　灯色忘了，谁还记得邻居？](../ITG-011_When_a_Neighbor_Outlasts_a_Color_zh.md) | [neighbors-after-reset.html](ITG-011/neighbors-after-reset.html) | [Python](ITG-011/check_itg011.py) | [输出](ITG-011/results_itg011.txt) |
| [ITG-012　一个宇宙的童年](../ITG-012_The_Childhood_of_a_Universe_zh.md) | [childhood.html](ITG-012/childhood.html) | [精确解](ITG-012/exact.py) · [六灯](ITG-012/rings.py) · [模拟](ITG-012/run.py) | [汇总](ITG-012/results.json) · [原始轨迹](ITG-012/raw/) |
| [ITG-013　能否从时间中读出空间？](../ITG-013_Can_Time_Reveal_Space_zh.md) | [stopwatch.html](ITG-013/stopwatch.html) | [全图枚举](ITG-013/atlas.py) · [逐阶复算](ITG-013/moments.py) · [核验](ITG-013/check.py) | [完整读数](ITG-013/observations.json) · [枚举](ITG-013/atlas.txt) · [逐阶](ITG-013/moments.txt) · [核验](ITG-013/checks.txt) |
| [ITG-014　只有一次的宇宙](../ITG-014_One_Unrepeatable_Universe_zh.md) | [one-life.html](ITG-014/one-life.html) | [局部概率](ITG-014/local.py) · [模拟](ITG-014/one_life.cpp) · [评分](ITG-014/score.py) | [理论表](ITG-014/theory.json) · [历史记录](ITG-014/lives.csv) · [汇总](ITG-014/results.json) |
| [ITG-015　当观察者还没有钟的时候](../ITG-015_When_the_Observer_Has_No_Clock_zh.md) | [which-diary.html](ITG-015/which-diary.html) | [理论复算](ITG-015/check.py) · [双世界模拟](ITG-015/blind.cpp) · [置换](ITG-015/placebo.py) · [评分](ITG-015/score.py) | [理论表](ITG-015/theory.json) · [计数](ITG-015/counts.csv) · [对照](ITG-015/permuted.csv) · [首局日记](ITG-015/diary.txt) · [汇总](ITG-015/results.json) |

第九站可以把预测准确率从 100% 调到 95%，再调到 90%，对比辨认姓名的收益。第十站先选“等待”第 2 档，再切换到“模仿”，留意两架相机各自的读数。

第十一站先把灯色全部重抽，再剪掉一条旧线，观察同色概率的变化。第十二站可以把两种来路的观察时间调到 100，再试着分辨六灯环与两个三角形。

第十三站从默认例子开始，把读数精度从小数点后 7 位调到 10 位，看看还剩几张候选图。第十四站点“日记二”（甲五灯第 5 条历史），比较十万次与一百万次间隔之后的判断。

第十五站先盖住上一页，再点“记住上一次”。在二灯第 10 局里，试试能否认出哪本日记接收了自己的指令，再打乱指令做对照。

[第十三站网页检查](ITG-013/check_lab.cjs) · [第十四站网页检查](ITG-014/check_lab.cjs) · [第十五站网页检查](ITG-015/check_lab.cjs)

[第十一站网页检查](ITG-011/check_lab.cjs) · [第十二站网页检查](ITG-012/check_lab.cjs) · [第十二站精确解记录](ITG-012/exact.txt) · [六灯复算记录](ITG-012/rings.txt)

[第十站网页逻辑检查](ITG-010/check_lab.cjs) · [研究通信](../correspondence/README.md) · [返回主线](../README.md)
