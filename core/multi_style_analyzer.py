"""
多风格融合分析器
支持融合多个公众号的写作风格
"""
from typing import List, Dict
import json
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .style_analyzer import StyleAnalyzer


class MultiStyleAnalyzer(StyleAnalyzer):
    """多风格融合分析器"""

    def analyze_and_merge_styles(
        self,
        style_samples: Dict[str, List[Dict]],
        weights: Dict[str, float] = None
    ) -> Dict:
        """
        分析并融合多个公众号的风格

        Args:
            style_samples: {账号名: [文章列表]}
            weights: {账号名: 权重} 如 {"猫笔刀": 0.3, "数字生命卡兹克": 0.7}

        Returns:
            融合后的风格特征
        """
        print("\n开始多风格融合分析...")

        # 分别分析每个账号的风格
        individual_styles = {}
        for account_name, articles in style_samples.items():
            print(f"\n分析【{account_name}】的风格...")
            style = self.analyze_writing_style(articles)
            individual_styles[account_name] = style

        # 融合风格
        merged_style = self._merge_styles(individual_styles, weights)

        print("\n风格融合完成!")
        return merged_style

    def _merge_styles(
        self,
        styles: Dict[str, Dict],
        weights: Dict[str, float] = None
    ) -> Dict:
        """
        智能融合多个风格

        Args:
            styles: {账号名: 风格特征}
            weights: 权重配置

        Returns:
            融合后的风格
        """
        if not weights:
            # 默认平均分配权重
            weights = {name: 1.0/len(styles) for name in styles.keys()}

        # 构建融合prompt
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的内容策略分析师。
请基于多个公众号的风格特征，融合出一个新的、协调的写作风格。

融合原则：
1. 保留各个风格的优势特点
2. 按照权重比例融合
3. 避免风格冲突
4. 形成独特但自然的新风格
"""),
            ("human", """请融合以下公众号的写作风格：

{styles_description}

权重配置：
{weights_description}

