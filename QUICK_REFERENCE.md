# 快速参考指南

## 核心文件速查

### 主要入口
- **generate_article.py** - 主程序（推荐使用）
  - `ArticleGenerationService` - 完整流程编排
  - 方法：`collect_reference_materials()`, `generate_article()`

- **main.py** - 旧版程序（参考）
  - `ArticleGenerator` - 5步流程版本

### 核心处理
- **core/rag_engine.py** - RAG生成引擎（最关键）
  - `build_knowledge_base()` - 构建向量库
  - `retrieve_relevant_content()` - 检索相关内容
  - `generate_article()` - 单阶段生成
  - `generate_outline_first()` - 两阶段生成

- **core/style_analyzer.py** - 风格分析
  - `analyze_writing_style()` - 分析风格特征
  - `generate_style_prompt()` - 生成风格Prompt

- **core/multi_style_analyzer.py** - 多风格融合
  - `analyze_and_merge_styles()` - 融合多个风格
  - `generate_fusion_prompt()` - 生成融合Prompt

### 数据采集
- **collectors/enhanced_collector.py** - 多渠道采集
  - `collect_all_sources()` - 全渠道采集
  - `_search_web()` - Web搜索
  - `_search_twitter()` - Twitter讨论
  - `_search_reddit()` - Reddit讨论
  - `_search_zhihu()` - 知乎内容
  - `_search_xiaohongshu()` - 小红书内容
  - `_search_wechat()` - 微信公众号

---

## 关键Prompt位置

| Prompt | 位置 | 生成过程 |
|--------|------|--------|
| 风格Prompt | `output/style/merged_style_prompt.txt` | setup_style.py → MultiStyleAnalyzer.generate_fusion_prompt() |
| 大纲Prompt | `core/rag_engine.py` Line 211 | ChatPromptTemplate.from_messages() |
| 文章Prompt | `core/rag_engine.py` Line 147 | f-string直接构建 |

---

## 工作流速览

### 初始化（仅需一次）
```bash
python setup_style.py
# 输出: output/style/merged_style_prompt.txt
```

### 生成文章（主要使用）
```bash
# 最简方式
python generate_article.py "你的话题"

# 完整参数
python generate_article.py "AI大模型开源" \
    -r "分析开源的优势" \
    -w "1500-2000"
```

### 代码调用
```python
from generate_article import ArticleGenerationService

service = ArticleGenerationService()
article = service.generate_article(
    topic="AI大模型开源",
    requirements="分析开源的优势",
    word_count="1500-2000"
)
```

---

## LLM调用方式一览

### 当前使用（单阶段）
```python
# 位置: core/rag_engine.py Line 178-185
messages = [
    SystemMessage(content=style_prompt),
    HumanMessage(content=user_prompt)
]
response = self.llm.invoke(messages)
```

### 可选使用（两阶段）
```python
# 位置: core/rag_engine.py Line 196-269
# 自动调用两次LLM：
# 1. 生成大纲
# 2. 基于大纲扩写
article = rag_engine.generate_outline_first(...)
```

---

## 配置文件要点

### .env 文件
```bash
OPENAI_API_KEY=xxx              # 必须
OPENAI_API_BASE=xxx             # 可选（如果用DeepSeek）
OPENAI_MODEL=xxx                # 可选（默认gpt-4-turbo-preview）
FIRECRAWL_API_KEY=xxx           # 必须（数据采集）
TWITTER_BEARER_TOKEN=xxx        # 可选
ANONYMIZED_TELEMETRY=False      # 禁用遥测
```

### config/rss_sources.yaml
```yaml
# 定义两个目标账号及其权重
target_accounts:
  - name: "猫笔刀"
    style_weight: 0.3            # 30%
  
  - name: "数字生命卡兹克"
    style_weight: 0.7            # 70%

# 定义参考素材来源（不在现有流程中使用）
reference_sources:
  ai_news: [...]
```

---

## 数据流向简图

```
话题输入
   ↓
多渠道采集 (EnhancedCollector)
   ↓
构建向量库 (RAGEngine.build_knowledge_base)
   ↓
向量检索 (RAGEngine.retrieve_relevant_content)
   ↓
加载风格 (output/style/merged_style_prompt.txt)
   ↓
LLM生成 (RAGEngine.generate_article)
   ↓
保存文章 (output/articles/YYYYMMDD_HHMMSS_话题.txt)
```

---

## 关键变量和常数

### 采集参数
- `limit_per_source=3` - 每个渠道采集3篇（总共18篇）
- 渠道数：6个（web_search, twitter, reddit, zhihu, xiaohongshu, wechat）

### 检索参数
- `k=5` - 检索top-5相关文章
- 向量维度：1536维（OpenAI Embedding）

### 生成参数
- `temperature=0.7` - 生成的创意度
- 字数要求：默认1500-2000
- 结构要求：标题+开头+5-7个观点+结尾

