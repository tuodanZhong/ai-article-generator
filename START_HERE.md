# 从这里开始

欢迎使用双风格融合AI文章生成器！

## 🎯 系统已完成的配置

✅ API密钥已配置（使用你提供的OpenAI key）
✅ 所有Python命令已更新为python3
✅ 项目结构已创建完整

## 📝 你需要做的事情

### 方式1：一键启动（最简单）

```bash
cd "/Users/yingzhang/Desktop/AiStudy/私人助理智能体/采集数据/article_generator"
bash quickstart.sh
```

这个脚本会：
1. ✅ 自动检查依赖并安装
2. 📝 引导你准备数字生命卡兹克的文章
3. 🎨 自动运行风格分析和融合
4. ✨ 完成后你就可以生成文章了

### 方式2：验证当前状态

```bash
bash verify_setup.sh
```

这个脚本会检查：
- Python3环境
- 依赖包安装情况
- API密钥配置
- 风格配置状态
- 文章样本准备情况

## 🚀 快速测试流程

### 1. 安装依赖（必须）

```bash
pip3 install -r requirements.txt
```

预计需要2-3分钟。

### 2. 准备数字生命卡兹克的文章（必须）

```bash
python3 utils/manual_import.py
# 输入 y 创建模板
```

然后：
1. 打开微信，搜索"数字生命卡兹克"公众号
2. 找10-15篇最近的文章
3. 复制全文（包括标题）
4. 粘贴到 `data/kazike_articles/article_01.txt` ... `article_10.txt`

**文章格式示例：**
```
文章标题在第一行

第一段内容...

第二段内容...
```

### 3. 运行风格配置（必须）

```bash
python3 setup_style.py
```

这个过程会：
- 自动从RSS采集猫笔刀的文章（15篇）
- 读取你准备的数字生命卡兹克文章
- AI分析两个账号的写作风格
- 按30:70比例融合风格
- 生成并保存风格prompt

预计需要3-5分钟。

### 4. 生成你的第一篇文章（开始使用）

```bash
python3 generate_article.py "GPT-5什么时候发布"
```

## 📚 重要文档

- **USAGE_GUIDE.md** - 详细使用指南（必读）
- **PROJECT_SUMMARY.md** - 项目概览和核心特性
- **README.md** - 完整项目文档

## 💡 使用示例

配置完成后，每天只需：

```bash
# 基础用法
python3 generate_article.py "你的话题"

# 指定字数
python3 generate_article.py "AI能否取代程序员" -w "1000-1500"

# 添加要求
python3 generate_article.py "多模态大模型" -r "重点分析技术原理和应用场景"
```

生成的文章会保存到：`output/articles/`

## ⚙️ 当前配置

- **API密钥**: 已配置（`.env`文件）
- **Python版本**: 使用 `python3` 命令
- **风格融合**: 30% 猫笔刀 + 70% 数字生命卡兹克
- **内容方向**: AI相关
- **字数范围**: 800-1200字（可调整）

## 🔧 如果遇到问题

### 问题1: 命令找不到

确保使用 `python3` 和 `pip3` 而不是 `python` 和 `pip`。

### 问题2: 依赖安装失败

```bash
# 尝试升级pip
pip3 install --upgrade pip

# 重新安装
pip3 install -r requirements.txt
```

### 问题3: API密钥无效

检查 `.env` 文件，确保格式正确：
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### 问题4: 风格配置失败

确保：
1. API密钥正确
2. 已准备数字生命卡兹克的文章（至少5篇）
3. 网络连接正常（需要访问RSS源）

## 📞 获取帮助

1. 查看详细文档：`cat USAGE_GUIDE.md`
2. 查看常见问题：`cat USAGE_GUIDE.md | grep "常见问题" -A 50`
3. 运行验证脚本：`bash verify_setup.sh`

---

**准备好了吗？运行 `bash quickstart.sh` 开始吧！**
