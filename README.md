# GitHub Trending Skill

获取 GitHub 热门项目的 Claude Code 技能。抓取 GitHub Trending 页面，返回结构化的项目列表。

## 功能

- 获取 GitHub 热门项目列表
- 支持按编程语言筛选
- 支持按时间范围筛选（今日/本周/本月）
- 可获取项目 README 详细介绍
- 支持 Markdown 和 JSON 输出格式

## 安装

将 `github-trending.skill` 文件放入 Claude Code 的技能目录：

```bash
# 创建技能目录（如果不存在）
mkdir -p ~/.claude/skills

# 解压技能文件
unzip github-trending.skill -d ~/.claude/skills/
```

或者手动复制：

```bash
cp -r github-trending ~/.claude/skills/
```

## 使用

### 命令行方式

```bash
python3 ~/.claude/skills/github-trending/scripts/scrape_trending.py [选项]
```

### Claude Code 中使用

直接对 Claude 说以下任意关键词即可触发：

- "GitHub trending"
- "trending repos"
- "热门项目"
- "看看 GitHub 热门"

## 命令选项

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--lang <language>` | 按语言筛选（如 python, javascript, go） | 全部 |
| `--since <range>` | 时间范围：daily, weekly, monthly | daily |
| `--readme` | 获取项目 README 详细介绍 | 关闭 |
| `--limit <n>` | 限制返回项目数量 | 全部 |
| `--format <format>` | 输出格式：markdown, json | markdown |

## 示例

```bash
# 获取今日热门
python3 scrape_trending.py

# 获取本周 Python 热门项目
python3 scrape_trending.py --lang python --since weekly

# 获取前 5 个项目的详细介绍
python3 scrape_trending.py --readme --limit 5

# JSON 格式输出
python3 scrape_trending.py --format json
```

## 输出示例

### Markdown 格式

```markdown
## 1. [FujiwaraChoki/MoneyPrinterV2](https://github.com/FujiwaraChoki/MoneyPrinterV2)

> Automate the process of making money online.

Language: Python | Stars: 20,412 | Forks: 2,131 | Stars today: 1,787
```

### JSON 格式

```json
{
  "path": "FujiwaraChoki/MoneyPrinterV2",
  "url": "https://github.com/FujiwaraChoki/MoneyPrinterV2",
  "description": "Automate the process of making money online.",
  "language": "Python",
  "stars": "20,412",
  "forks": "2,131",
  "stars_today": "1,787"
}
```

## 依赖

- Python 3.6+
- 无需额外依赖（仅使用标准库）

## License

MIT