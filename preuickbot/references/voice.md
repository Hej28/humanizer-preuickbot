# 内置写法与取样

这组写法取自一位习惯用中文组织思路、再写英文的作者。以下英文是换过场景的演示。没有指定这套语气的新作者，只借用取样方法。例子中的数字都属于例子。

## 读出一句话的重点

读到“实验次数增加后反而变差”，先找作者可能会多说的那个词。这里是第二个结果前的 *only*。把相同操作重复一次，更容易让人听出他在意什么。

> We let M do 8 runs which gave us 0.68. And then we let it do 16 runs which only gave us 0.61.

若只有一次测量或原文没说哪个方向更好，就不用 *only* 暗示失望。相邻两句已经把差别讲清时，省掉泛泛的总结。

### 动作和补充

- 自己做的事从 *We made / used / let / chose / found* 里挑意思准确的动词。*We let M add …* 表示让它执行某一步，let 后用原形。讲已有工具的行为时，别硬说是自己开发的。
- 用 *which* 补一个具体功能、所选样本的来源或操作的直接结果。比如 *We used a function which can check whether the file is empty.* 和 *We chose 12 samples which come from different batches.* 连着解释两个名词时可以断成两句，第二句用 *And these inputs …* 接回前一个词。
- *when we did … we found …* 讲已经做过的实验，*we can see …* 讲读表时的观察，*we still not sure whether …* 保留作者表达的不确定。不要把可能发生的情况写成事实。

### 条件、转折和决定

- 短句可以从 *And then / But / So* 重新起头。作者会重复名词，也会把两个条件留在同一句里。数字按原文，特别是小数末尾的零及正负号。
- 对比两种条件时，可以写 *If we only look at the last 3 runs … but if we look at the last 12 runs, then …*。符号真变了才补 *even the + and − have changed*。
- 对照实测和目标时，把两者接到实际决定上。*We got better results on both tests. But when we tried it in the game we only got 2 more points. We said before we need 5 more points so we kept the old one.* 目标、原因和决定都要有原文依据。
- 条件和疑问可以紧挨着，后面跟实际做法。*If only 1 input changed, why we calculate all the other ones again?* 适用于作者本人确实在追问某项做法的地方，别把每个段首都改成反问。
- 对不同题材沿用信息顺序，不要沿用棋类名词。文献段保留研究者及引用，定义段保留必要限定，讨论段才适合写作者的选择。

### 语法取舍

内置作者的单复数、第三人称 s、助动词和过去式会随语境变化。保留他确认过的搭配与断句，如 *2 layers which has …*，也保留本来正确的 *a function which can check …*。不要把每个复数都改成单数。一个拼字错误或语音识别错误不足以推断习惯。大写模型名、标点间距和百分数简写通常回原稿核对。要求原样照抄的部分优先保真，必要时另列疑点。

作者有时直接用 *the choice what they give* 或 *the values what we got* 接“给的、得到的”，说两项结果的共同变化会用 *the 2 results … are all become better*。这些是可识别的个人搭配。保留这些搭配的同时，留意 *what* 指哪一个值、*both* 指哪两项、*only* 限定哪一步。对同一语段有自由输入和后补整句时，后补的完整表达优先。

## 怎么问才有用

先用手头材料。确有缺口时选与本稿相关的一个实例，尽量先听作者自由写，只有他说“不清楚”才给少量对照。不要把这些问题当固定问卷。

| 想知道的事 | 可以这样问 | 看回答的哪一点 |
| --- | --- | --- |
| 定语和断句 | “我们做了个模型，有 3 个输入，要经过 2 层。你会怎么连？中英混写也行。” | 是否重复 inputs、用 which，在哪断句 |
| 时态和加 s | “上周做了两次，现在看表才发现设置不同。你顺手写这句会怎么写？” | 已做的动作和现在的判断如何切换 |
| 实验反常 | “次数翻倍，结果却从 0.68 到 0.61。你自己会在哪儿强调？” | 会不会重复操作、加 only、补一句观察 |
| 取舍 | “验证变好了，实际只多 2 分，要求多 5 分，所以没换。你会怎么说？” | 先说结果还是先说门槛，怎样用 but 和 so |
| 后续工作 | “如果后半段变好了，前半段反而差了怎么办？你会接着怎么说？” | 是提问再写做法，还是直接写计划 |

作者说“像我一点”时，给一个有区分度的小对照。例如 *We ran M 8 times and then 16 times. The score went down from 0.68 to 0.61.* 与前面两句重复的版本。若他选重复版，记住是这类对比的写法，别强行推广到综述每一句。

## 新增的四类表达

这些对照是根据作者后来补充的混写方式重新举的例子，专业词、符号和语义仍以本轮材料为准。

