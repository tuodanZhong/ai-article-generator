# 文章生成系统代码结构完整说明

## 目录结构概览

```
article_generator/
├── config/
│   └── rss_sources.yaml              # 配置文件：RSS源和权重
├── collectors/                        # 数据采集模块
│   ├── rss_collector.py              # RSS采集器
│   ├── enhanced_collector.py         # 增强版采集器（多渠道）
│   ├── zhihu_collector.py            # 知乎采集器
│   ├── sohu_collector.py             # 搜狐采集器
│   └── ...其他采集器
├── core/                              # 核心处理模块
│   ├── style_analyzer.py             # 风格分析器
│   ├── multi_style_analyzer.py       # 多风格融合分析器
│   └── rag_engine.py                 # RAG引擎（关键）
├── utils/                             # 工具函数
│   ├── manual_import.py              # 手动导入工具
│   └── ...其他工具
├── output/                            # 输出目录
│   ├── samples/                      # 采集的样本
│   ├── style/                        # 风格分析结果
│   ├── articles/                     # 生成的文章
│   └── references/                   # 参考材料
├── data/                              # 数据存储
│   └── kazike_sohu/                  # 卡兹克搜狐文章
├── generate_article.py               # 主生成脚本（推荐使用）
├── main.py                           # 旧版本主程序
├── setup_style.py                    # 初始化配置脚本
├── .env                              # 环境配置文件
├── requirements.txt                  # Python依赖
└── README.md
```

---

## 核心组件详解

### 1. RAG引擎 (core/rag_engine.py)
**关键文件** - 文章生成的核心

```python
class RAGEngine:
    def build_knowledge_base(articles)           # 构建向量知识库
    def retrieve_relevant_content(query, k=5)    # 检索相关内容
    def generate_article(...)                    # 生成文章
    def generate_outline_first(...)              # 两阶段生成（大纲+扩写）
```

**工作流程**：
1. `build_knowledge_base()` - 将文章转为Document，使用Embedding转为向量，存入Chroma数据库
2. `retrieve_relevant_content()` - 基于query进行相似度搜索，返回top-k相关文章
3. `generate_article()` - 调用LLM，结合style_prompt和retrieved_docs生成文章

**Embedding配置**：
- OpenAI API: `OpenAIEmbeddings()`
- DeepSeek API: `HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")`

---

### 2. 文章生成服务 (generate_article.py)
**推荐使用的入口** - 完整的文章生成流程

**核心类**：`ArticleGenerationService`

**主流程**：
```
generate_article(topic, requirements, word_count)
    ↓
1. collect_reference_materials(topic)
   ├─ EnhancedCollector.collect_all_sources() → 多渠道采集
   ├─ 备选方案：RSS采集
   └─ 备选方案：使用预保存样本
    ↓
2. rag_engine.build_knowledge_base(articles)
   ├─ Document转换
   ├─ Embedding生成
   └─ Chroma向量数据库存储
    ↓
3. rag_engine.retrieve_relevant_content(topic)
   └─ 向量相似度搜索，返回top-5相关文章
    ↓
4. rag_engine.generate_article(topic, style_prompt, docs, requirements)
   ├─ 构建系统Prompt（风格要求）
   ├─ 构建用户Prompt（内容要求）
   ├─ 调用LLM生成
   └─ 返回完整文章
    ↓
5. 保存到output/articles/
```

**关键代码**：
```python
service = ArticleGenerationService()
article = service.generate_article(
    topic="AI大模型开源趋势",
    requirements="分析开源的优势和机会",
    word_count="1500-2000"
)
```

---

### 3. 风格分析器 (core/style_analyzer.py)
**一次性初始化** - 分析单个账号风格

```python
class StyleAnalyzer:
    def analyze_writing_style(articles)      # 分析风格特征（LLM调用）
    def generate_style_prompt(features)      # 生成风格指导Prompt
```

**风格分析维度**：
- structure: 文章结构（开头、中间、结尾）
- language: 语言风格（口语、专业术语比例）
- expression: 表达手法（比喻、数据、emoji使用）
- format: 排版特点（标题层级、分隔符）
- content: 内容特色（关注领域、观点特征）
- typical_sentences: 典型句式示例

---

### 4. 多风格融合分析器 (core/multi_style_analyzer.py)
**关键创新** - 融合多个账号风格

```python
class MultiStyleAnalyzer(StyleAnalyzer):
    def analyze_and_merge_styles(
        style_samples: {"账号1": [...], "账号2": [...]},
        weights: {"账号1": 0.3, "账号2": 0.7}
    )
    
    def generate_fusion_prompt(merged_style)
```

**融合逻辑**：
1. 分别分析每个账号的风格特征
2. 通过LLM智能融合（按权重）
3. 生成统一的融合后的System Prompt

