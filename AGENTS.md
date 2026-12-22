# Web Info Extractor 开发约定

命令行工具接收一个 HTTP(S) 网页 URL，输出标题、按首次出现顺序去重的绝对链接和数量。缺少标题时输出空字符串，缺少有效链接时返回空列表。请求必须设置超时，请求失败时提供可读错误消息和非零退出码。

## 环境与目录

- 使用 uv 管理 Python 环境和运行、开发依赖。仓库的 `.python-version` 固定本地开发使用 Python 3.13。修改依赖时同时更新 `pyproject.toml` 和 `uv.lock`。
- `src/web_info_extractor/extractor.py` 包含 `PageInfo`、`parse_html` 和 `WebInfoExtractor`。HTTP 请求交给 requests，HTML 解析交给 BeautifulSoup。
- `src/web_info_extractor/__init__.py` 定义命令行入口 `main`。
- `tests/test_extractor.py` 包含解析、请求和命令行测试。自动化测试模拟 HTTP 响应和异常，避免访问真实网站。

## 开发与验证

公共接口使用类型注解，变量名应表达含义。保持请求、解析和输出职责清楚，核心业务代码尽量控制在 100 行左右。改动功能时，沿用已存在的接口和测试方式，并为变化的行为补充有效断言。

```powershell
uv sync --locked
uv run web-info-extractor https://example.com/
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing --cov-report=json
uv run ruff check .
uv run ruff format --check .
uv run pre-commit install
uv run pre-commit run --all-files
```

语句覆盖率至少为 100%，分支覆盖率至少为 50%。分别用 `coverage.json` 中的已覆盖和总计数核对这两项指标。未覆盖分支应记录位置及原因。Ruff 行宽设为 88，检查规则为 `E4`、`E7`、`E9`、`F`。Git 提交前通过 pre-commit 运行 Ruff 静态检查和格式检查。

Agent 开工前先查看项目状态和现有配置，按任务范围修改。提交时排除虚拟环境、缓存、覆盖率产物和凭据。记录实际运行的命令与结果，保留分阶段 Git 历史。