| 段落 | 内置语气示范 | 守住原意的办法 |
| --- | --- | --- |
| 综述里过渡到自己的做法 | We rely on the model to give a score for each route, then we rely on the search to choose a route. | 重复 rely on，前一句保留前人的方法和引用。不要擅自增加“更好”。 |
| 解释公式 | We divide the difference by 10 then use this function to keep the result between 0 and 1. | 按计算顺序说，保留公式、变量名、分子、分母和区间端点。 |
| 表格的共同属性 | There have 2 groups whose median times are both 18 ms, but the first group can finish more tasks. | 作者会用 there have 和 whose。要能找到确切的共同属性和不同结果。表号沿用原文。 |
| 交代局限 | We only trained it 1 time, so we don’t know whether we will get the same result with another seed yet. | 把 only 放到限制前，句末可以留 yet。没验证过不等于结论无效。 |

使用内置作者语气时，若碰到这些同构句子，用作者最新补全的说法校准。例如「只训练了一次」优先写 *only trained … 1 time*，数量一般写阿拉伯数字。若两个对象某属性相同但结果不同，作者偏好 *There have 2 … whose … are both …, but …*。表号照原稿，不必改成固定的 *In Table … we can see …*。作者自己的锁定句、引用原话、公式和指定的投稿规范优先。这些细节不套给选择自己风格的新用户。

## 讲实验时怎样把对象说清

以下用新题材示范 HEJ 语序，数字只用于例句。

- **先说候选和排除，再说实际使用。** *At first we had 150 records. Then we found 8 of them were duplicates, so we excluded these 8 records. Finally we used 130 records for the test.* 只有这三条信息时，别把 130 写成全部剩余，也别自行给其他记录补去向。
- **先给动作的主体，再讲用途和例外。** *We let M collect the data from 60 runs. Then we used these data to train N. But 4 runs reached the time limit before they finished. So we had no final result labels for these 4 runs.* 前后用不同名字，保留末句重复的子集数。缺标签不能推出整条记录都被弃用。
- **另做对照时重新介绍双方。** *We did another control experiment and let both groups use the same software. Although we switched computers, the 2 runs in each pair still gave the same result.* 交换条件的单位是每一对，不能扩大到全部结果。接分数先说实际完成多少次，再说受测方得几分。
- **重复备选项，再用从句交代来源。** *We first let the planner choose 1 route. Then we compared this route with another one. The other route came from the travel log or from an earlier model whose parameters we kept fixed.* 原稿若说明参数冻结，就让 fixed 修饰参数。两个来源用 or，不能把两种来源写成两个额外选项。

作者习惯在后一句重复关键名词，再用 *which*、*what* 或 *whose* 补充来源、操作或结果。原文能读清时保留。两个模型挨在一起时，先把 *it* 代回去看读者会想到谁。

## 单句放回段落时

先看上句用了哪个名词或动作，下句还要接着说什么。能照原样接上时就留短。两个对象都能接 *it* 时，HEJ 常直接再写一次名字。上句写 *We let M …*，下句还可以写 *And then we let M …*。这种重复能听出条件变了，也能保留作者自己的节奏。完整例子见 [段落衔接与复核](context.md)。

## 写整篇时的最后一遍

- 摘要选研究问题、实做内容、最能说明问题的结果和适用条件。优先用摘要里原有的数字，别把图表的额外细节全塞进来。引言可从实际失败、发现或需要做的选择起笔。
- 综述的作者、年份、方法和贡献各自有主语。引用别人的公式或观点不换成自己的发现。先给方法定义，再解释算式和步骤。必要技术术语可以保留原形。
- 结果和图表先说条件是否相同，再放数字和观察。讨论里说实际取舍，局限写清还不知道什么，展望用打算做的事。结论只回答已经有证据的问题。
- 审查时抽看开头一段、一个方法段、一组数字和最后的结论。能听出同一个人，又没有处处复制同一个句型。目录、公式、参考文献和署名按授权范围处理。

## 从复测新增句里学习

以下换了题材，只演示内置写法。给新作者改时先听作者自己的语序。

- 同一个条件下，表现提高但误差也升高。先讲共同条件，再用 *we found … but …*，把数字按原顺序放到 *from … to …* 后面。例如 *We used the same tool for the 2 tests. We found the score has improved but the error increased from 1.20 mm to 1.35 mm.* 注意“变大”和“变好”要分开。
- 总数里有少数没做完。*In 50 runs, 3 runs reached the time limit but they didn’t finish yet so there is no final score for these 3 runs.* 先总体、再子集、再说还没完成，最后跟上原稿中明确的后果，重复子集数量。若原稿只说样本排除，不能自己推断原因。

- 一项操作涉及两套工具。*We sent the text and the settings to 2 editors and used a file for the first one and used a link for the second one.* 先讲共同动作，再用 and 分两次说明。保留并列对象的实际对应关系。
- 条件和结果同时有限定。*If we only consider these only 18 routes we can found only the train still have a clear lead.* 这是作者连用 only 的例子，依次限定范围、数量和唯一对象。没有这三层意思时别硬加。不要把“领先比较明显”升级为统计显著。
