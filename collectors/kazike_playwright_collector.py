"""
使用Playwright采集数字生命卡兹克文章
支持动态滚动加载
"""
import os
import json
import time
import re
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()


class KazikePlaywrightCollector:
    """使用Playwright采集卡兹克文章"""

    def __init__(self):
        """初始化采集器"""
        self.author_url = "https://m.sohu.com/media/121675819"  # 使用移动版
        self.firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")

    def extract_urls_with_firecrawl_actions(self, target_count: int = 50) -> List[str]:
        """
        使用Firecrawl的actions功能来滚动页面并提取链接

        Args:
            target_count: 目标URL数量

        Returns:
            文章URL列表
        """
        import requests

        print(f"\n使用Firecrawl actions滚动采集链接...")
        print(f"目标: {target_count} 篇")

        try:
            # 使用actions来滚动页面
            response = requests.post(
                'https://api.firecrawl.dev/v1/scrape',
                headers={
                    'Authorization': f'Bearer {self.firecrawl_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'url': self.author_url,
                    'formats': ['html'],
                    'actions': [
                        {'type': 'wait', 'milliseconds': 2000},
                        {'type': 'scroll', 'direction': 'down'},
                        {'type': 'wait', 'milliseconds': 2000},
                        {'type': 'scroll', 'direction': 'down'},
                        {'type': 'wait', 'milliseconds': 2000},
                        {'type': 'scroll', 'direction': 'down'},
                        {'type': 'wait', 'milliseconds': 2000},
                        {'type': 'scroll', 'direction': 'down'},
                        {'type': 'wait', 'milliseconds': 2000},
                        {'type': 'scroll', 'direction': 'down'},
                        {'type': 'wait', 'milliseconds': 2000},
                    ]
                },
                timeout=120
            )

            if response.status_code != 200:
                print(f"❌ API请求失败: {response.status_code}")
                return []

            data = response.json()
            html_content = data.get('data', {}).get('html', '')

            if not html_content:
                print("❌ 未获取到HTML内容")
                return []

            # 提取文章链接 - 支持多种格式
            patterns = [
                r'https://www\.sohu\.com/a/\d+_121675819',
                r'https://m\.sohu\.com/a/\d+_121675819',
                r'/a/\d+_121675819'
            ]

            urls = set()
            for pattern in patterns:
                matches = re.findall(pattern, html_content)
                for match in matches:
                    if match.startswith('/'):
                        match = 'https://www.sohu.com' + match
                    urls.add(match)

            urls = list(urls)
            print(f"✅ 提取到 {len(urls)} 个独特链接")

            return urls[:target_count]

        except Exception as e:
            print(f"❌ 提取链接失败: {str(e)}")
            return []

    def scrape_article(self, url: str) -> Dict:
        """
        抓取单篇文章

        Args:
            url: 文章URL

        Returns:
            文章数据
        """
        import requests

        try:
            print(f"  正在抓取: {url}")

            response = requests.post(
                'https://api.firecrawl.dev/v1/scrape',
                headers={
                    'Authorization': f'Bearer {self.firecrawl_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'url': url,
                    'formats': ['markdown']
                },
                timeout=60
            )

            if response.status_code != 200:
                return {
                    'url': url,
                    'success': False,
                    'error': f'HTTP {response.status_code}'
                }

            data = response.json()
            markdown = data.get('data', {}).get('markdown', '')

            if not markdown:
                return {
                    'url': url,
                    'success': False,
                    'error': '未获取到内容'
                }

            # 提取标题
            title_match = re.search(r'^#\s+(.+)$', markdown, re.MULTILINE)
            title = title_match.group(1) if title_match else "无标题"

            # 提取日期
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', markdown)
            date_str = date_match.group(1) if date_match else ""

            return {
                'url': url,
                'title': title,
                'content': markdown,
                'date': date_str,
                'author': '数字生命卡兹克',
                'source': 'sohu',
                'published': date_str,
                'link': url,
                'success': True
            }

        except Exception as e:
            return {
                'url': url,
                'success': False,
                'error': str(e)
            }

    def collect_articles(self, target_count: int = 50) -> List[Dict]:
        """
        采集指定数量的文章

        Args:
            target_count: 目标采集数量

        Returns:
            文章列表
        """
        print(f"\n{'='*60}")
        print(f"开始采集数字生命卡兹克文章（目标：{target_count}篇）")
        print(f"使用Playwright滚动加载策略")
        print(f"{'='*60}")

        # 1. 提取文章链接
        article_urls = self.extract_urls_with_firecrawl_actions(target_count=target_count)

        if not article_urls:
            print("❌ 未能获取文章链接")
            return []

        print(f"\n✅ 获取到 {len(article_urls)} 个文章链接")

        # 2. 抓取文章内容
        print(f"\n开始抓取文章内容...")

        articles = []
        success_count = 0
        fail_count = 0

        for i, url in enumerate(article_urls, 1):
            print(f"\n[{i}/{len(article_urls)}]")

            result = self.scrape_article(url)

            if result.get('success'):
                articles.append(result)
                success_count += 1
                print(f"  ✅ 成功: {result['title'][:50]}... ({len(result['content'])}字)")
            else:
                fail_count += 1
                error = result.get('error', '未知错误')
                print(f"  ❌ 失败: {error}")

            # 礼貌性延迟
            if i < len(article_urls):
                time.sleep(2)

        # 3. 统计
        print(f"\n{'='*60}")
        print(f"采集完成！")
        print(f"{'='*60}")
        print(f"✅ 成功: {success_count} 篇")
        print(f"❌ 失败: {fail_count} 篇")
        if len(article_urls) > 0:
            print(f"📊 成功率: {success_count/len(article_urls)*100:.1f}%")

        return articles

    def save_articles(self, articles: List[Dict], output_dir: str = "output/samples"):
        """
        保存文章

        Args:
            articles: 文章列表
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)

        # 保存为JSON
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_file = os.path.join(output_dir, f"kazike_articles_{timestamp}.json")

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)

        print(f"\n✅ 文章已保存到: {json_file}")

        # 同时保存/追加到 kazike_samples.json
        kazike_file = os.path.join(output_dir, "kazike_samples.json")

        existing_articles = []
        if os.path.exists(kazike_file):
            with open(kazike_file, 'r', encoding='utf-8') as f:
                existing_articles = json.load(f)

        # 合并（去重，基于URL）
        existing_urls = {a.get('url') or a.get('link') for a in existing_articles}
        new_articles = [a for a in articles if a.get('url') not in existing_urls]

        if new_articles:
            all_articles = existing_articles + new_articles
            with open(kazike_file, 'w', encoding='utf-8') as f:
                json.dump(all_articles, f, ensure_ascii=False, indent=2)
            print(f"✅ 已追加 {len(new_articles)} 篇新文章到: {kazike_file}")
            print(f"📊 总计: {len(all_articles)} 篇")
        else:
            print(f"⚠️ 没有新文章需要追加")

        return json_file


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="采集数字生命卡兹克搜狐文章（Playwright版）")
    parser.add_argument(
        "-n", "--count",
        type=int,
        default=50,
        help="采集数量（默认50篇）"
    )

    args = parser.parse_args()

    try:
        collector = KazikePlaywrightCollector()

        # 采集文章
        articles = collector.collect_articles(target_count=args.count)

        if articles:
            # 保存文章
            collector.save_articles(articles)

            # 显示统计
            total_chars = sum(len(a.get('content', '')) for a in articles)
            avg_chars = total_chars / len(articles) if articles else 0

            print(f"\n📈 统计信息:")
            print(f"  文章数量: {len(articles)} 篇")
            print(f"  总字数: {total_chars:,} 字")
            print(f"  平均字数: {avg_chars:.0f} 字/篇")

        else:
            print("\n❌ 未采集到任何文章")

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
