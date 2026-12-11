# 作业5：中文分词、词频统计与词云

用设备预约、借还和维护三份文档做中文词频统计，再生成矩形和椭圆两种词云。这里先检查词频表，再看图片，避免词语拆分不对却没有发现。

## 分词前的处理

正文按UTF-8读取，把汉字以外的连续字符替换为空格。标点两侧的文字因此仍有间隔，不会直接连成新的词。

`data/userdict.txt` 包含“设备预约”“预约冲突”“资产编号”等词，`data/stopwords.txt` 保存要过滤的词。jieba分词后，去掉单字和停用词，再交给Counter计数。

```python
clean = re.sub(r'[^\u4e00-\u9fff]+', ' ', text)
words = segmenter.lcut(clean)
counts = Counter(w for w in words if len(w) > 1 and w not in stop)
```

同频词按词语顺序排列。中文图像使用微软雅黑字体，找不到字体时需要先修正路径。

## 词频和词云

![词频统计](../screenshots/assignments/text-wordcloud.jpg)

这批输入过滤后有135次有效词语、67个不同词语。“记录”和“设备预约”各出现8次。完整数据写入CSV，条形图显示前10项，词云使用全部词频。

![两种词云和词频表](../screenshots/assignments/text-wordcloud-details.jpg)

矩形和椭圆词云使用相同计数。椭圆内部的掩膜值为0，外部为255；种子固定为2026，用来重复比较图形排布。字号能表示相对高低，具体次数仍需查看CSV。

## 检查自定义词典

对“发现预约冲突时，设备预约系统应提示可选时段。”进行两次分词。默认词典会拆开“预约冲突”和“设备预约”，加载自定义词典后，这两个词按整体保留。

程序保留两组分词列表，方便直接查看。输入只有标点或过滤后没有词语时，会提示没有有效词语。

## 运行和输出

```powershell
python assignments/05-wordcloud/main.py
python -m streamlit run assignments/05-wordcloud/main.py -- --ui
```

`word-frequency.csv` 保存完整词频，`text-analysis.json` 保存统计数和分词比较，`wordcloud-rectangle.png` 与 `wordcloud.png` 分别是两种词云。CSV使用UTF-8 BOM，便于Excel打开。

检查时重点看领域词是否拆开、停用词是否残留，以及图片是否出现中文方框。高频词能帮助找到文档中反复讨论的内容，具体含义还需要结合原句阅读。
