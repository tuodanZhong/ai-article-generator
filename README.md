# AI Article Generator - RAG驱动的智能文章生成系统

基于RAG(检索增强生成)技术的AI文章生成器，支持多作者风格模仿和深度内容增强。

## ✨ 核心特性

- 🎯 **多作者风格模仿** - 支持卡兹克、猫笔刀等多个作者风格
- 🧠 **RAG检索增强** - 基于向量数据库的智能内容检索
- 📝 **两阶段深度生成** - 大纲生成→逐段展开，确保内容深度
- 🔄 **自动内容增强** - 智能识别浅薄段落并深度重写
- 📊 **知识库管理** - 完整的文章采集、清洗和管理工具链
- 🚀 **开箱即用** - 一行命令即可生成高质量文章

## 🎬 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
OPENAI_API_KEY=your_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_key  # 可选，用于采集
```

### 3. 生成文章

```bash
# 使用卡兹克风格
python generate_article.py -t "AI工具测评" -s kazike

# 使用猫笔刀风格
python generate_article.py -t "股市分析" -s maobidao
```

## 📚 知识库统计

当前知识库包含：

- **数字生命卡兹克**: 60篇文章，204万字，AI工具测评领域
- **猫笔刀**: 67篇文章，18万字，股市分析领域
- **总计**: 127篇文章，222万字

## 📖 详细文档

- [快速开始](START_HERE.md)
- [使用指南](USAGE_GUIDE.md)
- [深度增强指南](DEPTH_ENHANCEMENT_GUIDE.md)
- [知识库说明](output/knowledge_base/README.md)

## ⚠️ 注意事项

1. **API费用**: 使用OpenAI API会产生费用
2. **版权问题**: 采集的样本文章仅用于学习和个人使用
3. **数据隐私**: 不要上传包含敏感信息的.env文件

## 📄 许可证

MIT License

---

⭐ 如果这个项目对你有帮助，欢迎Star支持！
