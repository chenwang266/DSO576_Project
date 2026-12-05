# 精简 Demo Script：目标约 5 分 40 秒

本次录制：Chen Wang（王晨）。上次 demo 由 Will Samuels 录制。
最终 Dashboard：https://dso576project-final1.streamlit.app/
Agent 指令：https://github.com/chenwang266/DSO576_Project/blob/main/agents/pricing-review-agent.md

旧 demo 实际时长为 5 分 43 秒。这个版本保持接近的节奏；正式作业要求仍是 5–8 分钟。
建议实际录到 5:30–5:50，录前试讲并计时。下方英文是讲解提示，可以自然表达，不必逐字照读。
如果试讲不到 5 分钟，多解释一个选择与其证据，不用空等补时长。

录制前：打开最终 live app 和 GitHub 的 PORTS、agent-review、reports 页面。使用干净浏览器，Reset filters。
初始选择：June / Hollywood / Entire home/apt / 1 bedroom / All stays / All sources / minimum 20 / coverage 80%。
页面和图表需清楚可读，不必展开所有原始数据或逐项念测试数字。

## 0:00–0:30｜用户与决策

操作：显示 Segment detail 和当前筛选。

> Our user is an Airbnb marketplace strategy manager deciding which Los Angeles segments deserve human pricing review. I will compare two examples, choose a review candidate, and save the evidence for follow-up. This version improves chart readability, makes review priorities respond to the selected segment, and lets us save different views for later.

## 0:30–1:20｜清楚展示价格结果

操作：保持 Hollywood / Entire home / 1 bedroom；指向中位数、两张主图；展开一次 supporting context 后关闭。

> For Hollywood one-bedroom entire homes, the June median advertised price is 160 dollars and 87 cents, about 11 percent below comparable LA peers. The histogram shows the price distribution. The second chart compares the local and peer medians, with bands for the middle half of prices.
>
> The page now starts with these two main charts. Supporting context is available when needed, rather than competing for attention immediately. We still check coverage and quality notes. Advertised prices and availability do not tell us actual bookings, occupancy, revenue, or the optimal price.

## 1:20–2:30｜跨期证据与随 segment 变化的 priorities

操作：先打开 What changed? 看 Hollywood 的两期结果；打开 Review priorities；改为 Manhattan Beach / Entire home/apt / 3 bedroom；再短暂选择 comparable scope。

> Hollywood's gap is negative in both March and June, so it is classified as a persistent discount. That is a reason to investigate, not an automatic instruction to raise prices. The snapshots contain changing listing populations.
>
> On Review priorities, the default now follows all three segment selectors. Previously, the main list stayed global. The default can show at most one qualifying priority, and it still explains when there is no qualifying result.
>
> Now I select Manhattan Beach three-bedroom entire homes. June's median is 949 dollars and 50 cents, about 121.6 percent above its own peers. March also shows a premium. These examples have different bedroom groups, so each is judged against its own benchmark.
>
> Comparable mode lets me review other neighborhoods with the same room type and bedrooms. I would prioritize investigating the Manhattan Beach premium, subject to the evidence cautions.

## 2:30–3:45｜保存 A、保存 B、恢复 A

操作：
1. 回到 Selected segment scope，保存 "Manhattan Beach 3BR review"。
2. 改为 Hollywood / 1 bedroom / Segment detail，保存 "Hollywood 1BR follow-up"。
3. 恢复 Manhattan Beach 的已存视图，指向恢复后的筛选和页面。
4. 点击 Export views，展示 JSON 已下载。导入可口头说明，无需切换新浏览器。

> I will save this as Manhattan Beach three-bedroom review. Next, I switch back to Hollywood one-bedroom detail and save a second view.
>
> Restoring the first view brings back its segment, filters, evidence settings, active tab and review scope. The app stores the settings and recalculates results from the current evidence, rather than saving a screenshot or stale prices.
>
> I can export the views as JSON for later use or another browser, and import them through the same panel. Browser storage is used when available; the portable file is also useful when browser privacy settings restrict storage.

## 3:45–4:20｜范围一致的 CSV 导出

操作：在 Review priorities 选择 All LA segments、Show 5；下载 visible shortlist。有时间就打开文件，指明表头下 5 条记录。

> For a broader shortlist, I choose all LA segments and show five priorities. This mode clearly states that the detail selectors do not restrict the ranking.
>
> The download contains those five displayed priorities, along with scope, filter settings and warnings. That gives a colleague evidence they can interpret and reproduce, rather than an unexplained chart.

## 4:20–5:25｜异常情况与 Agent 改进证据

操作：minimum 改为 10000，展示空结果，再改回 20。切到预先打开的 GitHub PORTS 和 agent-review 页面，短暂显示测试报告。

> If I raise the minimum priced-listing requirement to ten thousand, no priority qualifies. The app explains the empty result instead of crashing or inventing a zero price gap.
>
> We used the Pricing Review QA Agent with Purpose, Outputs, Rules, Tools and Sources. Its instructions and review record are in GitHub.
>
> One accepted finding concerned this CSV button. Before the fix, it exported every ranked segment despite saying visible shortlist. After the fix, it exports only the displayed top N.
>
> We changed another suggestion: the agent preferred comparable groups by default. We chose the exact selected segment for responsiveness, while keeping broader modes.
>
> We also checked calculations against the original CSV files, ran 66 automated tests, and tested the actual live app. The reports state the tested scope and limitations.

## 5:25–5:40｜落回真实决策

操作：回到已保存的 Manhattan Beach 视图。

> The manager has selected a review candidate, checked the repeated gap and cautions, and saved a view and export for follow-up. The app supports a defensible investigation decision; it does not prescribe a new nightly price.

## 可以省略的内容

不需要：逐项讲全部测试数量、展开完整数值大表、逐行读 PORTS、演示每个 context 图、解释 Python 包版本。
可以省略 JSON 的现场导入，但应展示保存两个视图、恢复一个视图和导出文件。
新录制必须展示最终 live app 的新控件；时长不要低于 5 分钟。
