"""
使用Firecrawl搜索和采集数字生命卡兹克文章
"""
import os
import json
import time
from datetime import datetime
from typing import List, Dict


def collect_kazike_articles(limit: int = 100) -> List[Dict]:
    """
    使用Firecrawl搜索采集数字生命卡兹克文章

    Args:
        limit: 采集数量

    Returns:
        文章列表
    """
    print("=" * 60)
    print("使用Firecrawl采集数字生命卡兹克文章")
    print("=" * 60)

    articles = []

    # 由于Firecrawl需要通过MCP调用，这里提供使用说明
    print("\n请在Claude Code中运行以下代码来采集文章：")
    print("\n```python")
    print('# 使用 mcp__firecrawl__firecrawl_search 工具')
    print('# 搜索: site:mp.weixin.qq.com 数字生命卡兹克')
    print('# limit: 100')
    print('# scrapeOptions: {"formats": ["markdown"], "onlyMainContent": true}')
    print("```")

    print("\n或者使用我提供的简化脚本...")

    return articles


def save_collected_articles(articles: List[Dict], output_dir: str = "data/kazike_articles"):
    """
    保存采集的文章

    Args:
        articles: 文章列表
        output_dir: 输出目录
    """
    if not articles:
        print("没有文章需要保存")
        return

    os.makedirs(output_dir, exist_ok=True)

    # 保存为文本文件
    for i, article in enumerate(articles, 1):
        filename = f"article_{i:02d}.txt"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"{article['title']}\n\n")
            f.write(article['content'])

    print(f"\n✅ 已保存 {len(articles)} 篇文章到: {output_dir}/")

    # 同时保存JSON
    json_file = os.path.join(
        "output/samples",
        f"kazike_samples_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    os.makedirs("output/samples", exist_ok=True)

    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2, default=str)

    print(f"✅ JSON已保存到: {json_file}")


if __name__ == "__main__":
    print("请使用 batch_collect_kazike.py 脚本进行采集")