**当前配置**（config/rss_sources.yaml）：
- 猫笔刀（财经犀利风格）：30%
- 数字生命卡兹克（AI科技风格）：70%

---

### 5. 增强版采集器 (collectors/enhanced_collector.py)
**多渠道数据采集** - 获取参考素材

**采集渠道**：
```python
collect_all_sources(topic, limit_per_source=3):
    1. web_search()           # 网络搜索 (Firecrawl)
    2. _search_twitter()       # Twitter讨论 (Twitter API + Firecrawl备用)
    3. _search_reddit()        # Reddit讨论 (Reddit JSON API - 免费)
    4. _search_zhihu()         # 知乎内容 (Firecrawl)
    5. _search_xiaohongshu()   # 小红书内容 (Firecrawl)
    6. _search_wechat()        # 微信公众号 (Firecrawl)
```

**返回格式**：
```python
{
    "web_search": [{"title": "", "content": "", "link": "", "author": ""}],
    "twitter": [...],
    "reddit": [...],
    ...
}
```

---

## LLM调用方式

### 方式1：单阶段生成（当前使用）
在 `RAGEngine.generate_article()` 中：
```python
from langchain.schema import SystemMessage, HumanMessage

messages = [
    SystemMessage(content=style_prompt),        # 系统级别的风格指导
    HumanMessage(content=user_prompt)           # 用户级别的内容要求
]
response = self.llm.invoke(messages)
article = response.content
```

**Prompt结构**：
```
SystemMessage:
  - 你是一位专业的公众号创作者
  - 【融合风格特征】[详细的风格描述]
  - 【典型句式】[例句]
  - 【写作要求】[执行规则]

HumanMessage:
  - 【选题】: XXX
  - 【参考素材】: [检索到的5篇文章摘要]
  - 【写作要求】: [字数、结构等具体要求]
  - 【输出格式】: [标题、开头、正文观点、结尾]
```

### 方式2：两阶段生成（已实现但未使用）
在 `RAGEngine.generate_outline_first()` 中：
```
第一阶段：生成大纲
  Prompt: "基于选题和素材，设计文章大纲"
  Output: 结构化的大纲（3-5个观点，每个2-3个支撑论据）
  
第二阶段：扩写成完整文章
  Input: 大纲 + 详细素材
  Prompt: "基于大纲展开成完整文章，保持风格一致"
  Output: 完整文章
```

---

## Prompt 模板位置

### 1. 风格Prompt
**位置**：`output/style/merged_style_prompt.txt`

**生成过程**：
1. `StyleAnalyzer.generate_style_prompt()` → 单个账号风格Prompt
2. `MultiStyleAnalyzer.generate_fusion_prompt()` → 融合后的风格Prompt

**Prompt内容示例**：
```
你是一位专业的AI相关内容创作者，写作风格融合了多位知名博主的特点。

【融合风格特征】
文章结构：开头引入热点或现象，中间深入技术解析或观点论述，结尾留有思考空间或行动建议
语言风格：专业术语与口语化表达结合，既有深度又接地气，避免过度学术化
表达手法：数据图表 + 案例故事 + 个人观点，善用比喻降低理解门槛，偶尔幽默调侃
排版特点：清晰的小标题分段，善用列表和引用框，代码片段用代码块
内容特色：聚焦AI前沿技术、实用工具、行业洞察，保持独立思考和批判精神

【典型句式】
- 说实话，这个技术/现象背后的逻辑其实很简单...
- 有意思的是，这次AI的进展超出了很多人的预期
- 从技术角度来看，xxx的实现原理是...
- 这对普通人意味着什么呢？
- 就这些吧，希望能激发你对AI的好奇。

【核心关键词】
AI, 大模型, ChatGPT, 技术, 应用, 工具, 前沿, 趋势, 实践, 思考, 产品, 体验, 效率, 创新, 未来

【融合策略】
融合猫笔刀的犀利直白表达 + 数字生命卡兹克的科技前沿深度，形成既专业又亲切的AI科普风格

【写作要求】
1. 严格遵循融合后的风格特征
2. 保持专业性和可读性的平衡
3. 既要有深度思考，也要接地气表达
4. 激发读者的好奇心和行动力
```

### 2. 大纲生成Prompt
**位置**：`RAGEngine.generate_outline_first()` 的outline_prompt

### 3. 文章生成Prompt
**位置**：`RAGEngine.generate_article()` 的human_message

---

## 配置文件

### 1. 环境变量配置 (.env)
```bash
# LLM API配置
OPENAI_API_KEY=sk-xxxxx                    # API密钥
OPENAI_API_BASE=https://api.deepseek.com  # API基础URL（可选）
OPENAI_MODEL=deepseek-chat                # 模型名称

# 数据采集API
FIRECRAWL_API_KEY=fc-xxxxx                # Firecrawl搜索API
TWITTER_BEARER_TOKEN=xxxxx                # Twitter API（可选）

# Chroma向量数据库
ANONYMIZED_TELEMETRY=False                # 禁用遥测
```

