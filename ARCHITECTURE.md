# 文章生成系统架构图

## 1. 整体架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                          用户输入 (CLI)                              │
│                                                                      │
│  python generate_article.py "你的话题" -r "要求" -w "1500-2000"   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    ArticleGenerationService                          │
│  (generate_article.py)                                             │
│                                                                      │
│  • 初始化RAGEngine、采集器、风格分析器                              │
│  • 加载已保存的融合风格Prompt                                       │
│  • 协调整个生成流程                                                  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                ┌──────────────┼──────────────┐
                ▼              ▼              ▼
        ┌────────────┐  ┌──────────┐  ┌──────────────┐
        │ 采集参考   │  │ 构建知识 │  │ 检索相关    │
        │ 素材       │  │ 库       │  │ 内容        │
        │            │  │          │  │              │
        │ Enhanced   │  │ RAGEngine│  │ RAGEngine   │
        │ Collector  │  │.build_   │  │.retrieve_   │
        │            │  │knowledge │  │relevant_    │
        │.collect_   │  │_base()   │  │content()    │
        │all_sources │  │          │  │              │
        └────────────┘  └──────────┘  └──────────────┘
             │               │              │
             │               │              │
             ├─ Web搜索      │ Embedding    │
             │  (Firecrawl)   │ Model        │ Vector Search
             │                │              │ (Chroma DB)
             ├─ Twitter       │ Chroma       │
             │  讨论          │ Vector DB    │ Top-K Results
             │                │              │
             ├─ Reddit        │              │
             │  讨论          │              │
             │                │              │
             ├─ 知乎内容      │              │
             │                │              │
             ├─ 小红书        │              │
             │                │              │
             └─ 微信公众号    │              │
                              │              │
                              └──────┬───────┘
                                     │
                                     ▼
                        ┌──────────────────────┐
                        │ 生成文章              │
                        │                      │
                        │ RAGEngine.           │
                        │ generate_article()   │
                        │                      │
                        │ 或                   │
                        │                      │
                        │ RAGEngine.           │
                        │ generate_outline_    │
                        │ first() (两阶段)     │
                        └──────────┬───────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    ▼              ▼              ▼
            ┌────────────┐  ┌──────────┐  ┌──────────┐
            │ System     │  │ User     │  │ LLM      │
            │ Prompt     │  │ Prompt   │  │ Call     │
            │            │  │          │  │          │
            │ 风格指导   │  │ 内容要求 │  │ ChatOpenAI
            │ (merged_   │  │ + 参考   │  │ /Deepseek
            │ style_     │  │ 素材     │  │          │
            │ prompt.txt)│  │          │  │ invoke() │
            └────────────┘  └──────────┘  └──────────┘
                    │              │              │
                    └──────────────┼──────────────┘
                                   │
                                   ▼
                        ┌──────────────────────┐
                        │ 生成的文章            │
                        │                      │
                        │ • 标题               │
                        │ • 开头               │
                        │ • 核心观点 (5-7个)  │
                        │ • 结尾               │
                        └──────────┬───────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │ 保存到文件                │
                    │                          │
                    │ output/articles/         │
                    │ YYYYMMDD_HHMMSS_话题.txt │
                    └──────────────────────────┘
```

---

## 2. 核心流程详解

### Phase 1: 数据采集
```
Topic Input
    ↓
EnhancedCollector.collect_all_sources()
    │
    ├─ _search_web()
    │  └─ Firecrawl API → Google/Bing搜索
    │
    ├─ _search_twitter()
    │  ├─ Twitter API (优先) → Twitter讨论
    │  └─ Firecrawl (备用)
    │
    ├─ _search_reddit()
    │  └─ Reddit JSON API (免费) → Reddit讨论
    │
    ├─ _search_zhihu()
    │  └─ Firecrawl → 知乎站内搜索
    │
    ├─ _search_xiaohongshu()
    │  └─ Firecrawl → 小红书搜索
    │
    └─ _search_wechat()
       └─ Firecrawl → 微信公众号搜索

↓ 合并所有渠道结果 ↓

List[Articles]
{
    "title": "",
    "content": "",
    "link": "",
    "author": "",
    "published": "",
    "source": ""
}
```

### Phase 2: 知识库构建
```
Articles List
    ↓
RAGEngine.build_knowledge_base()
    │
    ├─ Document Conversion
    │  └─ Article → LangChain Document
    │     (page_content + metadata)
    │
    ├─ Embedding Model Selection
    │  ├─ OpenAI: OpenAIEmbeddings()
    │  └─ DeepSeek: HuggingFaceEmbeddings()
    │
    ├─ Vector Generation
    │  └─ text → 1536维向量
    │
    └─ Chroma Vector Store
       └─ 向量数据库存储 (./chroma_db/)

↓ 知识库就绪 ↓

