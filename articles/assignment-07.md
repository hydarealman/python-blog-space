# 作业7：静态网页爬虫与面向对象重构

先搭建三页图书列表，再用Requests请求网页、Beautiful Soup提取书名、作者和链接。页面中放入缺作者、重复链接和循环翻页，方便逐项检查爬虫的处理结果。

## 页面结构和字段提取

每本书位于 `article.book`，标题链接是 `h2 a`，作者是 `.author`。程序逐张卡片读取字段：

```python
for card in soup.select('article.book'):
    title = card.select_one('h2 a')
    author = card.select_one('.author')
```

第三本书没有作者，就填“未知作者”。如果先提取全页标题和全页作者再配对，缺失项会使后面的作者错位。没有标题链接的卡片则跳过，并写入日志。

相对链接通过 `urljoin(current_page, href)` 解析。第二页在子目录中，必须结合当前页面地址，不能一直与首页拼接。链接去掉片段后再比较是否重复。

## 请求和翻页

请求设置User-Agent、10秒超时，连接失败或超时最多额外重试3次，相邻请求开始时间至少间隔2秒。HTTP错误会报告，程序不跟随重定向。

先读取robots.txt，再进入分页循环。循环保存已访问的页面和已保留的书目链接。没有下一页、再次遇到同一页、跨来源、robots禁止或达到页数上限时停止。第三页指回第一页，正好用于检查循环终止。

![书目采集结果](../screenshots/assignments/crawler-results.jpg)

这次共请求4次：robots.txt和三张列表页，状态均为200。最后保留6条书目，其中“数据观察”的作者为“未知作者”。

![请求记录与处理日志](../screenshots/assignments/crawler-requests.jpg)

第二页的重复“数据观察”被跳过，没有链接的卡片也被跳过。第三页返回第一页时，程序结束并保存文件。

## 从函数改成类

`crawl_simple()` 保留单页函数版。类版本 `BookCrawler` 保存Session、超时、间隔和访问状态；`fetch()`请求页面，`parse_page()`提取字段，`crawl()`处理分页和停止条件。

解析函数可以直接输入HTML检查，超时和跨来源链接也能单独测试。运行入口负责启动本地练习站，抓取完成后关闭服务器。

## 保存结果

`books.csv` 使用UTF-8 BOM，便于Excel查看中文；`books.json` 保存结构化书目；`crawler.json` 保存请求地址、耗时及处理日志。

书目导出时去掉本地随机端口，保存相对链接，方便比较两次结果。HTTP日志保留本次请求地址。核对时比较网页卡片、表格和CSV的同一行，尤其检查缺作者那条记录。

```powershell
python assignments/07-crawler/main.py
python -m streamlit run assignments/07-crawler/main.py -- --ui
```
