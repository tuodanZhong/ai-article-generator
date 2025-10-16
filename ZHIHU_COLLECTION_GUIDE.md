# 知乎文章采集指南

## 背景

数字生命卡兹克的公众号内容与其知乎账号同步更新，因此我们可以通过采集知乎文章来获取样本数据。

- **知乎主页**: https://www.zhihu.com/people/Khazix
- **优势**: 知乎是公开平台，比微信公众号更容易采集
- **同步性**: 作者在知乎发布的文章与公众号内容相同

## 前置条件

### 1. 安装 Firecrawl Python SDK

```bash
pip3 install firecrawl-py
```

### 2. 获取 Firecrawl API Key

Firecrawl 提供免费额度用于网页爬取：

1. 访问 https://firecrawl.dev
2. 注册账号
3. 获取 API Key
4. 设置环境变量：

```bash
export FIRECRAWL_API_KEY="your-api-key-here"
```

或者在 `.env` 文件中添加：

```
FIRECRAWL_API_KEY=your-api-key-here
```

## 使用方法

### 方式一：使用命令行工具（推荐）

```bash
# 采集最近50篇文章（默认）
python3 collectors/zhihu_collector.py --user Khazix

# 采集指定数量的文章
python3 collectors/zhihu_collector.py --user Khazix --limit 100

# 指定保存目录
python3 collectors/zhihu_collector.py --user Khazix --limit 50 --output data/kazike_zhihu

# 指定API Key（如果没有设置环境变量）
python3 collectors/zhihu_collector.py --user Khazix --api-key "your-key"
```

### 方式二：在代码中使用

```python
from collectors.zhihu_collector import ZhihuCollector

# 创建采集器
collector = ZhihuCollector()

# 采集文章
articles = collector.fetch_user_articles(
    zhihu_user="Khazix",
    limit=50,
    save_dir="data/kazike_zhihu"
)

# 打印结果
for article in articles:
    print(f"标题: {article['title']}")
    print(f"链接: {article['url']}")
    print(f"发布时间: {article['publish_date']}")
    print("-" * 80)
```

## 输出说明

### 文件结构

```
data/kazike_zhihu/
├── article_01.txt          # 第1篇文章
├── article_02.txt          # 第2篇文章
├── ...
├── article_50.txt          # 第50篇文章
└── metadata.json           # 元数据（文章列表、采集时间等）
```

### 文章文件格式

每个 `.txt` 文件包含：

```
文章标题
URL: https://zhuanlan.zhihu.com/p/xxxxx
采集时间: 2025-10-15T12:00:00

================================================================================

文章正文内容（Markdown格式）
...
```

### metadata.json 格式

```json
{
  "user": "Khazix",
  "total_articles": 50,
  "collected_at": "2025-10-15T12:00:00",
  "articles": [
    {
      "title": "文章标题",
      "url": "https://zhuanlan.zhihu.com/p/xxxxx",
      "publish_date": "2025-10-14"
    },
    ...
  ]
}
```

## 集成到风格分析系统

采集完成后，这些文章会自动用于风格分析：

### 1. 更新 setup_style.py

`setup_style.py` 脚本会自动检测 `collection_method: "zhihu"` 配置，并使用知乎采集器。

### 2. 运行风格设置

```bash
python3 setup_style.py
```

脚本会：
1. 自动识别需要从知乎采集的账号
2. 调用 `ZhihuCollector` 采集文章
3. 将文章保存到 `data/zhihu_articles/` 目录
4. 分析文章风格并生成融合提示词

## 注意事项

### 1. API 限制

- **Firecrawl 免费版**: 每月500次请求
- **采集速度**: 脚本自动控制，每篇文章间隔2秒
- **批量采集**: 建议一次采集50-100篇

### 2. 采集质量

- **内容完整性**: Firecrawl 能较好地提取知乎文章内容
- **格式保留**: 文章以 Markdown 格式保存，保留结构
- **图片处理**: 图片链接会保留，但不会下载图片本身

### 3. 错误处理

如果采集失败：

1. **检查 API Key**: 确保 Firecrawl API Key 有效
2. **网络连接**: 确保能访问知乎和 Firecrawl 服务
3. **用户ID**: 确认知乎用户ID正确 (Khazix)
4. **重试机制**: 脚本会自动跳过失败的文章，继续采集

### 4. 更新频率

- **首次采集**: 建议采集50-100篇历史文章用于风格学习
- **定期更新**: 可以每周或每月运行一次，采集最新文章
- **增量采集**: 检查 `metadata.json` 避免重复采集

## 完整工作流程

### 第一次设置（采集样本 + 分析风格）

```bash
# 1. 安装依赖
pip3 install firecrawl-py

# 2. 设置 API Key
export FIRECRAWL_API_KEY="your-key"

# 3. 采集知乎文章（50-100篇）
python3 collectors/zhihu_collector.py --user Khazix --limit 50

# 4. 运行风格分析（会自动使用采集的文章）
python3 setup_style.py
```

### 日常使用（生成文章）

```bash
# 基于指定话题生成文章
python3 generate_article.py --topic "GPT-5即将发布" --length medium

# 查看生成的文章
cat output/generated_articles/article_*.md
```

### 定期更新风格（可选）

```bash
# 每月采集最新文章
python3 collectors/zhihu_collector.py --user Khazix --limit 10

# 重新分析风格
python3 setup_style.py
```

## 故障排除

### 问题1: firecrawl-py 安装失败

```bash
# 尝试升级 pip
pip3 install --upgrade pip

# 重新安装
pip3 install firecrawl-py
```

### 问题2: API Key 无效

```bash
# 检查环境变量
echo $FIRECRAWL_API_KEY

# 或在命令行直接指定
python3 collectors/zhihu_collector.py --user Khazix --api-key "your-key"
```

### 问题3: 采集数量少于预期

可能原因：
- 知乎用户发布的文章数少于 limit 参数
- 部分文章采集失败（会在日志中显示）
- 网络问题导致中断

解决方法：
- 查看控制台输出，确认实际成功数量
- 检查 `metadata.json` 查看采集详情
- 降低 limit 参数重试

### 问题4: 知乎反爬虫限制

Firecrawl 使用专业的爬虫服务，通常能绕过反爬虫：
- 如果遇到限制，等待一段时间后重试
- 减少并发请求（脚本已设置2秒延迟）
- 考虑使用 Firecrawl 付费版获得更稳定的服务

## 相关文档

- [Firecrawl 官方文档](https://docs.firecrawl.dev)
- [项目主文档](./START_HERE.md)
- [使用指南](./USAGE_GUIDE.md)
- [RSS采集方案](./RSS_SOLUTION.md)