Chroma Vector Database
```

### Phase 3: 内容检索
```
User Query (Topic)
    ↓
RAGEngine.retrieve_relevant_content()
    │
    ├─ Query Embedding
    │  └─ topic → embedding vector
    │
    ├─ Similarity Search
    │  └─ 向量相似度搜索 (cosine similarity)
    │
    ├─ Top-K Results
    │  └─ 返回 top-5 相关文章
    │
    └─ Result Formatting
       └─ [{content, title, source, rank}, ...]

↓ 检索完成 ↓

Retrieved Documents (Top-5)
```

### Phase 4: 文章生成

#### 方式A: 单阶段生成 (当前)
```
(Style Prompt, Retrieved Docs, Requirements)
    ↓
RAGEngine.generate_article()
    │
    ├─ Load Style Prompt
    │  └─ output/style/merged_style_prompt.txt
    │
    ├─ Build System Message
    │  └─ SystemMessage(content=style_prompt)
    │
    ├─ Build User Message
    │  │
    │  ├─ 【选题】{topic}
    │  ├─ 【参考素材】{top-5 文章摘要}
    │  ├─ 【写作要求】{requirements + word_count}
    │  └─ 【输出格式】{标题+开头+观点+结尾}
    │
    ├─ LLM Invocation
    │  └─ ChatOpenAI.invoke(messages)
    │
    └─ Article Return
       └─ Generated Article Content

↓ 生成完成 ↓

Complete Article
```

#### 方式B: 两阶段生成 (已实现)
```
(Style Prompt, Retrieved Docs)
    ↓
RAGEngine.generate_outline_first()
    │
    ├─ Stage 1: Outline Generation
    │  │
    │  ├─ System: "你是内容策划师"
    │  ├─ User: "基于选题和素材设计大纲"
    │  │
    │  └─ Output:
    │     一、标题
    │     二、开头 (30字)
    │     三、核心观点 (3-5个，附素材标注)
    │     四、结尾 (30字)
    │
    ├─ Stage 2: Content Expansion
    │  │
    │  ├─ System: {style_prompt}
    │  ├─ User: "基于大纲展开成完整文章"
    │  │
    │  └─ Output:
    │     完整文章 (1500-2000字)
    │
    └─ Return Article

↓ 深度生成完成 ↓

Complete Article (更深入)
```

---

## 3. 数据模型

### 文章数据结构
```python
class Article:
    title: str              # 文章标题
    content: str           # 文章内容
    author: str            # 作者/来源
    link: str              # 原始链接
    published: str         # 发布时间
    source: str            # 来源（web_search/twitter/reddit/etc）
    
    # 可选字段（取决于源）
    likes: int             # 点赞数 (Twitter)
    retweets: int          # 转发数 (Twitter)
    upvotes: int           # upvote数 (Reddit)
    comments: int          # 评论数 (Reddit)
```

### 风格特征数据结构
```python
class StyleFeatures:
    structure: str                    # 文章结构特点
    language: str                     # 语言风格
    expression: str                   # 表达手法
    format: str                       # 排版特点
    content: str                      # 内容特色
    typical_sentences: List[str]     # 典型句式 (5个)
    keywords: List[str]              # 关键词 (10-15个)
    
    # 融合特有
    fusion_strategy: str              # 融合策略说明
    source_styles: Dict               # 源账号权重信息
```

### 融合风格数据结构
```python
class MergedStyle(StyleFeatures):
    source_styles: {
        "账号名": {
            "weight": 0.3,
            "key_features": {...}
        }
    }
```

---

## 4. 文件存储结构

```
output/
├── samples/
│   ├── maobidao_samples.json          # 猫笔刀样本 (20篇)
│   ├── kazike_samples.json            # 数字生命卡兹克样本
│   └── ...其他样本
│
├── style/
│   ├── merged_style_features.json     # 融合后的风格特征
│   ├── merged_style_prompt.txt        # 融合后的System Prompt
│   └── ...其他风格文件
│
├── articles/
│   ├── 20251016_090210_DeepSeek-V3.txt    # 生成的文章
│   ├── 20251016_091820_AI开源趋势.txt     # 文件名: YYYYMMDD_HHMMSS_话题.txt
│   └── ...
│
└── references/
    ├── 20251016_090000_DeepSeek-V3.json   # 采集的参考材料
    └── ...

chroma_db/
├── data/                              # 向量数据
└── ...                               # Chroma内部结构

.env
├── OPENAI_API_KEY                    # LLM API密钥
├── OPENAI_API_BASE                   # LLM API基础URL
├── OPENAI_MODEL                      # 模型名
├── FIRECRAWL_API_KEY                 # 采集API
└── TWITTER_BEARER_TOKEN              # Twitter API (可选)

