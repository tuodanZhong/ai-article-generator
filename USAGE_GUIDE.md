# 使用指南

## 工作流程

整个系统分为两个阶段：**初始配置**（一次性）和 **日常使用**。

---

## 一、初始配置（首次使用）

### 步骤1：安装和配置

```bash
# 1. 安装依赖
pip3 install -r requirements.txt

# 2. 配置API密钥
cp .env.example .env
# 编辑 .env，填入你的 OPENAI_API_KEY
```

### 步骤2：准备风格样本

**A. 猫笔刀（自动采集）**
- 无需手动操作，系统会自动从RSS采集

**B. 数字生命卡兹克（需手动导入）**

```bash
# 创建导入模板
python3 utils/manual_import.py
# 输入 y 创建模板
```

然后：
1. 打开微信，搜索公众号"数字生命卡兹克"
2. 选择10-15篇最近的文章
3. 复制文章全文（包括标题）
4. 粘贴到 `data/kazike_articles/article_01.txt`, `article_02.txt` ...

**文件格式示例：**

```
GPT-5来了吗？

最近OpenAI有些新动向值得关注。

从技术角度看，多模态能力的提升是这次升级的关键...

希望能激发你对AI的好奇。
```

### 步骤3：运行风格配置

```bash
python3 setup_style.py
```

这个程序会：
1. 从RSS自动采集猫笔刀的15篇文章
2. 读取你准备的数字生命卡兹克文章
3. 使用AI分析两个账号的写作风格
4. 按30:70的权重融合风格
5. 生成风格prompt并保存

**预期输出：**
```
output/
├── samples/
│   ├── maobidao_samples.json        # 猫笔刀样本
│   └── kazike_samples.json          # 数字生命卡兹克样本
└── style/
    ├── merged_style_features.json   # 融合后的风格特征
    └── merged_style_prompt.txt      # 生成用的prompt
```

---

## 二、日常使用

配置完成后，你每天只需要：

### 方式1：命令行（最简单）

```bash
# 基础用法：提供话题
python3 generate_article.py "你的话题"

# 示例
python3 generate_article.py "GPT-5什么时候发布"
python3 generate_article.py "开源大模型能否超越闭源"
python3 generate_article.py "AI Agent的商业化路径"
```

### 方式2：带参数

```bash
# 指定字数
python3 generate_article.py "多模态大模型的突破" -w "1000-1500"

# 添加额外要求
python3 generate_article.py "AI绘画的版权问题" -r "客观分析各方观点，给出你的看法"

# 组合使用
python3 generate_article.py "Sora视频生成技术" -w "800-1000" -r "重点分析技术原理和应用场景"
```

### 方式3：Python代码

```python
from generate_article import ArticleGenerationService

# 初始化
service = ArticleGenerationService()

# 生成文章
article = service.generate_article(
    topic="大模型的幻觉问题如何解决",
    requirements="分析当前主流方案，提出你的思考",
    word_count="1000-1200"
)

print(article)
```

---

## 三、系统运行流程

当你输入一个话题后，系统会自动执行：

1. **采集参考素材**（1-2分钟）
   - 从机器之心、量子位等AI媒体RSS获取最新文章
   - 采集5-15篇相关文章作为参考

2. **构建知识库**
   - 将参考文章向量化
   - 存储到Chroma向量数据库

3. **检索相关内容**
   - 根据你的话题检索最相关的3-5篇文章
   - 提取关键信息和观点

4. **生成文章**
   - 使用融合后的风格prompt
   - 结合检索到的素材
   - 生成800-1200字的文章

5. **保存输出**
   - 文章保存到 `output/articles/`
   - 文件名格式：`20251015_143025_你的话题.txt`

---

## 四、输出文件说明

