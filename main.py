"""
主程序入口
完整的公众号文章生成流程
"""
import os
import yaml
import json
from datetime import datetime
from dotenv import load_dotenv

from collectors.rss_collector import WeChatRSSCollector
from core.style_analyzer import StyleAnalyzer
from core.rag_engine import RAGEngine


class ArticleGenerator:
    """文章生成器主类"""

    def __init__(self, config_path: str = "config/rss_sources.yaml"):
        # 加载环境变量
        load_dotenv()
        self.api_key = os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError("请在.env文件中设置OPENAI_API_KEY")

        # 加载配置
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # 初始化模块
        self.rss_collector = WeChatRSSCollector()
        self.style_analyzer = StyleAnalyzer(api_key=self.api_key)
        self.rag_engine = RAGEngine(api_key=self.api_key)

        # 存储风格特征
        self.style_features = None
        self.style_prompt = None

    def step1_collect_target_style(self):
        """步骤1: 采集目标公众号风格样本"""
        print("\n" + "="*60)
        print("步骤1: 采集目标公众号风格样本")
        print("="*60)

        target = self.config['target_account']
        articles = self.rss_collector.fetch_target_style_samples(
            rss_url=target['rss_url'],
            count=target['style_samples_count']
        )

        if not articles:
            raise Exception("未能采集到样本文章")

        # 保存样本
        self._save_samples(articles, "target_style_samples.json")

        return articles

    def step2_analyze_style(self, articles):
        """步骤2: 分析写作风格"""
        print("\n" + "="*60)
        print("步骤2: 分析写作风格")
        print("="*60)

        self.style_features = self.style_analyzer.analyze_writing_style(articles)

        # 生成风格prompt
        self.style_prompt = self.style_analyzer.generate_style_prompt(
            style_features=self.style_features,
            examples=articles[:2]  # 提供2篇示例
        )

        # 保存风格分析结果
        self._save_style_analysis()

        print("\n风格特征:")
        print(json.dumps(self.style_features, ensure_ascii=False, indent=2))

        return self.style_features

    def step3_collect_reference_materials(self, topic: str):
        """步骤3: 采集参考素材"""
        print("\n" + "="*60)
        print(f"步骤3: 采集参考素材 - 主题: {topic}")
        print("="*60)

        all_articles = []

        # 从配置的RSS源采集
        for category, sources in self.config['reference_sources'].items():
            print(f"\n正在采集【{category}】类别素材...")

            for source in sources:
                articles = self.rss_collector.fetch_articles(
                    rss_url=source['rss_url'],
                    limit=5  # 每个源限制5篇
                )
                all_articles.extend(articles)

        print(f"\n共采集 {len(all_articles)} 篇参考素材")

        # 保存素材
        self._save_samples(all_articles, f"reference_materials_{datetime.now().strftime('%Y%m%d')}.json")

        return all_articles

    def step4_build_knowledge_base(self, articles):
        """步骤4: 构建知识库"""
        print("\n" + "="*60)
        print("步骤4: 构建知识库")
        print("="*60)

        self.rag_engine.build_knowledge_base(articles)

    def step5_generate_article(self, topic: str, requirements: str = ""):
        """步骤5: 生成文章"""
        print("\n" + "="*60)
        print(f"步骤5: 生成文章 - {topic}")
        print("="*60)

        if not self.style_prompt:
            raise Exception("请先完成风格分析")

        # 检索相关素材
        retrieved_docs = self.rag_engine.retrieve_relevant_content(topic, k=8)

        if not retrieved_docs:
            print("警告: 未检索到相关素材，将使用基础知识生成")

        # 生成文章
        article = self.rag_engine.generate_article(
            topic=topic,
            style_prompt=self.style_prompt,
            retrieved_docs=retrieved_docs,
            requirements=requirements
        )

        # 保存文章
        self._save_article(topic, article)

        return article

    def _save_samples(self, articles, filename):
        """保存采集的样本"""
        output_dir = "output/samples"
        os.makedirs(output_dir, exist_ok=True)

        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2, default=str)

        print(f"样本已保存: {filepath}")

    def _save_style_analysis(self):
        """保存风格分析结果"""
        output_dir = "output/style"
        os.makedirs(output_dir, exist_ok=True)

        # 保存特征
        with open(f"{output_dir}/style_features.json", 'w', encoding='utf-8') as f:
            json.dump(self.style_features, f, ensure_ascii=False, indent=2)

        # 保存prompt
        with open(f"{output_dir}/style_prompt.txt", 'w', encoding='utf-8') as f:
            f.write(self.style_prompt)

        print(f"风格分析已保存到: {output_dir}/")

    def _save_article(self, topic, article):
        """保存生成的文章"""
        output_dir = "output/articles"
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{topic[:20]}.txt"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"主题: {topic}\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*60 + "\n\n")
            f.write(article)

        print(f"\n文章已保存: {filepath}")

    def run_full_pipeline(self, topic: str, requirements: str = ""):
        """
        运行完整流程

        Args:
            topic: 选题
            requirements: 额外要求
        """
        print("\n" + "#"*60)
        print(f"# 猫笔刀风格文章生成器 - 完整流程")
        print(f"# 选题: {topic}")
        print("#"*60)

        try:
            # 1. 采集风格样本（首次运行）
            style_articles = self.step1_collect_target_style()

            # 2. 分析风格
            self.step2_analyze_style(style_articles)

            # 3. 采集参考素材
            reference_articles = self.step3_collect_reference_materials(topic)

            # 4. 构建知识库
            self.step4_build_knowledge_base(reference_articles)

            # 5. 生成文章
            article = self.step5_generate_article(topic, requirements)

            print("\n" + "#"*60)
            print("# 生成完成！")
            print("#"*60)
            print(f"\n{article}")

            return article

        except Exception as e:
            print(f"\n❌ 流程执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """主函数"""
    # 创建生成器
    generator = ArticleGenerator()

    # 示例：生成一篇关于美股的文章
    topic = "今天美股大跌，市场发生了什么"
    requirements = """
    1. 分析跌幅和原因
    2. 提及主要科技股表现
    3. 给出后市看法
    4. 保持猫笔刀犀利直白的风格
    """

    # 运行完整流程
    article = generator.run_full_pipeline(topic, requirements)


if __name__ == "__main__":
    main()
