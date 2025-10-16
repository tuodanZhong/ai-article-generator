#!/bin/bash

# 快速启动脚本

echo "======================================"
echo "双风格融合AI文章生成器 - 快速启动"
echo "======================================"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

echo "✅ Python3已安装"

# 检查是否安装了依赖
if ! python3 -c "import feedparser" &> /dev/null; then
    echo ""
    echo "正在安装依赖..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败"
        exit 1
    fi
    echo "✅ 依赖安装完成"
else
    echo "✅ 依赖已安装"
fi

# 检查.env文件
if [ ! -f .env ]; then
    echo ""
    echo "⚠️  未找到.env文件"
    echo "正在创建.env文件..."
    cp .env.example .env
    echo ""
    echo "请编辑 .env 文件，填入你的 OPENAI_API_KEY"
    echo "然后再次运行: bash quickstart.sh"
    exit 0
fi

# 检查API Key
if ! grep -q "sk-" .env; then
    echo ""
    echo "⚠️  请在.env文件中配置OPENAI_API_KEY"
    echo "编辑 .env 文件，将 your_openai_api_key_here 替换为真实的API密钥"
    exit 0
fi

echo "✅ API密钥已配置"

# 检查是否已配置风格
if [ ! -f "output/style/merged_style_prompt.txt" ]; then
    echo ""
    echo "======================================"
    echo "首次使用，需要配置风格"
    echo "======================================"
    echo ""
    echo "步骤1/2: 准备数字生命卡兹克的文章"
    echo "----------------------------------------"

    if [ ! -d "data/kazike_articles" ] || [ -z "$(ls -A data/kazike_articles 2>/dev/null)" ]; then
        echo ""
        echo "是否创建导入模板？(y/n)"
        read -r create_template

        if [ "$create_template" = "y" ]; then
            python3 utils/manual_import.py <<EOF
y
EOF
            echo ""
            echo "✅ 模板已创建到: data/kazike_articles/"
            echo ""
            echo "📝 下一步："
            echo "1. 打开微信，搜索公众号【数字生命卡兹克】"
            echo "2. 复制10-15篇文章的全文"
            echo "3. 粘贴到 data/kazike_articles/article_01.txt ... article_10.txt"
            echo "4. 完成后，再次运行: bash quickstart.sh"
            exit 0
        else
            echo ""
            echo "⚠️  没有数字生命卡兹克的文章，无法继续"
            echo "请先准备文章，或运行: python3 utils/manual_import.py"
            exit 0
        fi
    else
        # 检查文章数量
        article_count=$(find data/kazike_articles -name "*.txt" | wc -l | xargs)
        echo "✅ 找到 $article_count 篇数字生命卡兹克文章"

        if [ "$article_count" -lt 5 ]; then
            echo "⚠️  建议至少准备10篇文章以获得更好效果"
            echo "是否继续？(y/n)"
            read -r continue_setup
            if [ "$continue_setup" != "y" ]; then
                exit 0
            fi
        fi
    fi

    echo ""
    echo "步骤2/2: 运行风格配置"
    echo "----------------------------------------"
    echo "这将需要2-3分钟，请等待..."
    echo ""

    python3 setup_style.py

    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ 风格配置完成！"
    else
        echo ""
        echo "❌ 风格配置失败，请检查错误信息"
        exit 1
    fi
else
    echo "✅ 风格已配置"
fi

echo ""
echo "======================================"
echo "✅ 系统已就绪！"
echo "======================================"
echo ""
echo "现在你可以开始生成文章了："
echo ""
echo "示例命令："
echo "  python3 generate_article.py \"GPT-5什么时候发布\""
echo "  python3 generate_article.py \"AI能否取代程序员\" -w \"1000-1500\""
echo "  python3 generate_article.py \"多模态大模型的突破\" -r \"重点分析技术原理\""
echo ""
echo "查看更多帮助："
echo "  python3 generate_article.py --help"
echo "  cat USAGE_GUIDE.md"
echo ""
