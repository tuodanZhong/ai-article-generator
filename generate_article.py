"""
文章生成主程序
根据用户指定的话题生成文章
"""
import os
import json
import argparse
from datetime import datetime
from dotenv import load_dotenv

from collectors.rss_collector import WeChatRSSCollector
from collectors.enhanced_collector import EnhancedCollector
from core.multi_style_analyzer import MultiStyleAnalyzer
from core.rag_engine import RAGEngine

# 加载环境变量
load_dotenv()


class ArticleGenerationService:
    """文章生成服务"""

    def __init__(self):
        """初始化服务"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("❌ 请先在.env文件中配置OPENAI_API_KEY")

        # 获取API配置
        api_base = os.getenv("OPENAI_API_BASE")
        model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")

        self.rss_collector = WeChatRSSCollector()
        self.enhanced_collector = EnhancedCollector(
            firecrawl_api_key=os.getenv("FIRECRAWL_API_KEY")
        )
        self.rag_engine = RAGEngine(
            api_key=api_key,
            model=model,
            base_url=api_base
        )

        # 加载已保存的风格prompt
        self.style_prompt = self._load_style_prompt()

    def _load_style_prompt(self) -> str:
        """加载已分析的风格prompt"""
        prompt_file = "output/style/merged_style_prompt.txt"

        if os.path.exists(prompt_file):
            with open(prompt_file, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            print("⚠️  未找到风格prompt文件，请先运行setup_style.py")
            return ""

    def collect_reference_materials(self, topic: str) -> list:
        """
        根据话题采集参考素材

        新策略：使用增强收集器从多个渠道采集

        Args:
            topic: 用户指定的话题

        Returns:
            参考文章列表
        """
        print(f"\n正在为话题【{topic}】采集参考素材...")

        reference_articles = []

        # 方案1: 使用增强收集器从多渠道采集
        try:
            print("\n🔍 启动多渠道搜索...")
            results = self.enhanced_collector.collect_all_sources(
                topic=topic,
                limit_per_source=3  # 每个渠道3篇,总共最多15篇
            )

            # 合并所有渠道的结果
            reference_articles = self.enhanced_collector.merge_results(results)

            # 保存搜索结果
            if reference_articles:
                self.enhanced_collector.save_results(results, topic)

        except Exception as e:
            print(f"\n⚠️  多渠道搜索失败: {str(e)}")

        # 方案2: 如果搜索失败,使用RSS备份
        if not reference_articles:
            print("\n⚠️  多渠道搜索未获取到内容,尝试RSS源...")
            ai_sources = [
                ("机器之心", "https://rsshub.app/jiqizhixin/latest"),
                ("量子位", "https://rsshub.app/qbitai"),
            ]

            for source_name, rss_url in ai_sources:
                articles = self.rss_collector.fetch_articles(rss_url, limit=3)
                if articles:
                    reference_articles.extend(articles)
                    print(f"  ✅ {source_name}: {len(articles)} 篇")

        # 方案3: 最后备份 - 使用样本文章
        if not reference_articles:
            print("\n⚠️  所有实时采集失败,使用已保存的样本文章...")
            samples_dir = "output/samples"

            # 加载猫笔刀样本
            maobidao_file = os.path.join(samples_dir, "maobidao_samples.json")
            if os.path.exists(maobidao_file):
                with open(maobidao_file, 'r', encoding='utf-8') as f:
                    maobidao_samples = json.load(f)
                    reference_articles.extend(maobidao_samples[:5])
                    print(f"  ✅ 猫笔刀样本: {len(maobidao_samples[:5])} 篇")

            # 加载卡兹克样本
            kazike_file = os.path.join(samples_dir, "kazike_samples.json")
            if os.path.exists(kazike_file):
                with open(kazike_file, 'r', encoding='utf-8') as f:
                    kazike_samples = json.load(f)
                    reference_articles.extend(kazike_samples[:5])
                    print(f"  ✅ 卡兹克样本: {len(kazike_samples[:5])} 篇")

        print(f"\n✅ 共准备 {len(reference_articles)} 篇参考素材\n")

        return reference_articles

    def generate_article(
        self,
        topic: str,
        requirements: str = "",
        word_count: str = "1500-2000",
        use_depth_enhancement: bool = True,
        generation_mode: str = "two_stage"
    ) -> str:
        """
        根据话题生成文章（支持深度增强）

        Args:
            topic: 用户指定的话题
            requirements: 额外要求（可选）
            word_count: 字数要求（默认1500-2000字）
            use_depth_enhancement: 是否使用深度增强（默认True）
            generation_mode: 生成模式
                - "standard": 标准单次生成
                - "two_stage": 两阶段生成（大纲+展开）【推荐，默认】
                - "post_enhance": 标准生成+后处理增强

        Returns:
            生成的文章
        """
        if not self.style_prompt:
            raise ValueError("风格未配置，请先运行 python setup_style.py")

        # 1. 采集参考素材
        reference_articles = self.collect_reference_materials(topic)

        # 2. 构建知识库
        print("\n正在构建知识库...")
        self.rag_engine.build_knowledge_base(reference_articles)

        # 3. 检索相关内容
        print(f"\n正在检索与【{topic}】相关的内容...")
        retrieved_docs = self.rag_engine.retrieve_relevant_content(
            query=topic,
            k=5
        )
        print(f"✅ 检索到 {len(retrieved_docs)} 篇相关文章")

        # 4. 生成文章
        print("\n正在生成文章...")
        print(f"📝 生成模式: {generation_mode}")
        print(f"🚀 深度增强: {'启用' if use_depth_enhancement else '禁用'}")

        # 构建完整的要求
        full_requirements = f"""
