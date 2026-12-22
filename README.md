# Web Info Extractor

输入一个网页地址，提取网页标题并按出现顺序列出不重复的 HTTP 和 HTTPS 链接。

## 运行

安装 uv 和 Python 3.11 或更高版本，在项目根目录执行

```powershell
uv sync --locked
uv run web-info-extractor https://example.com/
```

命令行显示标题、链接数和每个链接。请求超时参数默认为 10 秒，失败时返回退出码 1。
相对链接按重定向后的页面 URL 解析。忽略空地址和纯页内锚点，保留跨页面链接中的片段。
去重依据是转换后的完整 URL 字符串。工具只处理服务器返回的 HTML。

## 离线验证解析

```python
from web_info_extractor import parse_html

page = parse_html('<a href="/docs">A</a><a href="/docs">B</a>', "https://example.com/")
assert page.title == ""
assert page.links == ["https://example.com/docs"]
assert page.count == 1
```
