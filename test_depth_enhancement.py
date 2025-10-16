"""
深度增强功能测试脚本
快速验证方案2和方案3的效果
"""
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from core.depth_enhancer import DepthEnhancer

# 加载环境变量
load_dotenv()


def test_identify_shallow_sections():
    """测试：识别浅薄段落"""
    print("\n" + "="*60)
    print("测试1：识别浅薄段落")
    print("="*60)

    # 初始化
    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview"),
        base_url=os.getenv("OPENAI_API_BASE"),
        temperature=0.7
    )
    enhancer = DepthEnhancer(llm)

    # 测试文章（故意包含浅薄段落）
    test_article = """
ChatGPT开放成人内容：技术自由还是道德滑坡？

看到今天OpenAI宣布12月起允许成年人用ChatGPT看色情内容，我第一反应是：这技术牛逼是牛逼，但咱们得理性看待。

1、数据不会说谎：成人内容需求一直存在

根据最新统计，全球7亿AI用户中有很多人尝试用AI生成各类内容。需求很大。OpenAI这次调整是对需求的回应。

2、技术突破背后的商业逻辑

仔细想想，这个决定背后是典型的硅谷思维。用户留存会提升，付费会增加。但问题来了，底线在哪里？

3、用户体验的双刃剑

从好的方面看：成年用户获得更多自主权、创作自由得到尊重、避免一刀切的管理模式。

但风险同样明显：可能加剧网络成瘾问题、模糊现实与虚拟的边界、对青少年保护的挑战。

这让我想起股市里的概念炒作——短期看起来很美好，长期价值需要时间检验。

4、安全机制是关键，但不是万能药

OpenAI强调会建立严格年龄验证和内容过滤，但现实很骨感。身份验证能被轻松绕过、内容识别准确率最高才92%、深度伪造技术让监管越来越难。

这就好比给一栋破房子装智能门锁：基础不牢，再高级的锁也白搭。
"""

    # 识别浅薄段落
    shallow_sections = enhancer.identify_shallow_sections(test_article)

    print(f"\n结果：发现 {len(shallow_sections)} 个需要增强的段落")

    return len(shallow_sections) > 0


def test_post_enhancement():
    """测试：方案3后处理增强"""
    print("\n" + "="*60)
    print("测试2：方案3后处理增强")
    print("="*60)

    # 初始化
    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview"),
        base_url=os.getenv("OPENAI_API_BASE"),
        temperature=0.7
    )
    enhancer = DepthEnhancer(llm)

    # 简短的测试文章
    test_article = """
AI技术的发展

1、AI技术很重要

AI技术现在发展很快。很多公司都在用AI。AI改变了我们的生活。

2、AI的应用场景

AI可以用在很多地方，比如医疗、教育、金融等领域。效果不错。
"""

    print("\n原文（约60字）：")
    print(test_article)

    # 执行后处理增强
    enhanced = enhancer.enhance_article_post_generation(
        article=test_article,
        style_prompt="使用股市思维类比，数据化论证，案例化说明"
    )

    print("\n增强后文章：")
    print(enhanced)
    print(f"\n字数变化：{len(test_article)} → {len(enhanced)} 字")

    return len(enhanced) > len(test_article) * 2  # 至少增长2倍


def test_two_stage_generation():
    """测试：方案2两阶段生成"""
    print("\n" + "="*60)
    print("测试3：方案2两阶段生成")
    print("="*60)

    # 初始化
    llm = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview"),
        base_url=os.getenv("OPENAI_API_BASE"),
        temperature=0.7
    )
    enhancer = DepthEnhancer(llm)

    # 模拟参考素材
    retrieved_docs = [
        {
            'title': 'AI技术发展报告',
            'content': 'AI技术在2024年取得了重大突破。大模型参数量突破10万亿，推理能力提升300%。'
        },
        {
            'title': 'AI应用案例',
            'content': '某医疗公司使用AI诊断系统，准确率达到95%，诊断时间缩短70%。'
        }
    ]

    # 执行两阶段生成
    print("\n开始生成...")
    article = enhancer.generate_with_two_stage(
        topic="AI技术如何改变医疗行业",
        style_prompt="使用股市思维类比，数据化论证，案例化说明，保持犀利直白风格",
        retrieved_docs=retrieved_docs,
        requirements="字数1500字以上，重点分析机会和风险"
    )

    print("\n生成的文章：")
    print(article)
    print(f"\n文章字数：{len(article)} 字")

    return len(article) > 1000  # 至少1000字


def main():
    """运行所有测试"""
    print("\n" + "="*80)
    print(" 深度增强功能测试套件")
    print("="*80)

    results = {}

    try:
        # 测试1：识别浅薄段落
        results['识别浅薄段落'] = test_identify_shallow_sections()
    except Exception as e:
        print(f"\n❌ 测试1失败: {str(e)}")
        results['识别浅薄段落'] = False

    try:
        # 测试2：后处理增强
        results['后处理增强'] = test_post_enhancement()
    except Exception as e:
        print(f"\n❌ 测试2失败: {str(e)}")
        results['后处理增强'] = False

    try:
        # 测试3：两阶段生成
        results['两阶段生成'] = test_two_stage_generation()
    except Exception as e:
        print(f"\n❌ 测试3失败: {str(e)}")
        results['两阶段生成'] = False

    # 输出测试结果
    print("\n" + "="*80)
    print(" 测试结果汇总")
    print("="*80)

    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")

    all_passed = all(results.values())
    print("\n" + "="*80)
    if all_passed:
        print("🎉 所有测试通过！深度增强功能正常工作。")
    else:
        print("⚠️ 部分测试失败，请检查配置。")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
