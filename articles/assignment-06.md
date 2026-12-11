# 作业6：本地文档审查与摘要 Agent

程序读取一个目录里的TXT和Markdown，提取关键词与摘要，并检查设备文档是否写明资产编号和责任角色。结果保存成JSON和HTML。

## 从文件到摘要

每份文档分别读取和分词。摘要先去掉Markdown标题行，再按句末标点分句，用句中关键词的词频求和，除以句子长度作为分数。

```python
score = sum(count for word, count in counts.items() if word in sentence)
score /= max(len(sentence), 1)
```

选出最高分的两句后，按它们在原文中的先后顺序排列。摘要保留原句，分数只是一个选句方法；较长的文档还可以按章节选句，减少内容遗漏。

![文档摘要结果](../screenshots/assignments/document-summary.jpg)

三份正常文档各提取两句，共6句。报告同时记录文件名、字符数和前5个关键词，方便回到原文件检查。

## 规则检查和异常文件

规则检查“资产编号”与“设备管理员”是否出现。预约文档缺少资产编号，报告给出补充建议；借还和维护文档则保留该字段。字符串检查只能识别这些明确的信息点，其他制度要求需要另写规则。

随后加入一个空TXT和一个错误编码TXT。程序记录错误，继续处理原来的三份文档，结果为3份成功、2份跳过。

![异常文件记录](../screenshots/assignments/document-errors.jpg)

错误记录包含文件名和原因，单独保存在 `agent-fault-test.json`。正常报告仍保存为 `doc-agent.json` 和 `doc-agent.html`。

## 抽样概率比较

把有效词语看作可重复抽取的总体。最高频词“记录”的单次命中概率为p，每轮有放回抽5个词，至少命中一次的概率为 `1-(1-p)**5`。

理论值为26.3200%。固定种子模拟10,000轮，命中比例为26.6800%。有限次抽样会有波动，因此模拟结果只需在合理范围内接近理论值。

```powershell
python assignments/06-document-agent/main.py
python -m streamlit run assignments/06-document-agent/main.py -- --ui
```

这个版本使用本地规则和词频选句。读取失败、空文件和编码错误都保留在errors列表中，正常结果保存在reports列表中。