config/
└── rss_sources.yaml
    ├── target_accounts[]             # 目标账号配置
    │   ├── name
    │   ├── rss_url
    │   ├── style_weight
    │   └── ...
    └── reference_sources[]           # 参考源配置
        ├── ai_news
        ├── ai_tech
        └── global_ai
```

---

## 5. LLM 调用链路

### 风格分析 (StyleAnalyzer)
```
Raw Articles (10篇)
    ↓
LLM Call 1: analyze_writing_style()
    System: "你是文本风格分析师"
    User: "分析这10篇文章的风格特征"
    ↓
    Output: StyleFeatures JSON
```

### 多风格融合 (MultiStyleAnalyzer)
```
Style1: {结构、语言、表达...}
Style2: {结构、语言、表达...}
Weights: {Style1: 0.3, Style2: 0.7}
    ↓
LLM Call 2: _merge_styles()
    System: "你是内容策略分析师"
    User: "融合以下风格，按权重比例"
    ↓
    Output: MergedStyleFeatures JSON
```

### 文章生成 (RAGEngine)
```
Topic: "AI大模型开源"
StylePrompt: merged_style_prompt.txt
RetrievedDocs: [5篇相关文章]
    ↓
LLM Call 3: generate_article()
    System: {StylePrompt}
    User: "基于选题、参考素材、要求生成文章"
    ↓
    Output: 完整文章
```

### 两阶段生成
```
Topic: "AI大模型开源"
    ↓
LLM Call 3a: generate_outline_first() - Phase 1
    System: "你是内容策划师"
    User: "设计文章大纲"
    ↓
    Output: Outline
    ↓
LLM Call 3b: generate_outline_first() - Phase 2
    System: {StylePrompt}
    User: "基于大纲展开成完整文章"
    ↓
    Output: 完整文章
```

---

## 6. 集成两阶段深度生成的修改点

### 现状
```
generate_article.py
    └─ ArticleGenerationService.generate_article()
        └─ rag_engine.generate_article()       # 单阶段
```

### 目标
```
generate_article.py
    └─ ArticleGenerationService.generate_article()
        ├─ 参数: generation_mode = "single" | "two_stage"
        ├─ 条件判断
        ├─ if mode == "single":
        │   └─ rag_engine.generate_article()
        └─ elif mode == "two_stage":
            └─ rag_engine.generate_outline_first()
```

### 修改文件
```
1. generate_article.py
   - ArticleGenerationService.__init__() 
     添加 generation_mode 参数
   
   - ArticleGenerationService.generate_article()
     添加 generation_mode 参数
     ├─ if generation_mode == "single": 调用单阶段
     └─ else: 调用两阶段

2. core/rag_engine.py
   - 已有 generate_outline_first()
   - 无需修改 (直接使用)

3. main.py (可选)
   - 添加 --mode single|two_stage 命令行参数
```

---

## 7. 关键技术选择

| 组件 | 技术选择 | 原因 |
|------|--------|------|
| LLM | ChatOpenAI + DeepSeek | 支持多个API后端 |
| Embedding | OpenAI / HuggingFace | 多种支持，灵活切换 |
| Vector DB | Chroma | 轻量、本地存储、无需额外服务 |
| 框架 | LangChain | RAG标准框架，社区活跃 |
| 采集 | Firecrawl | 统一的网页爬取API |
| 配置 | YAML | 易读易修改 |

---

## 8. 完整工作流示例

```
┌─ 用户执行
│
└─ python generate_article.py "GPT-5发布时间"
   │
   ├─ ArticleGenerationService 初始化
   │  ├─ 加载.env配置
   │  ├─ 初始化RAGEngine
   │  ├─ 初始化EnhancedCollector
   │  └─ 加载 output/style/merged_style_prompt.txt
   │
   ├─ collect_reference_materials("GPT-5发布时间")
   │  ├─ EnhancedCollector.collect_all_sources()
   │  │  ├─ Web搜索 → 3篇
   │  │  ├─ Twitter → 2篇
   │  │  ├─ Reddit → 1篇
   │  │  ├─ 知乎 → 2篇
   │  │  └─ 小红书 → 1篇
   │  │
   │  └─ 返回 9篇参考素材
   │
   ├─ rag_engine.build_knowledge_base(9篇文章)
   │  ├─ 转换为Document
   │  ├─ 生成Embedding
   │  └─ 存入Chroma
   │
   ├─ rag_engine.retrieve_relevant_content("GPT-5发布时间", k=5)
   │  └─ 返回top-5相关文章
   │
   ├─ rag_engine.generate_article(...)
   │  ├─ 加载风格Prompt
   │  ├─ 构建完整Prompt
   │  ├─ 调用 ChatOpenAI
   │  └─ 返回 1800字的文章
   │
   └─ 保存到 output/articles/20251016_091820_GPT-5发布时间.txt
      │
      └─ 打印文章到控制台
```

