"""
RAG引擎模块
基于检索增强生成的内容创作
"""
from typing import List, Dict
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document
from .depth_enhancer import DepthEnhancer


class RAGEngine:
    """检索增强生成引擎"""

    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview", base_url: str = None, persist_directory: str = "./chroma_db"):
        self.api_key = api_key
        self.persist_directory = persist_directory

        # 初始化Embedding模型
        # 如果是DeepSeek API，使用本地HuggingFace模型
        # DeepSeek不支持embeddings API
        if base_url and "deepseek" in base_url:
            print("使用本地HuggingFace Embedding模型...")
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
        else:
            # OpenAI API使用官方embeddings
            embedding_kwargs = {"api_key": api_key}
            if base_url:
                embedding_kwargs["base_url"] = base_url
            self.embeddings = OpenAIEmbeddings(**embedding_kwargs)

        # 初始化向量数据库
        self.vectorstore = None

        # 初始化LLM
        llm_kwargs = {
            "api_key": api_key,
            "model": model,
            "temperature": 0.7
        }
        if base_url:
            llm_kwargs["base_url"] = base_url

        self.llm = ChatOpenAI(**llm_kwargs)

        # 初始化深度增强器
        self.depth_enhancer = DepthEnhancer(self.llm)

    def build_knowledge_base(self, articles: List[Dict]):
        """
        构建知识库

        Args:
            articles: 文章列表
        """
        print(f"\n正在构建知识库，共 {len(articles)} 篇文章...")

        # 转换为Document对象
        documents = []
        for article in articles:
            doc = Document(
                page_content=article['content'],
                metadata={
                    'title': article['title'],
                    'link': article.get('link', ''),
                    'author': article.get('author', ''),
                    'published': str(article.get('published', ''))
                }
            )
            documents.append(doc)

        # 创建向量数据库
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )

        print("知识库构建完成!")

    def retrieve_relevant_content(self, query: str, k: int = 5) -> List[Dict]:
        """
        检索相关内容

        Args:
            query: 查询文本（通常是选题）
            k: 返回文档数量

        Returns:
            相关文章列表
        """
        if not self.vectorstore:
            print("警告: 知识库未初始化")
            return []

        print(f"\n正在检索与『{query}』相关的内容...")

        # 相似度搜索
        results = self.vectorstore.similarity_search(query, k=k)

        retrieved_docs = []
        for i, doc in enumerate(results, 1):
            retrieved_docs.append({
                'content': doc.page_content,
                'title': doc.metadata.get('title', ''),
                'source': doc.metadata.get('author', ''),
                'relevance_rank': i
            })
            print(f"  {i}. {doc.metadata.get('title', '未知标题')}")

        return retrieved_docs

    def generate_article(
        self,
        topic: str,
        style_prompt: str,
        retrieved_docs: List[Dict],
        requirements: str = "",
        use_depth_enhancement: bool = True,
        generation_mode: str = "two_stage"
    ) -> str:
        """
        生成文章（支持深度增强）

        Args:
            topic: 选题/主题
            style_prompt: 风格指导prompt
            retrieved_docs: 检索到的参考素材
            requirements: 额外要求
            use_depth_enhancement: 是否使用深度增强（默认True）
            generation_mode: 生成模式
                - "standard": 标准单次生成
                - "two_stage": 两阶段生成（大纲+展开）【推荐】
                - "post_enhance": 标准生成+后处理增强

        Returns:
            生成的文章内容
        """
        print(f"\n开始生成文章...")
        print(f"生成模式: {generation_mode}")
        print(f"深度增强: {'启用' if use_depth_enhancement else '禁用'}")

        # 根据模式选择生成方法
        if generation_mode == "two_stage" and use_depth_enhancement:
            # 方案2：两阶段生成
            article = self.depth_enhancer.generate_with_two_stage(
                topic=topic,
                style_prompt=style_prompt,
                retrieved_docs=retrieved_docs,
                requirements=requirements
            )

        elif generation_mode == "post_enhance":
            # 标准生成 + 后处理增强
            article = self._standard_generate(
                topic, style_prompt, retrieved_docs, requirements
            )
            if use_depth_enhancement:
                # 方案3：后处理增强
                article = self.depth_enhancer.enhance_article_post_generation(
                    article=article,
                    style_prompt=style_prompt
                )

        else:
            # 标准单次生成
            article = self._standard_generate(
                topic, style_prompt, retrieved_docs, requirements
            )

        return article

    def _standard_generate(
        self,
        topic: str,
        style_prompt: str,
        retrieved_docs: List[Dict],
        requirements: str
    ) -> str:
        """
        标准生成方法（原有逻辑）

        Args:
            topic: 选题
            style_prompt: 风格指导
            retrieved_docs: 参考素材
            requirements: 额外要求

        Returns:
            生成的文章
        """
        # 构建上下文
        context_parts = []
        for i, doc in enumerate(retrieved_docs[:5], 1):
            context_parts.append(f"\n【参考素材{i}】")
            context_parts.append(f"标题: {doc['title']}")
            context_parts.append(f"内容: {doc['content'][:500]}...")

        context = '\n'.join(context_parts)

        # 构建生成prompt
        system_message = style_prompt
        human_message = f"""请基于以下选题和参考素材，创作一篇符合风格要求的公众号文章。

【选题】
{topic}

【参考素材】
{context}

【写作要求】
{requirements or '无特殊要求'}

**重要：文章字数必须达到要求，每个观点需要充分展开论述。**

请直接输出文章内容，包括：
1. 吸引人的标题
2. 引人入胜的开头（100-150字）
3. 5-7个核心观点（每个观点200-300字，需要包含：
   - 具体数据或案例支撑
   - 个人分析和见解
   - 与读者相关的实际影响）
4. 符合风格的结尾（100-150字）

注意事项：
- **严格遵循system prompt中的风格特征**
- **文章字数务必达到要求，不要草草收尾**
- 基于参考素材，但要有自己的观点
- 保持逻辑清晰，论据充分
- 每个观点充分展开，避免简单罗列
- 适当使用数字列表和项目符号
"""

        try:
            # 生成文章
            from langchain.schema import SystemMessage, HumanMessage
            messages = [
                SystemMessage(content=system_message),
                HumanMessage(content=human_message)
            ]
            response = self.llm.invoke(messages)

            article = response.content
            print("文章生成完成!")

            return article

        except Exception as e:
            print(f"文章生成失败: {str(e)}")
            return ""

    def generate_outline_first(self, topic: str, style_prompt: str, retrieved_docs: List[Dict]) -> str:
        """
        先生成大纲再扩写（适合长文）

        Args:
            topic: 选题
            style_prompt: 风格指导
            retrieved_docs: 参考素材

        Returns:
            完整文章
        """
        print("\n采用两阶段生成...")

        # 阶段1: 生成大纲
        outline_prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一位专业的内容策划师"),
            ("human", """基于选题『{topic}』和以下素材，设计一个文章大纲：

{context}

大纲要求：
- 3-5个核心观点
- 每个观点下有2-3个支撑论据
- 注明使用哪些素材

输出格式：
一、标题
二、开头（30字概述）
三、核心观点
  1. xxx（素材：xxx）
  2. xxx（素材：xxx）
四、结尾（30字概述）
""")
        ])

        context = '\n'.join([f"{i}. {doc['title']}" for i, doc in enumerate(retrieved_docs, 1)])

        chain = outline_prompt | self.llm
        outline_response = chain.invoke({"topic": topic, "context": context})
        outline = outline_response.content

        print("大纲生成完成:")
        print(outline)

        # 阶段2: 基于大纲扩写
        expand_prompt = ChatPromptTemplate.from_messages([
            ("system", style_prompt),
            ("human", """请基于以下大纲，扩写成完整的文章：

{outline}

【参考素材】
{detailed_context}

要求：
- 严格按大纲结构展开
- 保持风格一致
- 充实每个观点的论述
""")
        ])

        detailed_context = '\n'.join([
            f"\n{doc['title']}\n{doc['content'][:300]}..."
            for doc in retrieved_docs[:5]
        ])

        chain = expand_prompt | self.llm
        article_response = chain.invoke({
            "outline": outline,
            "detailed_context": detailed_context
        })

        return article_response.content


# 测试代码
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()

    # 初始化RAG引擎
    rag = RAGEngine(api_key=os.getenv("OPENAI_API_KEY"))

    # 模拟知识库数据
    test_articles = [
        {
            "title": "美股今日暴跌",
            "content": "今天美股出现罕见暴跌，纳指跌超3%。主要原因是美联储释放鹰派信号，市场预期利率将维持高位更长时间。科技股首当其冲，英伟达跌5%，特斯拉跌4%。",
            "author": "财经网",
            "published": "2025-10-15"
        }
    ]

    # 构建知识库
    rag.build_knowledge_base(test_articles)

    # 检索相关内容
    topic = "美股为什么跌了"
    docs = rag.retrieve_relevant_content(topic)

    print(f"\n检索到 {len(docs)} 篇相关文档")