请输出融合后的风格特征（JSON格式），包含：
- structure: 文章结构（如何融合两者的结构特点）
- language: 语言风格（如何平衡专业性和通俗性）
- expression: 表达手法（取长补短）
- format: 排版特点（最佳实践）
- content: 内容特色（融合主题）
- typical_sentences: 5个融合风格的典型句式
- keywords: 融合后的核心关键词(15个)
- fusion_strategy: 说明如何融合的策略
""")
        ])

        # 准备描述文本
        styles_desc = []
        for name, style in styles.items():
            styles_desc.append(f"\n【{name}】")
            styles_desc.append(f"结构: {style.get('structure', '')}")
            styles_desc.append(f"语言: {style.get('language', '')}")
            styles_desc.append(f"表达: {style.get('expression', '')}")
            styles_desc.append(f"排版: {style.get('format', '')}")
            styles_desc.append(f"内容: {style.get('content', '')}")

        weights_desc = '\n'.join([f"- {name}: {weight*100}%" for name, weight in weights.items()])

        try:
            chain = prompt_template | self.llm
            response = chain.invoke({
                "styles_description": '\n'.join(styles_desc),
                "weights_description": weights_desc
            })

            merged = self._parse_style_response(response.content)

            # 添加原始风格引用
            merged['source_styles'] = {
                name: {
                    'weight': weights.get(name, 0),
                    'key_features': style
                }
                for name, style in styles.items()
            }

            return merged

        except Exception as e:
            print(f"风格融合失败: {str(e)}")
            return self._get_default_merged_style()

    def _get_default_merged_style(self) -> Dict:
        """返回默认融合风格（猫笔刀 + 数字生命卡兹克）"""
        return {
            "structure": "开头引入热点或现象，中间深入技术解析或观点论述，结尾留有思考空间或行动建议",
            "language": "专业术语与口语化表达结合，既有深度又接地气，避免过度学术化",
            "expression": "数据图表 + 案例故事 + 个人观点，善用比喻降低理解门槛，偶尔幽默调侃",
            "format": "清晰的小标题分段，善用列表和引用框，代码片段用代码块",
            "content": "聚焦AI前沿技术、实用工具、行业洞察，保持独立思考和批判精神",
            "typical_sentences": [
                "说实话，这个技术/现象背后的逻辑其实很简单...",
                "有意思的是，这次AI的进展超出了很多人的预期",
                "从技术角度来看，xxx的实现原理是...",
                "这对普通人意味着什么呢？",
                "就这些吧，希望能激发你对AI的好奇。"
            ],
            "keywords": [
                "AI", "大模型", "ChatGPT", "技术", "应用",
                "工具", "前沿", "趋势", "实践", "思考",
                "产品", "体验", "效率", "创新", "未来"
            ],
            "fusion_strategy": "融合猫笔刀的犀利直白表达 + 数字生命卡兹克的科技前沿深度，形成既专业又亲切的AI科普风格"
        }

    def generate_fusion_prompt(
        self,
        merged_style: Dict,
        content_focus: str = "AI相关"
    ) -> str:
        """
        生成融合风格的写作指导prompt

        Args:
            merged_style: 融合后的风格特征
            content_focus: 内容聚焦方向

        Returns:
            System prompt
        """
        prompt_parts = [
            f"你是一位专业的{content_focus}内容创作者，写作风格融合了多位知名博主的特点。\n",
            "【融合风格特征】",
            f"文章结构：{merged_style.get('structure', '')}",
            f"语言风格：{merged_style.get('language', '')}",
            f"表达手法：{merged_style.get('expression', '')}",
            f"排版特点：{merged_style.get('format', '')}",
            f"内容特色：{merged_style.get('content', '')}\n",
            "【典型句式】"
        ]

        for sentence in merged_style.get('typical_sentences', []):
            prompt_parts.append(f"- {sentence}")

        prompt_parts.append("\n【核心关键词】")
        keywords = merged_style.get('keywords', [])
        prompt_parts.append(", ".join(keywords))

        if 'fusion_strategy' in merged_style:
            prompt_parts.append(f"\n【融合策略】{merged_style['fusion_strategy']}")

        if 'source_styles' in merged_style:
            prompt_parts.append("\n【风格来源】")
            for name, info in merged_style['source_styles'].items():
                weight = info['weight'] * 100
                prompt_parts.append(f"- {name} ({weight:.0f}%)")

        prompt_parts.append("\n【写作要求】")
        prompt_parts.append("1. 严格遵循融合后的风格特征")
        prompt_parts.append("2. 保持专业性和可读性的平衡")
        prompt_parts.append("3. 既要有深度思考，也要接地气表达")
        prompt_parts.append("4. 激发读者的好奇心和行动力")

        return '\n'.join(prompt_parts)


# 测试代码
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()

    # 模拟两个账号的风格数据
    test_samples = {
        "猫笔刀": [
            {
                "title": "今天说说美股",
                "content": "今天美股又跌了。其实这个逻辑很简单，就是市场预期变了。说实话，这波跌得挺正常的。就这些吧，发射。"
            }
        ],
        "数字生命卡兹克": [
            {
                "title": "GPT-5来了吗",
                "content": "最近OpenAI有些新动向值得关注。从技术角度看，多模态能力的提升是关键。有意思的是，这次升级可能改变我们的工作方式。希望能激发你对AI的好奇。"
            }
        ]
    }

    # 权重配置
    weights = {
        "猫笔刀": 0.3,
        "数字生命卡兹克": 0.7
    }

    analyzer = MultiStyleAnalyzer(api_key=os.getenv("OPENAI_API_KEY"))

    # 融合分析
    merged_style = analyzer.analyze_and_merge_styles(test_samples, weights)

    print("\n融合后的风格:")
    print(json.dumps(merged_style, ensure_ascii=False, indent=2))

    # 生成prompt
    prompt = analyzer.generate_fusion_prompt(merged_style, "AI科技")
    print("\n融合风格prompt:")
    print(prompt)