### 风格权重
- 猫笔刀：30%（财经犀利）
- 数字生命卡兹克：70%（AI科技）

---

## 集成两阶段生成的修改

### 当前代码（单阶段）
```python
article = self.rag_engine.generate_article(
    topic=topic,
    style_prompt=self.style_prompt,
    retrieved_docs=retrieved_docs,
    requirements=full_requirements.strip()
)
```

### 修改为两阶段
```python
if generation_mode == "two_stage":
    article = self.rag_engine.generate_outline_first(
        topic=topic,
        style_prompt=self.style_prompt,
        retrieved_docs=retrieved_docs
    )
else:
    article = self.rag_engine.generate_article(...)
```

### 文件修改清单
1. `generate_article.py` - 添加 `generation_mode` 参数
2. `core/rag_engine.py` - 已有 `generate_outline_first()`，无需修改
3. `main.py` (可选) - 添加命令行参数

---

## 常见问题快速定位

| 问题 | 位置 | 解决方案 |
|------|------|--------|
| API密钥错误 | .env 配置 | 检查OPENAI_API_KEY |
| 采集失败 | EnhancedCollector | 检查FIRECRAWL_API_KEY |
| 风格Prompt不存在 | output/style/ | 运行 python setup_style.py |
| 生成文章太短 | rag_engine.py Line 147 | 修改word_count要求 |
| 文章不符合风格 | merged_style_prompt.txt | 修改或重新生成 |
| 向量库异常 | chroma_db/ | 删除该目录重建 |

---

## 输出文件位置

| 文件 | 路径 | 说明 |
|------|------|------|
| 生成的文章 | `output/articles/*.txt` | 主要输出 |
| 风格Prompt | `output/style/merged_style_prompt.txt` | 风格指导 |
| 风格特征 | `output/style/merged_style_features.json` | 分析结果 |
| 采集样本 | `output/samples/*.json` | 训练数据 |
| 参考素材 | `output/references/*.json` | 采集结果 |
| 向量库 | `chroma_db/` | 向量数据 |

---

## 依赖库版本

```bash
langchain>=0.1.0
langchain-community>=0.0.10
langchain-openai>=0.0.5
chromadb>=0.4.0
python-dotenv>=1.0.0
requests>=2.31.0
pyyaml>=6.0
```

---

## 性能指标

| 操作 | 耗时 | 成本 |
|------|------|------|
| 初始化风格 | 5-10分钟 | $0.5 |
| 采集参考素材 | 30-60秒 | $0.1-0.2 |
| 构建向量库 | 10-20秒 | $0.02-0.05 |
| 检索内容 | 1-2秒 | 免费 |
| 生成文章 | 30-60秒 | $0.3-0.5 |
| **总计（单篇）** | **1-2分钟** | **$0.4-0.7** |

---

## 模式选择建议

### 使用单阶段生成
- 快速生成（1分钟左右）
- 日常内容生成
- 成本较低（$0.3-0.5）

### 使用两阶段生成
- 质量要求高的内容
- 复杂话题分析
- 字数较长的文章（2000+字）
- 成本较高（$0.5-0.8）

---

## 调试技巧

### 查看生成过程
```python
# 在 rag_engine.py 中添加 print() 语句
print(f"检索到的文档: {len(retrieved_docs)}")
print(f"使用的Prompt长度: {len(human_message)}")
```

### 测试采集功能
```bash
python -c "
from collectors.enhanced_collector import EnhancedCollector
from dotenv import load_dotenv
import os

load_dotenv()
collector = EnhancedCollector()
results = collector.collect_all_sources('你的话题', limit_per_source=1)
print(f'采集到: {len(results)} 个渠道')
"
```

### 查看向量库内容
```bash
python -c "
from langchain_community.vectorstores import Chroma
db = Chroma(persist_directory='./chroma_db')
print(f'库中文档数: {db._collection.count()}')
"
```

---

## 扩展方向

### 易于扩展的功能
1. 添加新采集渠道 - 在 EnhancedCollector 中添加 `_search_xxx()`
2. 修改生成规则 - 编辑 `generate_article()` 的Prompt模板
3. 支持新风格 - 在 setup_style.py 中添加新账号
4. 质量过滤 - 在 `retrieve_relevant_content()` 后添加评分模块
5. 定时生成 - 使用 cron 或 APScheduler 包装脚本

---

## 快速对接清单

- [x] 理解总体架构（5个核心模块）
- [x] 掌握主流程（5步：采集→构建→检索→生成→保存）
- [x] 定位Prompt位置（3个关键Prompt文件）
- [x] 理解LLM调用（单/双阶段两种方式）
- [x] 配置API密钥（.env文件）
- [x] 运行初始化（setup_style.py）
- [x] 生成第一篇文章（generate_article.py）
- [x] 集成两阶段逻辑（修改generate_article.py）
- [ ] 优化生成质量（调整Prompt）
- [ ] 定时任务部署（cron或APScheduler）