### 2. RSS源配置 (config/rss_sources.yaml)
```yaml
target_accounts:
  - name: "猫笔刀"
    rss_url: "https://plink.anyfeeder.com/weixin/maobidao"
    style_weight: 0.3
    
  - name: "数字生命卡兹克"
    account_id: "Rockhazix"
    collection_method: "zhihu"
    style_weight: 0.7

reference_sources:
  ai_news:
    - name: "机器之心"
      rss_url: "https://rsshub.app/jiqizhixin/latest"
```

---

## 数据流向

```
用户输入 (话题、要求)
    ↓
[CollectionPhase]
enhanced_collector → 多渠道采集参考素材
                   └─ Web搜索、Twitter、Reddit、知乎、小红书、微信
    ↓
[KnowledgeBasePhase]
rag_engine.build_knowledge_base()
    ├─ 将文章转为Document对象
    ├─ 使用Embedding模型转向量
    └─ 存入Chroma向量数据库
    ↓
[RetrievalPhase]
rag_engine.retrieve_relevant_content()
    ├─ 对用户话题进行Embedding
    ├─ 相似度搜索（向量数据库）
    └─ 返回top-5相关文章
    ↓
[GenerationPhase]
rag_engine.generate_article()
    ├─ 加载风格Prompt (output/style/merged_style_prompt.txt)
    ├─ 构建System Message (风格指导)
    ├─ 构建User Message (内容要求 + 参考素材)
    ├─ 调用LLM (ChatOpenAI)
    └─ 获取生成的文章
    ↓
[OutputPhase]
保存到 output/articles/
    └─ 文件名: YYYYMMDD_HHMMSS_话题.txt
```

---

## 集成两阶段深度生成逻辑的要点

### 现有代码基础

1. **单阶段生成** (已完成)
   - `RAGEngine.generate_article()` - 直接生成完整文章
   - 优点：快速、成本低
   - 缺点：可能结构不够清晰

2. **两阶段生成** (已实现)
   - `RAGEngine.generate_outline_first()` - 先生成大纲，再扩写
   - 优点：结构清晰、内容更深入
   - 缺点：成本更高、调用次数多

### 集成建议

```python
class ArticleGenerationService:
    def generate_article_deep_two_stage(self, topic, requirements, word_count):
        """两阶段深度生成（推荐用于重要文章）"""
        
        # 1. 采集参考素材
        reference_articles = self.collect_reference_materials(topic)
        
        # 2. 构建知识库
        self.rag_engine.build_knowledge_base(reference_articles)
        
        # 3. 检索相关内容
        retrieved_docs = self.rag_engine.retrieve_relevant_content(topic, k=8)
        
        # 4. 使用两阶段生成（深度生成）
        article = self.rag_engine.generate_outline_first(
            topic=topic,
            style_prompt=self.style_prompt,
            retrieved_docs=retrieved_docs
        )
        
        # 5. 可选：第三阶段质量检查
        # article = self.quality_check_and_refine(article)
        
        return article
```

### 集成步骤

1. **修改 ArticleGenerationService** 添加参数：`generation_mode="single"` 或 `"two_stage"`
2. **根据模式选择调用**：
   - single: `rag_engine.generate_article()`
   - two_stage: `rag_engine.generate_outline_first()`
3. **保存模式信息** 到文章元数据
4. **可选**：添加质量评分模块

---

## 文件清单

### 必要文件
- ✅ generate_article.py - 主生成脚本
- ✅ core/rag_engine.py - RAG引擎
- ✅ core/style_analyzer.py - 风格分析
- ✅ core/multi_style_analyzer.py - 多风格融合
- ✅ collectors/enhanced_collector.py - 多渠道采集
- ✅ config/rss_sources.yaml - 配置
- ✅ .env - 环境变量

### 初始化文件
- ✅ setup_style.py - 一次性初始化
- ✅ utils/manual_import.py - 手动导入工具

### 输出文件（自动生成）
- output/style/merged_style_prompt.txt - 生成的风格Prompt
- output/articles/*.txt - 生成的文章
- output/references/*.json - 采集的参考素材
- output/samples/*.json - 风格样本

---

## 命令行使用

```bash
# 初始化（仅需一次）
python setup_style.py

# 生成文章（基础用法）
python generate_article.py "你的话题"

# 生成文章（完整用法）
python generate_article.py "AI大模型开源趋势" \
    -r "分析开源的优势和机会，给创业者建议" \
    -w "1500-2000"

# 查看帮助
python generate_article.py --help
```

