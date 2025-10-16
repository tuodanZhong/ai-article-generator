#!/bin/bash

# 系统验证脚本

echo "======================================"
echo "系统环境验证"
echo "======================================"
echo ""

# 检查Python3
echo "1. 检查Python3..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✅ $PYTHON_VERSION"
else
    echo "   ❌ 未找到Python3"
    exit 1
fi

# 检查pip3
echo ""
echo "2. 检查pip3..."
if command -v pip3 &> /dev/null; then
    PIP_VERSION=$(pip3 --version)
    echo "   ✅ $PIP_VERSION"
else
    echo "   ❌ 未找到pip3"
    exit 1
fi

# 检查.env文件
echo ""
echo "3. 检查API密钥配置..."
if [ -f .env ]; then
    if grep -q "sk-" .env; then
        echo "   ✅ .env文件已配置"
    else
        echo "   ⚠️  .env文件存在但API密钥可能未配置"
        echo "   请检查 .env 文件中的 OPENAI_API_KEY"
    fi
else
    echo "   ❌ 未找到.env文件"
    echo "   请运行: cp .env.example .env 并配置API密钥"
fi

# 检查依赖包
echo ""
echo "4. 检查依赖包..."
MISSING_PACKAGES=()

if ! python3 -c "import feedparser" &> /dev/null; then
    MISSING_PACKAGES+=("feedparser")
fi

if ! python3 -c "import langchain" &> /dev/null; then
    MISSING_PACKAGES+=("langchain")
fi

if ! python3 -c "import chromadb" &> /dev/null; then
    MISSING_PACKAGES+=("chromadb")
fi

if [ ${#MISSING_PACKAGES[@]} -eq 0 ]; then
    echo "   ✅ 核心依赖已安装"
else
    echo "   ⚠️  缺少以下依赖包: ${MISSING_PACKAGES[*]}"
    echo "   请运行: pip3 install -r requirements.txt"
fi

# 检查风格配置
echo ""
echo "5. 检查风格配置..."
if [ -f "output/style/merged_style_prompt.txt" ]; then
    echo "   ✅ 风格已配置"
else
    echo "   ⚠️  风格未配置"
    echo "   请先运行: python3 setup_style.py"
fi

# 检查数字生命卡兹克文章
echo ""
echo "6. 检查数字生命卡兹克文章样本..."
if [ -d "data/kazike_articles" ]; then
    ARTICLE_COUNT=$(find data/kazike_articles -name "*.txt" 2>/dev/null | wc -l | xargs)
    if [ "$ARTICLE_COUNT" -gt 0 ]; then
        echo "   ✅ 找到 $ARTICLE_COUNT 篇文章"
        if [ "$ARTICLE_COUNT" -lt 10 ]; then
            echo "   💡 建议至少准备10篇文章以获得更好效果"
        fi
    else
        echo "   ⚠️  未找到文章"
        echo "   请运行: python3 utils/manual_import.py 创建模板"
    fi
else
    echo "   ⚠️  目录不存在"
    echo "   请运行: python3 utils/manual_import.py 创建模板"
fi

echo ""
echo "======================================"
echo "验证完成"
echo "======================================"
echo ""

# 总结
if [ -f .env ] && grep -q "sk-" .env && [ -f "output/style/merged_style_prompt.txt" ]; then
    echo "✅ 系统已就绪，可以开始生成文章！"
    echo ""
    echo "使用方法："
    echo "  python3 generate_article.py \"你的话题\""
    echo ""
else
    echo "⚠️  系统未完全配置，请按照上述提示完成配置"
    echo ""
    echo "快速配置："
    echo "  bash quickstart.sh"
    echo ""
fi