字数要求: {word_count}字

{requirements if requirements else ''}

注意事项:
1. 基于检索到的最新资讯
2. 保持猫笔刀的犀利直白风格
3. 体现数字生命卡兹克的技术深度
4. 对读者有启发性和实用价值
5. 每个观点需要充分展开，包含数据、案例和深度分析
"""

        article = self.rag_engine.generate_article(
            topic=topic,
            style_prompt=self.style_prompt,
            retrieved_docs=retrieved_docs,
            requirements=full_requirements.strip(),
            use_depth_enhancement=use_depth_enhancement,
            generation_mode=generation_mode
        )

        # 5. 保存文章
        articles_dir = "output/articles"
        os.makedirs(articles_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_'))[:30]
        article_file = os.path.join(
            articles_dir,
            f"{timestamp}_{safe_topic}.txt"
        )

        with open(article_file, 'w', encoding='utf-8') as f:
            f.write(f"话题: {topic}\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"字数: {len(article)} 字\n")
            f.write(f"风格: 30% 猫笔刀 + 70% 数字生命卡兹克\n")
            f.write("=" * 60 + "\n\n")
            f.write(article)

        print(f"\n✅ 文章已保存: {article_file}")

        return article


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description="根据指定话题生成文章（支持深度增强）")
    parser.add_argument("topic", help="文章话题")
    parser.add_argument(
        "-r", "--requirements",
        default="",
        help="额外要求（可选）"
    )
    parser.add_argument(
        "-w", "--word-count",
        default="1500-2000",
        help="字数要求（默认1500-2000）"
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["standard", "two_stage", "post_enhance"],
        default="two_stage",
        help="生成模式: standard(标准), two_stage(两阶段,推荐), post_enhance(后处理增强)"
    )
    parser.add_argument(
        "--no-depth",
        action="store_true",
        help="禁用深度增强"
    )

    args = parser.parse_args()

    try:
        service = ArticleGenerationService()

        print("=" * 60)
        print("文章生成服务（深度增强版）")
        print("=" * 60)
        print(f"话题: {args.topic}")
        if args.requirements:
            print(f"要求: {args.requirements}")
        print(f"字数: {args.word_count}")
        print(f"生成模式: {args.mode}")
        print(f"深度增强: {'禁用' if args.no_depth else '启用'}")
        print("=" * 60)

        article = service.generate_article(
            topic=args.topic,
            requirements=args.requirements,
            word_count=args.word_count,
            use_depth_enhancement=not args.no_depth,
            generation_mode=args.mode
        )

        print("\n" + "=" * 60)
        print("生成的文章:")
        print("=" * 60)
        print(article)

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
