"""
深度增强模块
实现方案2（两阶段生成）+ 方案3（后处理增强）
"""
import re
from typing import List, Dict, Tuple
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage


class DepthEnhancer:
    """文章深度增强器"""

    def __init__(self, llm: ChatOpenAI):
        """
        初始化增强器

        Args:
            llm: LangChain的ChatOpenAI实例
        """
        self.llm = llm

    def identify_shallow_sections(self, text: str) -> List[Tuple[str, str, int]]:
        """
        识别需要深化的浅薄段落

        Args:
            text: 文章文本

        Returns:
            List of (section_title, section_content, paragraph_index)
        """
        print("\n🔍 正在识别需要深化的段落...")

        shallow_sections = []

        # 按标题分段（支持中文数字和阿拉伯数字）
        sections = re.split(r'\n([一二三四五六七八九十]|[\d]+)[\s、.．]', text)

        # 重新组合标题和内容
        combined_sections = []
        i = 1
        while i < len(sections):
            if i + 1 < len(sections):
                title_num = sections[i]
                # 找到标题的完整行
                content_parts = sections[i + 1].split('\n', 1)
                title = content_parts[0].strip() if content_parts else ""
                content = content_parts[1].strip() if len(content_parts) > 1 else ""

                combined_sections.append({
                    'title': f"{title_num}、{title}",
                    'content': content,
                    'index': i
                })
            i += 2

        # 检查每个段落
        for idx, section in enumerate(combined_sections):
            content = section['content']
            title = section['title']

            # 跳过标题本身和特别短的段落
            if len(content) < 50:
                continue

            # 分析段落质量
            issues = []

            # 1. 检查长度（少于200字认为偏短）
            if len(content) < 200:
                issues.append(f"内容较短（{len(content)}字）")

            # 2. 检查是否有具体数据
            has_numbers = bool(re.search(r'\d+%|\d+倍|\d+亿|\d+万|\d+\.\d+', content))
            if not has_numbers:
                issues.append("缺少具体数据")

            # 3. 检查是否有案例
            has_examples = any(keyword in content for keyword in
                             ['例如', '比如', '案例', '研究显示', '数据显示', '想象', '有个'])
            if not has_examples:
                issues.append("缺少具体案例")

            # 4. 检查是否有深度分析词汇
            depth_keywords = ['本质', '背后', '深层', '关键', '根源', '实际上', '更重要的是']
            has_depth = any(keyword in content for keyword in depth_keywords)
            if not has_depth:
                issues.append("缺少深度分析")

            # 如果有2个或以上的问题，标记为需要增强
            if len(issues) >= 2:
                shallow_sections.append((title, content, idx))
                print(f"  ⚠️ 第{idx+1}段需要增强: {title}")
                print(f"     问题: {', '.join(issues)}")

        print(f"\n✅ 识别出 {len(shallow_sections)} 个需要深化的段落\n")
        return shallow_sections

    def deep_rewrite_section(
        self,
        section_title: str,
        section_content: str,
        full_article_context: str,
        style_reference: str = ""
    ) -> str:
        """
        深度重写单个段落

        Args:
            section_title: 段落标题
            section_content: 段落内容
            full_article_context: 完整文章上下文（用于保持连贯）
            style_reference: 风格参考（可选）

        Returns:
            重写后的段落内容
        """
        print(f"\n✍️ 正在深度重写: {section_title}")

        system_message = f"""你是一位深度内容创作专家。你的任务是将浅薄的段落重写为深度的、有说服力的内容。

{style_reference if style_reference else ""}

**深度写作标准（参考"用户体验双刃剑"段落的质量）：**

1. **具体化数据支撑**
   - 每个观点必须有具体数据（百分比、倍数、具体数字）
   - 数据来源要明确（研究机构、案例、统计）

2. **案例化论证**
   - 至少包含1个具体案例或场景描述
   - 案例要有细节，能让读者产生"现场感"
   - 可以是真实案例或合理推演的场景

3. **类比深化理解**
   - 使用"股市/投资"思维进行类比（如：追涨杀跌、妖股、次贷危机等）
   - 类比要贴切，能帮助理解抽象概念

4. **多层次风险分析**
   - 不只停留在表面现象
   - 挖掘3层：表层现象 → 中层机制 → 深层影响
   - 指出隐藏的、系统性的风险

5. **字数要求**
   - 重写后至少500字
   - 充分展开，不要草草收尾

6. **保持原有结构**
   - 不要改变标题
   - 保持与全文的连贯性"""

        human_message = f"""请深度重写以下段落：

【段落标题】
{section_title}

【当前内容】
{section_content}

【全文上下文】（供参考，保持连贯）
{full_article_context[:1000]}...

**重写要求：**
1. 保留原标题，不要修改
2. 扩展到至少500字
3. 加入具体数据（至少2-3个数据点）
4. 加入具体案例或场景（至少1个）
5. 使用股市/投资类比深化理解
6. 进行多层次分析（表层→中层→深层）
7. 保持与全文的语气和风格一致

**参考标准：像"用户体验双刃剑"那段一样，要有深度、有数据、有案例、有分析。**

请直接输出重写后的内容，不要包含标题（标题会自动保留）："""

        try:
            messages = [
                SystemMessage(content=system_message),
                HumanMessage(content=human_message)
            ]
            response = self.llm.invoke(messages)
            enhanced_content = response.content.strip()

            print(f"  ✅ 重写完成（{len(section_content)}字 → {len(enhanced_content)}字）")
            return enhanced_content

        except Exception as e:
            print(f"  ❌ 重写失败: {str(e)}")
            return section_content  # 失败时返回原内容

    def enhance_article_post_generation(
        self,
        article: str,
        style_prompt: str = ""
    ) -> str:
        """
        方案3：后处理增强
        生成文章后，识别浅薄段落并深度重写

        Args:
            article: 原始文章
            style_prompt: 风格指导（可选）

        Returns:
            增强后的文章
        """
        print("\n" + "="*60)
        print("🚀 启动方案3：后处理深度增强")
        print("="*60)

        # 1. 识别需要增强的段落
        shallow_sections = self.identify_shallow_sections(article)

        if not shallow_sections:
            print("✅ 文章质量良好，无需额外增强")
            return article

        # 2. 逐个深度重写
        enhanced_article = article
        for title, content, idx in shallow_sections:
            enhanced_content = self.deep_rewrite_section(
                section_title=title,
                section_content=content,
                full_article_context=article,
                style_reference=style_prompt
            )

            # 替换原内容
            enhanced_article = enhanced_article.replace(content, enhanced_content)

        print("\n" + "="*60)
        print(f"✅ 后处理增强完成")
        print(f"📊 原文 {len(article)} 字 → 增强后 {len(enhanced_article)} 字")
        print("="*60 + "\n")

        return enhanced_article

    def generate_with_two_stage(
        self,
        topic: str,
        style_prompt: str,
        retrieved_docs: List[Dict],
        requirements: str = ""
    ) -> str:
        """
        方案2：两阶段生成（大纲 + 深度展开）

        Args:
            topic: 选题
            style_prompt: 风格指导
            retrieved_docs: 参考素材
            requirements: 额外要求

        Returns:
            生成的文章
        """
        print("\n" + "="*60)
        print("🚀 启动方案2：两阶段深度生成")
        print("="*60)

        # 构建参考素材上下文
        context_parts = []
        for i, doc in enumerate(retrieved_docs[:5], 1):
            context_parts.append(f"\n【参考素材{i}】")
            context_parts.append(f"标题: {doc['title']}")
            context_parts.append(f"内容: {doc['content'][:500]}...")
        context = '\n'.join(context_parts)

        # ========== 阶段1：生成大纲 ==========
        print("\n📝 阶段1：生成文章大纲...")

        outline_system = """你是一位资深内容策划师，擅长设计有深度的文章结构。"""

        outline_human = f"""基于以下选题和参考素材，设计一个深度文章大纲：

【选题】
{topic}

【参考素材】
{context}

【额外要求】
{requirements or '无特殊要求'}

**大纲设计要求：**

1. **识别3-5个核心论点**
   - 每个论点要有明确的论证角度
   - 标注需要哪种类型的数据支撑（统计数据/案例/研究）
   - 标注哪些部分需要"深度挖掘"

2. **为每个论点设计展开结构**
   - 观点陈述（是什么）
   - 数据/案例支撑（怎么证明）
   - 深度分析（为什么重要/有何影响）
   - 风险/机会点（延伸思考）

3. **标注重点深化部分**
   - 用【深度】标记需要重点展开的部分
   - 这些部分要求至少500字，需要多层次分析

**输出格式：**

一、标题：[吸引人的标题]

二、开头（100-150字）
概述：[用一句话说明核心观点]

三、核心论点

1. [论点1标题] 【深度】
   - 论证角度：[...]
   - 数据支撑类型：[具体数据/案例/研究]
   - 深化方向：[表层→中层→深层]
   - 预计字数：500字

2. [论点2标题]
   - 论证角度：[...]
   - 数据支撑类型：[...]
   - 预计字数：300字

[继续其他论点...]

四、结尾（100-150字）
总结方向：[...]

**总预计字数：[xxxx]字**

请生成大纲："""

        try:
            outline_messages = [
                SystemMessage(content=outline_system),
                HumanMessage(content=outline_human)
            ]
            outline_response = self.llm.invoke(outline_messages)
            outline = outline_response.content

            print("✅ 大纲生成完成：")
            print("-" * 60)
            print(outline)
            print("-" * 60)

        except Exception as e:
            print(f"❌ 大纲生成失败: {str(e)}")
            return ""

        # ========== 阶段2：逐节深度展开 ==========
        print("\n✍️ 阶段2：基于大纲深度展开...")

        expand_system = f"""{style_prompt}

**你现在要做的是：将大纲扩展成完整的深度文章。**

**深度写作标准：**

1. 每个观点必须充分展开，不要简单罗列
2. 标记了【深度】的部分，必须：
   - 包含至少2-3个具体数据点
   - 包含至少1个具体案例或场景
   - 使用股市/投资类比深化理解
   - 进行3层分析（表层现象→中层机制→深层影响）
   - 至少500字

3. 普通部分也要：
   - 有具体的论据支撑
   - 保持逻辑连贯
   - 至少200-300字

4. 整体要求：
   - 保持风格一致
   - 字数必须达到大纲预计的总字数
   - 不要草草收尾"""

        expand_human = f"""请基于以下大纲，扩写成完整的深度文章：

【大纲】
{outline}

【详细参考素材】
{context}

**扩写要求：**

1. 严格按照大纲的结构展开
2. 对于标记【深度】的部分，必须深度展开：
   - 具体数据（至少2-3个）
   - 具体案例（至少1个）
   - 股市/投资类比
   - 多层次分析
   - 至少500字

3. 其他部分也要充分论述，不要只写标题

4. 保持与风格prompt的一致性

5. 总字数达到大纲预计的字数范围

**特别提醒：参考"用户体验双刃剑"那段的深度和质量标准！**

请直接输出完整文章："""

        try:
            expand_messages = [
                SystemMessage(content=expand_system),
                HumanMessage(content=expand_human)
            ]
            article_response = self.llm.invoke(expand_messages)
            article = article_response.content

            print(f"✅ 文章展开完成（{len(article)}字）")

        except Exception as e:
            print(f"❌ 文章展开失败: {str(e)}")
            return ""

        print("\n" + "="*60)
        print("✅ 两阶段生成完成")
        print("="*60 + "\n")

        return article


# 测试代码
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    from langchain_openai import ChatOpenAI

    load_dotenv()

    # 初始化
    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview"),
        base_url=os.getenv("OPENAI_API_BASE"),
        temperature=0.7
    )

    enhancer = DepthEnhancer(llm)

    # 测试：识别浅薄段落
    test_article = """
ChatGPT开放成人内容：技术自由还是道德滑坡？

1、数据不会说谎：成人内容需求一直存在

根据最新统计，需求很大。OpenAI这次调整是对需求的回应。

2、技术突破背后的商业逻辑

这个决定背后是商业考虑。用户留存会提升，付费会增加。但问题是底线在哪里？

3、用户体验的双刃剑

从好的方面看：成年用户获得更多自主权、创作自由得到尊重、避免一刀切的管理模式。

但风险同样明显：可能加剧网络成瘾问题、模糊现实与虚拟的边界、对青少年保护的挑战。
"""

    # 方案3：后处理增强
    enhanced = enhancer.enhance_article_post_generation(test_article)
    print("\n增强后的文章：")
    print(enhanced)
