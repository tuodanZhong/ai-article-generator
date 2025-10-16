"""
风格配置程序
一次性设置，分析和保存风格特征
"""
import os
import json
from datetime import datetime
from dotenv import load_dotenv

from collectors.rss_collector import WeChatRSSCollector
from core.multi_style_analyzer import MultiStyleAnalyzer
from utils.manual_import import ManualImporter

# 加载环境变量
load_dotenv()


def setup_writing_style():
    """配置写作风格（一次性执行）"""
    print("=" * 60)
    print("写作风格配置程序")
    print("=" * 60)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请先在.env文件中配置OPENAI_API_KEY")
        return

    # 获取API配置
    api_base = os.getenv("OPENAI_API_BASE")
    model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")

    # 初始化组件
    rss_collector = WeChatRSSCollector()
    manual_importer = ManualImporter()
    style_analyzer = MultiStyleAnalyzer(
        api_key=api_key,
        model=model,
        base_url=api_base
    )

    # ============================================================
    # 步骤1: 采集猫笔刀的风格样本
    # ============================================================
    print("\n步骤1/3: 采集【猫笔刀】的风格样本")
    print("-" * 60)

    # 使用wechat2rss的RSS源（包含更多文章）
    maobidao_rss = "https://wechat2rss.xlab.app/feed/33d986064f59be5263de2ca822fb3e0bdd59eb81.xml"
    print(f"RSS地址: {maobidao_rss}")
    print("正在采集...")

    maobidao_articles = rss_collector.fetch_target_style_samples(
        rss_url=maobidao_rss,
        count=20  # 增加到20篇
    )

    if maobidao_articles:
        print(f"✅ 成功采集 {len(maobidao_articles)} 篇猫笔刀文章")

        # 保存样本
        samples_dir = "output/samples"
        os.makedirs(samples_dir, exist_ok=True)

        maobidao_file = os.path.join(samples_dir, "maobidao_samples.json")
        with open(maobidao_file, 'w', encoding='utf-8') as f:
            json.dump(maobidao_articles, f, ensure_ascii=False, indent=2, default=str)
        print(f"已保存到: {maobidao_file}")
    else:
        print("❌ 猫笔刀采集失败")
        return

    # ============================================================
    # 步骤2: 导入数字生命卡兹克的风格样本
    # ============================================================
    print("\n步骤2/3: 导入【数字生命卡兹克】的风格样本")
    print("-" * 60)

    # 优先使用搜狐采集的文章，如果没有则使用手动导入的
    kazike_dirs = ["data/kazike_sohu", "data/kazike_articles"]
    kazike_dir = None

    for dir_path in kazike_dirs:
        if os.path.exists(dir_path):
            kazike_dir = dir_path
            print(f"找到文章目录: {kazike_dir}")
            break

    if not kazike_dir:
        print(f"⚠️  文章目录不存在")
        print("\n请按以下步骤操作：")
        print("方式1（推荐）: 运行搜狐采集器")
        print("  python3 collectors/sohu_collector.py --limit 20")
        print("\n方式2: 手动导入")
        print("  python3 utils/manual_import.py")
        return

    kazike_articles = manual_importer.import_from_text_files(
        files_dir=kazike_dir,
        account_name="数字生命卡兹克"
    )

    if not kazike_articles:
        print(f"❌ 未找到文章，请先往 {kazike_dir} 添加文章")
        return

    print(f"✅ 成功导入 {len(kazike_articles)} 篇数字生命卡兹克文章")

    # 保存样本
    kazike_file = os.path.join("output/samples", "kazike_samples.json")
    with open(kazike_file, 'w', encoding='utf-8') as f:
        json.dump(kazike_articles, f, ensure_ascii=False, indent=2, default=str)
    print(f"已保存到: {kazike_file}")

    # ============================================================
    # 步骤3: 分析和融合风格
    # ============================================================
    print("\n步骤3/3: 分析和融合风格")
    print("-" * 60)

    style_samples = {
        "猫笔刀": maobidao_articles,
        "数字生命卡兹克": kazike_articles
    }

    weights = {
        "猫笔刀": 0.3,
        "数字生命卡兹克": 0.7
    }

    print("权重配置: 30% 猫笔刀 + 70% 数字生命卡兹克")
    print("正在分析风格...")

    merged_style = style_analyzer.analyze_and_merge_styles(
        style_samples=style_samples,
        weights=weights
    )

    # 保存风格特征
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

    # ============================================================
    # 完成
    # ============================================================
    print("\n" + "=" * 60)
    print("风格配置完成！")
    print("=" * 60)

    print("\n融合风格概览:")
    print("-" * 60)
    print(f"文章结构: {merged_style.get('structure', '')}")
    print(f"语言风格: {merged_style.get('language', '')}")
    print(f"融合策略: {merged_style.get('fusion_strategy', '')}")

    if 'typical_sentences' in merged_style:
        print("\n典型句式:")
        for i, sentence in enumerate(merged_style['typical_sentences'][:3], 1):
            print(f"  {i}. {sentence}")

    print("\n" + "=" * 60)
    print("后续使用:")
    print("=" * 60)
    print("""
现在可以开始生成文章了！

使用方法:
  python generate_article.py "你的话题"

示例:
  python generate_article.py "GPT-5什么时候发布"
  python generate_article.py "AI能否取代程序员" -w "1000-1500"

更多选项:
  python generate_article.py --help
""")


if __name__ == "__main__":
    try:
        setup_writing_style()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
