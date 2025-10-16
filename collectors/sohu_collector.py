#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
搜狐自媒体文章采集器
从搜狐自媒体平台采集数字生命卡兹克的文章
"""

import os
import sys
import json
import time
from typing import List, Dict
from datetime import datetime
import re

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Firecrawl client
try:
    from firecrawl import FirecrawlApp
except ImportError:
    print("请先安装 firecrawl-py: pip3 install firecrawl-py")
    sys.exit(1)


class SohuCollector:
    """搜狐自媒体文章采集器"""

    # 从主页提取到的文章URL
    ARTICLE_URLS = [
        "https://www.sohu.com/a/944153587_121675819",
        "https://www.sohu.com/a/943660996_121675819",
        "https://www.sohu.com/a/943324710_121675819",
        "https://www.sohu.com/a/942448808_121675819",
        "https://www.sohu.com/a/942098205_121675819",
        "https://www.sohu.com/a/941415163_121675819",
        "https://www.sohu.com/a/940760912_121675819",
        "https://www.sohu.com/a/940446489_121675819",
        "https://www.sohu.com/a/940103263_121675819",
        "https://www.sohu.com/a/939711925_121675819",
        "https://www.sohu.com/a/938785166_121675819",
        "https://www.sohu.com/a/938175795_121675819",
        "https://www.sohu.com/a/937695369_121675819",
        "https://www.sohu.com/a/937303506_121675819",
        "https://www.sohu.com/a/936876247_121675819",
        "https://www.sohu.com/a/936433059_121675819",
        "https://www.sohu.com/a/935626724_121675819",
        "https://www.sohu.com/a/935320350_121675819",
        "https://www.sohu.com/a/934969080_121675819",
        "https://www.sohu.com/a/934209643_121675819",
    ]

    def __init__(self, api_key: str = None):
        """初始化采集器"""
        self.api_key = api_key or os.getenv('FIRECRAWL_API_KEY')
        if not self.api_key:
            raise ValueError("需要提供 Firecrawl API key 或设置环境变量 FIRECRAWL_API_KEY")

        self.client = FirecrawlApp(api_key=self.api_key)

    def collect_articles(self, limit: int = 20, save_dir: str = None) -> List[Dict]:
        """
        采集搜狐文章

        Args:
            limit: 采集数量
            save_dir: 保存目录

        Returns:
            文章列表
        """
        print(f"开始采集搜狐文章（数字生命卡兹克）...")
        print(f"目标数量: {limit}")
        print("="*80)

        articles = []
        urls_to_collect = self.ARTICLE_URLS[:limit]

        for idx, url in enumerate(urls_to_collect, 1):
            print(f"\n[{idx}/{len(urls_to_collect)}] 正在采集: {url}")

            try:
                article_data = self._fetch_article(url)

                if article_data:
                    articles.append(article_data)
                    print(f"✓ 成功: {article_data['title'][:50]}")

                    # 保存文章
                    if save_dir:
                        self._save_article(article_data, save_dir, idx)
                else:
                    print(f"✗ 采集失败")

                # 延时避免封禁
                if idx < len(urls_to_collect):
                    time.sleep(2)

            except Exception as e:
                print(f"✗ 错误: {str(e)}")
                continue

        print(f"\n{'='*80}")
        print(f"采集完成！共采集 {len(articles)} 篇文章")
        print(f"{'='*80}")

        return articles

    def _fetch_article(self, url: str) -> Dict:
        """获取单篇文章"""
        try:
            result = self.client.scrape(
                url=url,
                formats=['markdown']
            )

            if not result or not result.markdown:
                return None

            markdown = result.markdown

            # 提取标题（第一个#标题）
            title_match = re.search(r'^#\s+(.+)$', markdown, re.MULTILINE)
            title = title_match.group(1) if title_match else "无标题"

            # 清理内容
            content = markdown

            return {
                'title': title,
                'url': url,
                'content': content,
                'source': 'sohu',
                'collected_at': datetime.now().isoformat()
            }

        except Exception as e:
            print(f"  采集失败: {str(e)}")
            return None

    def _save_article(self, article: Dict, save_dir: str, index: int):
        """保存文章到文件"""
        try:
            os.makedirs(save_dir, exist_ok=True)

            filename = f"article_{index:02d}.txt"
            filepath = os.path.join(save_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"{article['title']}\n")
                f.write(f"URL: {article['url']}\n")
                f.write(f"来源: 搜狐自媒体\n")
                f.write(f"采集时间: {article['collected_at']}\n")
                f.write("\n" + "="*80 + "\n\n")
                f.write(article['content'])

            print(f"  已保存: {filepath}")

        except Exception as e:
            print(f"  保存失败: {str(e)}")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='搜狐文章采集器')
    parser.add_argument('--limit', '-l', type=int, default=20, help='采集数量 (默认: 20)')
    parser.add_argument('--output', '-o', help='保存目录 (默认: data/kazike_sohu)')
    parser.add_argument('--api-key', help='Firecrawl API Key')

    args = parser.parse_args()

    # 设置默认保存目录
    if not args.output:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        args.output = os.path.join(base_dir, 'data', 'kazike_sohu')

    try:
        # 创建采集器
        collector = SohuCollector(api_key=args.api_key)

        # 采集文章
        articles = collector.collect_articles(
            limit=args.limit,
            save_dir=args.output
        )

        # 保存元数据
        if articles:
            metadata_file = os.path.join(args.output, 'metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'source': 'sohu',
                    'total_articles': len(articles),
                    'collected_at': datetime.now().isoformat(),
                    'articles': [
                        {
                            'title': a['title'],
                            'url': a['url']
                        }
                        for a in articles
                    ]
                }, f, ensure_ascii=False, indent=2)
            print(f"\n✓ 元数据已保存: {metadata_file}")

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
