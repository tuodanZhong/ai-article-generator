# 知识库文件说明

## 📚 知识库概述

本目录包含已清洗的高质量文章，可直接用作大模型知识库。

## 📁 文件列表

### 1. kazike_cleaned.json
- **作者**: 数字生命卡兹克
- **文章数**: 60篇
- **总字数**: ~180万字
- **平均字数**: ~3万字/篇
- **内容主题**: AI应用、工具测评、科技趋势
- **更新时间**: 2025-10-16

### 2. maobidao_cleaned.json
- **作者**: 猫笔刀
- **文章数**: 67篇
- **总字数**: ~20万字
- **平均字数**: ~3千字/篇
- **内容主题**: 股市分析、投资观点、财经评论
- **更新时间**: 2025-10-16

## 🔧 数据清洗说明

所有文章都经过以下清洗处理：

### 清洗内容
1. ✅ 移除版权声明和页脚信息
2. ✅ 移除广告文字和社交媒体链接
3. ✅ 规范化空行和格式
4. ✅ 修复无标题文章（从内容或URL提取）
5. ✅ 清理多余的导航文字（"返回搜狐"等）
6. ✅ 移除重复内容

### 质量控制
- ❌ 移除内容过短的文章（<200字）
- ❌ 移除包含错误信息的文章
- ❌ 移除重复度过高的文章
- ✅ 保留率: 100% (所有采集的文章都通过质量检查)

## 📊 数据统计

### 卡兹克 (Kazike)
```
总文章数: 60篇
保留率: 100%
修复问题:
  - 使用URL生成标题: 13次
  - 移除无用内容: 47次
  - 平均清理字数: ~150字/篇
```

### 猫笔刀 (Maobidao)
```
总文章数: 67篇
保留率: 100%
修复问题:
  - 移除无用内容: 67次
  - 平均清理字数: ~200字/篇
  - 最大清理: 3181字符（单篇）
```

## 💡 使用方式

### 1. 作为LangChain知识库

```python
from langchain.document_loaders import JSONLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma

# 加载文档
loader = JSONLoader(
    file_path='output/knowledge_base/kazike_cleaned.json',
    jq_schema='.[] | {title: .title, content: .content, author: .author}',
    text_content=False
)
documents = loader.load()

# 分割文本
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
splits = text_splitter.split_documents(documents)

# 创建向量数据库
vectorstore = Chroma.from_documents(
    documents=splits,
    embedding=OpenAIEmbeddings()
)
```

### 2. 直接在项目中使用

本项目的RAG引擎已经集成了这些数据：

```bash
# 使用卡兹克风格生成文章
python generate_article.py -t "AI工具测评" -s kazike

# 使用猫笔刀风格生成文章
python generate_article.py -t "股市分析" -s maobidao
```

### 3. 导入其他向量数据库

数据格式兼容多种向量数据库：

- **Pinecone**: 直接使用JSON字段
- **Milvus**: 提取content和metadata
- **Weaviate**: 创建Article类导入
- **Qdrant**: 使用points批量上传

## 🎯 数据特点

### 卡兹克文章特点
- ✨ 深度实测和工具评测
- 📊 包含大量数据和案例
- 🔥 紧跟AI前沿趋势
- 💡 实用性强，可操作性高
- 📝 内容详实，平均3万字

### 猫笔刀文章特点
- 📈 实时股市分析
- 💰 投资观点犀利
- 🎯 短小精悍，快速传达信息
- 🔍 关注市场热点
- 📅 每日更新，时效性强

## 🔄 数据更新

如需更新知识库：

```bash
# 重新采集卡兹克文章
python collectors/kazike_playwright_collector.py -n 50

# 重新采集猫笔刀文章
python collectors/maobidao_collector.py -n 50

# 清洗新采集的文章
python utils/article_cleaner.py output/samples/kazike_samples.json -o output/knowledge_base/kazike_cleaned.json
python utils/article_cleaner.py output/samples/maobidao_samples.json -o output/knowledge_base/maobidao_cleaned.json
```

## 📝 JSON数据格式

```json
[
  {
    "title": "文章标题",
    "content": "文章内容（Markdown格式）",
    "url": "原文链接",
    "author": "作者名",
    "date": "发布日期",
    "published": "发布日期",
    "source": "来源平台",
    "cleaned_at": "清洗时间戳"
  }
]
```

## ⚠️ 注意事项

1. **版权声明**: 这些文章仅用于个人学习和研究，请勿商用
2. **数据隐私**: 文章内容已公开发布，但请尊重原作者权益
3. **使用限制**: 建议仅在本地使用，不要公开分发
4. **更新频率**: 建议每周更新一次以获取最新内容

## 🛠️ 故障排除

### 问题1: JSON格式错误
```bash
# 验证JSON格式
python -m json.tool output/knowledge_base/kazike_cleaned.json > /dev/null
```

### 问题2: 编码问题
所有文件使用UTF-8编码，如遇问题：
```python
import json
with open('kazike_cleaned.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
```

### 问题3: 文件过大
如需拆分大文件：
```python
import json

with open('kazike_cleaned.json', 'r', encoding='utf-8') as f:
    articles = json.load(f)

# 拆分成多个文件
batch_size = 20
for i in range(0, len(articles), batch_size):
    batch = articles[i:i+batch_size]
    with open(f'kazike_part_{i//batch_size+1}.json', 'w', encoding='utf-8') as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)
```

## 📞 联系方式

如有问题或建议，请在项目中提Issue。
