"""
风格分析模块
使用大模型分析目标公众号的写作风格
"""
from typing import List, Dict
import json
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate


class StyleAnalyzer:
    """文章风格分析器"""

    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview", base_url: str = None):
        llm_kwargs = {
            "api_key": api_key,
            "model": model,
            "temperature": 0.3  # 较低温度确保分析一致性
        }
        if base_url:
            llm_kwargs["base_url"] = base_url

        self.llm = ChatOpenAI(**llm_kwargs)

    def analyze_writing_style(self, articles: List[Dict]) -> Dict:
        """
        分析文章风格特征

        Args:
            articles: 文章列表

        Returns:
            风格特征字典
        """
        print("\n开始风格分析...")

        # 构建分析prompt
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的文本风格分析师。
请仔细阅读以下公众号文章样本，深入分析其写作风格特征。

分析维度包括：
1. **文章结构**：开头方式、段落组织、结尾特点
2. **语言风格**：用词习惯、句式特点、语气特色
3. **表达手法**：比喻、金句、emoji使用、数据引用方式
4. **排版特点**：标题层级、列表使用、引用格式、分隔符使用
5. **内容特色**：关注领域、观点态度、信息密度

请输出JSON格式的风格分析报告。"""),
            ("human", """以下是{count}篇文章样本：

{articles_text}

请分析上述文章的风格特征，以JSON格式输出，包含：
- structure: 文章结构特点
- language: 语言风格
- expression: 表达手法
- format: 排版特点
- content: 内容特色
- typical_sentences: 3-5个典型句式示例
- keywords: 高频关键词列表(10个)
""")
        ])

        # 准备文章文本
        articles_text = self._prepare_articles_text(articles[:10])  # 限制10篇避免token超限

        try:
            # 调用LLM分析
            chain = prompt_template | self.llm
            response = chain.invoke({
                "count": len(articles[:10]),
                "articles_text": articles_text
            })

            # 解析返回的JSON
            style_features = self._parse_style_response(response.content)

            print("风格分析完成!")
            return style_features

        except Exception as e:
            print(f"风格分析失败: {str(e)}")
            return self._get_default_style()

    def _prepare_articles_text(self, articles: List[Dict]) -> str:
        """准备用于分析的文章文本"""
        text_parts = []
        for i, article in enumerate(articles, 1):
            text_parts.append(f"\n{'='*50}")
            text_parts.append(f"文章 {i}: {article['title']}")
            text_parts.append(f"{'='*50}")
            # 限制每篇文章长度
            content = article['content'][:2000]
            text_parts.append(content)

        return '\n'.join(text_parts)

    def _parse_style_response(self, response_text: str) -> Dict:
        """解析LLM返回的风格分析结果"""
        try:
            # 尝试提取JSON
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return self._get_default_style()

        except json.JSONDecodeError:
            print("JSON解析失败，使用默认风格")
            return self._get_default_style()

    def _get_default_style(self) -> Dict:
        """返回默认风格模板（猫笔刀风格）"""
        return {
            "structure": "通常以当日热点或个人观察开头，中间展开分析，结尾常用'就这些吧，发射'收尾",
            "language": "口语化、直白犀利，不拐弯抹角，敢说真话",
            "expression": "善用数据支撑观点，夹杂一些调侃和吐槽，偶尔使用emoji",
            "format": "分段清晰，使用'……'作为分隔，序号列举观点",
            "content": "聚焦财经、股市、时事热点，观点独立，敢于批评",
            "typical_sentences": [
                "今天的话题就从xxx说起",
                "其实这个逻辑很简单",
                "就这些吧，发射。",
                "有意思的是...",
                "说实话..."
            ],
            "keywords": ["股市", "a股", "政策", "美股", "公司", "市场", "投资", "经济", "数据", "涨跌"]
        }

    def generate_style_prompt(self, style_features: Dict, examples: List[Dict] = None) -> str:
        """
        根据风格特征生成写作指导prompt

        Args:
            style_features: 风格特征字典
            examples: 可选的示例文章

        Returns:
            风格化写作的system prompt
        """
        prompt_parts = [
            "你是一位专业的公众号内容创作者，需要严格模仿以下风格特征：\n",
            f"【文章结构】{style_features.get('structure', '')}",
            f"【语言风格】{style_features.get('language', '')}",
            f"【表达手法】{style_features.get('expression', '')}",
            f"【排版特点】{style_features.get('format', '')}",
            f"【内容特色】{style_features.get('content', '')}\n",
            "【典型句式】"
        ]

        for sentence in style_features.get('typical_sentences', []):
            prompt_parts.append(f"- {sentence}")

        prompt_parts.append("\n【写作要求】")
        prompt_parts.append("1. 严格遵循上述风格特征")
        prompt_parts.append("2. 保持原有的语言习惯和表达方式")
        prompt_parts.append("3. 模仿相似的文章结构和段落组织")
        prompt_parts.append("4. 使用相同的标点和排版风格")

        if examples:
            prompt_parts.append("\n【参考示例】")
            for i, example in enumerate(examples[:2], 1):
                prompt_parts.append(f"\n示例{i}《{example['title']}》")
                prompt_parts.append(example['content'][:500] + "...")

        return '\n'.join(prompt_parts)


# 测试代码
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()

    # 模拟文章数据
    test_articles = [
        {
            "title": "今天说说美股",
            "content": "今天美股又跌了，纳斯达克跌了2%。其实这个逻辑很简单，就是市场预期美联储不会降息了。说实话，这波跌得挺正常的。就这些吧，发射。"
        }
    ]

    analyzer = StyleAnalyzer(api_key=os.getenv("OPENAI_API_KEY"))

    # 测试风格分析
    style = analyzer.analyze_writing_style(test_articles)
    print("\n风格分析结果:")
    print(json.dumps(style, ensure_ascii=False, indent=2))

    # 生成prompt
    prompt = analyzer.generate_style_prompt(style)
    print("\n生成的风格prompt:")
    print(prompt)
