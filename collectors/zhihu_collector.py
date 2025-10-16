#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知乎文章采集器
通过爬取知乎用户主页，采集用户发布的文章列表
"""

import os
import sys
import json
import time
from typing import List, Dict, Optional
from datetime import datetime
import re

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Firecrawl client (需要安装: pip3 install firecrawl-py)
try:
    from firecrawl import FirecrawlApp
except ImportError:
    print("请先安装 firecrawl-py: pip3 install firecrawl-py")
    sys.exit(1)


class ZhihuCollector:
    """知乎文章采集器"""

    def __init__(self, api_key: str = None):
        """
        初始化知乎采集器

        Args:
            api_key: Firecrawl API密钥，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv('FIRECRAWL_API_KEY')
        if not self.api_key:
            raise ValueError("需要提供 Firecrawl API key 或设置环境变量 FIRECRAWL_API_KEY")

        self.client = FirecrawlApp(api_key=self.api_key)

    def fetch_user_articles(self,
                          zhihu_user: str,
                          limit: int = 50,
                          save_dir: str = None) -> List[Dict]:
        """
        采集知乎用户的文章列表

        Args:
            zhihu_user: 知乎用户ID (例如: Khazix)
            limit: 采集文章数量限制
            save_dir: 保存文章的目录，如果提供则保存到文件

        Returns:
            文章列表，每个文章包含 title, url, summary, publish_date 等信息
        """
        print(f"开始采集知乎用户 {zhihu_user} 的文章...")

        # 构建知乎用户主页URL
        user_url = f"https://www.zhihu.com/people/{zhihu_user}/posts"

        articles = []

        try:
            # 使用 Firecrawl 爬取用户主页
            print(f"正在爬取用户主页: {user_url}")
            result = self.client.scrape(
                url=user_url,
                formats=['markdown', 'links']
            )

            if not result:
                print("❌ 无法获取用户主页内容")
                return articles

            # 提取文章链接
            markdown_content = result.get('markdown', '')
            links = result.get('links', [])

            print(f"获取到 {len(links)} 个链接")

            # 过滤出文章链接 (zhuanlan.zhihu.com 或 www.zhihu.com/question)
            article_links = []
            for link in links:
                if 'zhuanlan.zhihu.com' in link or '/question/' in link or '/answer/' in link:
                    article_links.append(link)

            print(f"筛选出 {len(article_links)} 篇文章链接")

            # 采集每篇文章的详细内容
            collected = 0
            for idx, article_url in enumerate(article_links[:limit], 1):
                if collected >= limit:
                    break

                print(f"\n[{idx}/{min(len(article_links), limit)}] 正在采集: {article_url}")

                try:
                    article_data = self._fetch_article_content(article_url)

                    if article_data:
                        articles.append(article_data)
                        collected += 1
                        print(f"✓ 成功采集: {article_data['title'][:50]}")

                        # 如果提供了保存目录，保存文章
                        if save_dir:
                            self._save_article(article_data, save_dir, idx)

                    # 添加延时，避免请求过快
                    time.sleep(2)

                except Exception as e:
                    print(f"✗ 采集失败: {str(e)}")
                    continue

            print(f"\n✓ 采集完成！共采集 {len(articles)} 篇文章")

        except Exception as e:
            print(f"❌ 采集过程出错: {str(e)}")

        return articles

    def _fetch_article_content(self, url: str) -> Optional[Dict]:
        """
        获取单篇文章的内容

        Args:
            url: 文章URL

        Returns:
            文章数据字典
        """
        try:
            result = self.client.scrape(
                url=url,
                formats=['markdown']
            )

            if not result:
                return None

            markdown = result.get('markdown', '')
            metadata = result.get('metadata', {})

            # 提取标题
            title = metadata.get('title', '')
            if not title:
                # 从markdown中提取第一个标题
                title_match = re.search(r'^#\s+(.+)$', markdown, re.MULTILINE)
                if title_match:
                    title = title_match.group(1)

            # 清理标题
            title = title.replace(' - 知乎', '').strip()

            # 提取正文（去除标题和页脚）
            content = markdown

            # 构建文章数据
            article_data = {
                'title': title,
                'url': url,
                'content': content,
                'publish_date': datetime.now().strftime('%Y-%m-%d'),
                'collected_at': datetime.now().isoformat()
            }

            return article_data

        except Exception as e:
            print(f"获取文章内容失败: {str(e)}")
            return None

    def _save_article(self, article: Dict, save_dir: str, index: int):
        """
        保存文章到文件

        Args:
            article: 文章数据
            save_dir: 保存目录
            index: 文章编号
        """
        try:
            os.makedirs(save_dir, exist_ok=True)

            # 生成文件名
            filename = f"article_{index:02d}.txt"
            filepath = os.path.join(save_dir, filename)

            # 保存文章
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"{article['title']}\n")
                f.write(f"URL: {article['url']}\n")
                f.write(f"采集时间: {article['collected_at']}\n")
                f.write("\n" + "="*80 + "\n\n")
                f.write(article['content'])

            print(f"  已保存到: {filepath}")

        except Exception as e:
            print(f"  保存文章失败: {str(e)}")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='知乎文章采集器')
    parser.add_argument('--user', '-u', required=True, help='知乎用户ID (例如: Khazix)')
    parser.add_argument('--limit', '-l', type=int, default=50, help='采集文章数量 (默认: 50)')
    parser.add_argument('--output', '-o', help='保存目录 (默认: data/zhihu_articles)')
    parser.add_argument('--api-key', help='Firecrawl API Key (可选，默认从环境变量读取)')

    args = parser.parse_args()

    # 设置默认保存目录
    if not args.output:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        args.output = os.path.join(base_dir, 'data', 'zhihu_articles')

    try:
        # 创建采集器
        collector = ZhihuCollector(api_key=args.api_key)

        # 采集文章
        articles = collector.fetch_user_articles(
            zhihu_user=args.user,
            limit=args.limit,
            save_dir=args.output
        )

        # 输出统计信息
        print("\n" + "="*80)
        print(f"采集统计:")
        print(f"  用户: {args.user}")
        print(f"  文章数: {len(articles)}")
        print(f"  保存位置: {args.output}")
        print("="*80)

        # 保存元数据
        if articles:
            metadata_file = os.path.join(args.output, 'metadata.json')
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'user': args.user,
                    'total_articles': len(articles),
                    'collected_at': datetime.now().isoformat(),
                    'articles': [
                        {
                            'title': a['title'],
                            'url': a['url'],
                            'publish_date': a['publish_date']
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
