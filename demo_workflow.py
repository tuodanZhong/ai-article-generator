"""
完整工作流演示
展示如何使用双风格融合系统生成AI类文章
"""
import os
import json
from datetime import datetime
from dotenv import load_dotenv

from collectors.rss_collector import WeChatRSSCollector
from core.multi_style_analyzer import MultiStyleAnalyzer
from core.rag_engine import RAGEngine
from utils.manual_import import ManualImporter

# 加载环境变量
load_dotenv()


def demo_full_workflow():
    """完整工作流演示"""
    print("=" * 60)
    print("双风格融合文章生成系统 - 完整演示")
    print("=" * 60)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请先在.env文件中配置OPENAI_API_KEY")
        return

    # 初始化组件
    rss_collector = WeChatRSSCollector()
    manual_importer = ManualImporter()
    style_analyzer = MultiStyleAnalyzer(api_key=api_key)
    rag_engine = RAGEngine(api_key=api_key)

    # ============================================================
    # 步骤1: 采集猫笔刀的风格样本（RSS方式）
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤1: 采集【猫笔刀】风格样本（RSS自动采集）")
    print("=" * 60)

    maobidao_rss = "https://plink.anyfeeder.com/weixin/maobidao"
    print(f"正在从RSS采集猫笔刀文章: {maobidao_rss}")

    maobidao_articles = rss_collector.fetch_target_style_samples(
        rss_url=maobidao_rss,
        count=10
    )

    if not maobidao_articles:
        print("⚠️  猫笔刀RSS采集失败，使用模拟数据")
        maobidao_articles = [
            {
                "title": "今天说说美股",
                "content": """今天美股又跌了。

其实这个逻辑很简单，就是市场预期变了。美联储暂停加息的可能性降低，债券收益率上升，资金开始撤离股市。

说实话，这波跌得挺正常的。前期涨太多了，估值也不便宜，该调整调整。

主要板块表现：
- 科技股领跌，纳指跌1.8%
- 金融股相对抗跌
- 能源板块小幅上涨

后市怎么看？短期还会震荡，但长期没必要太悲观。毕竟美国经济基本面还可以，AI这个故事也没讲完。

就这些吧，发射。""",
                "author": "猫笔刀",
                "published": datetime.now()
            }
        ]

    print(f"✅ 采集到 {len(maobidao_articles)} 篇猫笔刀文章")

    # ============================================================
    # 步骤2: 导入数字生命卡兹克的风格样本（手动方式）
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤2: 导入【数字生命卡兹克】风格样本（手动导入）")
    print("=" * 60)

    kazike_dir = "data/kazike_articles"

    # 检查是否已有导入的文章
    if os.path.exists(kazike_dir) and os.listdir(kazike_dir):
        print(f"从目录导入: {kazike_dir}")
        kazike_articles = manual_importer.import_from_text_files(
            files_dir=kazike_dir,
            account_name="数字生命卡兹克"
        )
    else:
        print("⚠️  未找到数字生命卡兹克文章，使用模拟数据")
        print("💡 提示: 你可以运行以下命令创建导入模板：")
        print("   python utils/manual_import.py")

        kazike_articles = [
            {
                "title": "GPT-5来了吗？",
                "content": """最近OpenAI有些新动向值得关注。

从技术角度看，多模态能力的提升是这次升级的关键。GPT-4已经能理解图片，而下一代模型可能会在视频理解、实时交互上有突破。

有意思的是，OpenAI最近在招聘大量的硬件工程师。这意味着什么？可能他们在自研AI芯片，摆脱对英伟达的依赖。

对普通用户来说，这次升级可能改变我们的工作方式：
1. 更强的代码能力 - 可能真的能替代初级程序员
2. 视频生成 - Sora的升级版
3. 个人助理 - 真正理解你的需求

但也要看到局限性。AGI还远着呢，当前的大模型本质上还是在做模式匹配。

希望能激发你对AI的好奇。""",
                "author": "数字生命卡兹克",
                "published": datetime.now()
            }
        ]

        # 保存模拟数据供参考
        os.makedirs(kazike_dir, exist_ok=True)
        sample_file = os.path.join(kazike_dir, "sample_01.txt")
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write(kazike_articles[0]['content'])
        print(f"✅ 已创建示例文件: {sample_file}")

    print(f"✅ 导入 {len(kazike_articles)} 篇数字生命卡兹克文章")

    # ============================================================
    # 步骤3: 多风格融合分析
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤3: 多风格融合分析（30% 猫笔刀 + 70% 数字生命卡兹克）")
    print("=" * 60)

    style_samples = {
        "猫笔刀": maobidao_articles,
        "数字生命卡兹克": kazike_articles
    }

    weights = {
        "猫笔刀": 0.3,
        "数字生命卡兹克": 0.7
    }

    print("正在分析和融合风格...")
    merged_style = style_analyzer.analyze_and_merge_styles(
        style_samples=style_samples,
        weights=weights
    )

    # 保存融合后的风格
    output_dir = "output/style"
    os.makedirs(output_dir, exist_ok=True)

    style_file = os.path.join(output_dir, "merged_style_features.json")
    with open(style_file, 'w', encoding='utf-8') as f:
        json.dump(merged_style, f, ensure_ascii=False, indent=2)
    print(f"✅ 风格特征已保存: {style_file}")

    # 生成风格prompt
    style_prompt = style_analyzer.generate_fusion_prompt(
        merged_style=merged_style,
        content_focus="AI科技"
    )

    prompt_file = os.path.join(output_dir, "merged_style_prompt.txt")
    with open(prompt_file, 'w', encoding='utf-8') as f:
        f.write(style_prompt)
    print(f"✅ 风格Prompt已保存: {prompt_file}")

    print("\n融合风格预览:")
    print("-" * 60)
    print(f"结构: {merged_style.get('structure', '')[:80]}...")
    print(f"语言: {merged_style.get('language', '')[:80]}...")
    print(f"融合策略: {merged_style.get('fusion_strategy', '')}")

    # ============================================================
    # 步骤4: 采集AI相关参考素材
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤4: 采集AI相关参考素材")
    print("=" * 60)

    ai_sources = [
        ("机器之心", "https://rsshub.app/jiqizhixin/latest"),
        ("量子位", "https://rsshub.app/qbitai"),
    ]

    reference_articles = []
    for source_name, rss_url in ai_sources:
        print(f"正在采集 {source_name}...")
        articles = rss_collector.fetch_articles(rss_url, limit=5)
        if articles:
            reference_articles.extend(articles)
            print(f"  ✅ 采集到 {len(articles)} 篇")
        else:
            print(f"  ⚠️  采集失败")

    if not reference_articles:
        print("⚠️  参考素材采集失败，使用模拟数据")
        reference_articles = [
            {
                "title": "OpenAI发布GPT-4.5",
                "content": "OpenAI今日宣布推出GPT-4.5模型，在推理和代码能力上有显著提升...",
                "author": "机器之心",
                "published": datetime.now()
            },
            {
                "title": "谷歌Gemini升级多模态能力",
                "content": "谷歌发布Gemini 1.5，支持100万token上下文窗口...",
                "author": "量子位",
                "published": datetime.now()
            }
        ]

    print(f"✅ 共采集 {len(reference_articles)} 篇参考素材")

    # 保存参考素材
    samples_dir = "output/samples"
    os.makedirs(samples_dir, exist_ok=True)

    ref_file = os.path.join(
        samples_dir,
        f"ai_references_{datetime.now().strftime('%Y%m%d')}.json"
    )
    with open(ref_file, 'w', encoding='utf-8') as f:
        json.dump(reference_articles, f, ensure_ascii=False, indent=2, default=str)
    print(f"✅ 参考素材已保存: {ref_file}")

    # ============================================================
    # 步骤5: 构建知识库
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤5: 构建RAG知识库")
    print("=" * 60)

    print("正在向量化参考素材...")
    rag_engine.build_knowledge_base(reference_articles)
    print("✅ 知识库构建完成")

    # ============================================================
    # 步骤6: 生成文章
    # ============================================================
    print("\n" + "=" * 60)
    print("步骤6: 生成AI类文章")
    print("=" * 60)

    topic = "大模型最近有什么突破性进展"
    requirements = """
1. 结合最新的AI资讯
2. 保持猫笔刀的犀利直白表达
3. 体现数字生命卡兹克的技术深度
4. 对普通读者有启发性
5. 800-1200字
"""

    print(f"选题: {topic}")
    print(f"要求: {requirements.strip()}")
    print("\n正在检索相关内容...")

    retrieved_docs = rag_engine.retrieve_relevant_content(
        query=topic,
        k=3
    )
    print(f"✅ 检索到 {len(retrieved_docs)} 篇相关文章")

    print("\n正在生成文章...")
    article = rag_engine.generate_article(
        topic=topic,
        style_prompt=style_prompt,
        retrieved_docs=retrieved_docs,
        requirements=requirements
    )

    # 保存生成的文章
    articles_dir = "output/articles"
    os.makedirs(articles_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    article_file = os.path.join(
        articles_dir,
        f"{timestamp}_{topic[:20]}.txt"
    )

    with open(article_file, 'w', encoding='utf-8') as f:
        f.write(f"选题: {topic}\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"风格: 30% 猫笔刀 + 70% 数字生命卡兹克\n")
        f.write("=" * 60 + "\n\n")
        f.write(article)

    print(f"✅ 文章已保存: {article_file}")

    # 显示生成的文章
    print("\n" + "=" * 60)
    print("生成的文章预览:")
    print("=" * 60)
    print(article[:500] + "..." if len(article) > 500 else article)

    # ============================================================
    # 总结
    # ============================================================
    print("\n" + "=" * 60)
    print("工作流完成！")
    print("=" * 60)
    print(f"""
📁 输出文件:
  - 风格特征: {style_file}
  - 风格Prompt: {prompt_file}
  - 参考素材: {ref_file}
  - 生成文章: {article_file}

📝 后续步骤:
  1. 查看生成的文章，评估风格融合效果
  2. 如需调整风格比例，修改 config/rss_sources.yaml
  3. 补充更多数字生命卡兹克的文章到 {kazike_dir}
  4. 每日运行 python main.py 生成新文章

💡 提示:
  - 运行 python utils/manual_import.py 创建导入模板
  - 从微信公众号复制文章到 {kazike_dir}/*.txt
  - 再次运行本脚本，将使用真实文章分析风格
""")


if __name__ == "__main__":
    try:
        demo_full_workflow()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