```
output/
├── samples/              # 样本数据
│   ├── maobidao_samples.json
│   ├── kazike_samples.json
│   └── references_*.json          # 每次采集的参考素材
│
├── style/                # 风格数据（一次性生成）
│   ├── merged_style_features.json
│   └── merged_style_prompt.txt
│
└── articles/             # 生成的文章
    ├── 20251015_143025_GPT5什么时候发布.txt
    └── 20251015_150030_AI能否取代程序员.txt
```

---

## 五、常见问题

### Q1: RSS采集失败怎么办？

**A:** 可能原因和解决方案：
- 网络问题：检查网络连接，或使用代理
- RSS源失效：在 `config/rss_sources.yaml` 中更换RSS源
- 自建RSSHub：参考README中的进阶功能

### Q2: 生成的文章风格不符合预期？

**A:** 可以尝试：
1. 增加风格样本数量（每个账号15-20篇）
2. 调整风格权重（修改 `config/rss_sources.yaml`）
3. 手动编辑 `output/style/merged_style_prompt.txt`
4. 重新运行 `python3 setup_style.py`

### Q3: 如何调整风格权重？

**A:** 编辑 `config/rss_sources.yaml`：

```yaml
target_accounts:
  - name: "猫笔刀"
    style_weight: 0.4    # 改为40%

  - name: "数字生命卡兹克"
    style_weight: 0.6    # 改为60%
```

然后重新运行 `python3 setup_style.py`。

### Q4: 生成速度慢？

**A:**
- 参考素材采集需要1-2分钟（网络因素）
- AI生成需要20-30秒（模型性能）
- 如需加速，可以：
  1. 减少参考素材数量（修改limit参数）
  2. 使用更快的模型（如gpt-3.5-turbo）
  3. 本地缓存参考素材

### Q5: 如何降低成本？

**A:**
- 使用GPT-3.5-turbo替代GPT-4
- 减少参考素材采集数量
- 使用本地大模型（Ollama）
- 复用已采集的参考素材

注：如需调整模型，修改相应Python文件中的model参数

---

## 六、进阶技巧

### 1. 批量生成

创建 `topics.txt`：
```
GPT-5什么时候发布
开源大模型的机会
AI Agent的商业化
```

然后：
```bash
while read topic; do
  python3 generate_article.py "$topic"
  sleep 30  # 避免频繁调用API
done < topics.txt
```

### 2. 定时生成

使用cron每天定时生成：
```bash
# 编辑crontab
crontab -e

# 添加任务（每天20:00执行）
0 20 * * * cd /path/to/article_generator && python3 generate_article.py "今日AI动态"
```

### 3. 自定义参考源

编辑 `config/rss_sources.yaml`，添加你关注的RSS源：

```yaml
reference_sources:
  ai_news:
    - name: "你的RSS源"
      rss_url: "https://your-rss-url.com/feed"
```

### 4. 使用本地模型

修改 `generate_article.py`：
```python
from langchain_community.llms import Ollama

# 替换OpenAI
self.llm = Ollama(model="mistral")
```

---

## 七、故障排查

### 日志查看

系统会打印详细日志，包括：
- RSS采集进度
- 风格分析结果
- 检索到的文章数量
- 生成过程信息

### 常见错误

**错误1: `OPENAI_API_KEY not found`**
```bash
# 解决：检查.env文件
cat .env
# 确保有: OPENAI_API_KEY=sk-...
```

**错误2: `风格未配置`**
```bash
# 解决：先运行风格配置
python3 setup_style.py
```

**错误3: `未找到数字生命卡兹克文章`**
```bash
# 解决：添加文章到目录
ls data/kazike_articles/
# 确保有 article_01.txt, article_02.txt ...
```

---

## 八、最佳实践

1. **首次使用**：认真准备15篇以上高质量样本
2. **风格调整**：可以根据生成效果微调权重
3. **话题选择**：越具体的话题，生成效果越好
4. **人工审核**：生成后建议人工润色和事实核查
5. **素材更新**：定期更新参考素材保持时效性

---

需要更多帮助？查看 [README.md](README.md) 或提issue。
