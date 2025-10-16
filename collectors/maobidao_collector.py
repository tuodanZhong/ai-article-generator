"""
猫笔刀网站文章采集器
从 https://www.maobidao.net/ 采集文章
"""
import os
import json
import time
import re
from datetime import datetime
from typing import List, Dict
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()


class MaobidaoCollector:
    """猫笔刀网站采集器"""

    def __init__(self, firecrawl_api_key: str = None):
        """初始化采集器"""
        self.base_url = "https://www.maobidao.net"
        self.firecrawl_api_key = firecrawl_api_key or os.getenv("FIRECRAWL_API_KEY")
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def get_article_list(self, max_pages: int = 10) -> List[Dict]:
        """
        获取文章列表

        Args:
            max_pages: 最多抓取多少页

        Returns:
            文章列表，包含标题、链接、日期等信息
        """
        print(f"\n开始采集文章列表（最多{max_pages}页）...")

        articles = []
        page = 1

        while page <= max_pages:
            try:
                # 构建页面URL - 使用 ?paged= 格式
                if page == 1:
                    url = self.base_url
                else:
                    url = f"{self.base_url}/?paged={page}"

                print(f"\n正在抓取第 {page} 页: {url}")

                # 获取页面
                response = self.session.get(url, timeout=30)
                response.encoding = 'utf-8'

                if response.status_code != 200:
                    print(f"  ⚠️ 页面返回状态码 {response.status_code}")
                    break

                # 解析HTML
                soup = BeautifulSoup(response.text, 'html.parser')

                # 查找文章列表 - 使用更通用的选择器
                article_items = soup.find_all('article')

                if not article_items:
                    print(f"  ⚠️ 第 {page} 页未找到文章，可能已到最后一页")
                    break

                print(f"  ✅ 找到 {len(article_items)} 篇文章")

                # 解析每篇文章
                for item in article_items:
                    try:
                        # 标题和链接 - 查找h2或h1标签
                        title_elem = item.find('h2') or item.find('h1')
                        if not title_elem:
                            continue

                        link_elem = title_elem.find('a')
                        if not link_elem:
                            continue

                        title = link_elem.get_text(strip=True)
                        link = link_elem.get('href')

                        # 跳过空标题或无效链接
                        if not title or not link:
                            continue

                        # 日期 - 查找time标签或从标题提取
                        date_elem = item.find('time')
                        if date_elem:
                            date_str = date_elem.get_text(strip=True)
                        else:
                            # 尝试从标题提取日期
                            date_match = re.search(r'2025-\d{2}-\d{2}', title)
                            date_str = date_match.group(0) if date_match else ""

                        # 摘要 - 查找段落或文本内容
                        excerpt_elem = item.find('p') or item.find('div', class_=lambda x: x and 'excerpt' in str(x).lower())
                        excerpt = excerpt_elem.get_text(strip=True) if excerpt_elem else ""

                        article_info = {
                            'title': title,
                            'link': link,
                            'date': date_str,
                            'excerpt': excerpt
                        }

                        articles.append(article_info)
                        print(f"    - {title}")

                    except Exception as e:
                        print(f"  ⚠️ 解析文章失败: {str(e)}")
                        continue

                # 检查是否有下一页 - 寻找包含数字的分页链接
                all_links = soup.find_all('a', href=True)
                page_links = [a for a in all_links if f'?paged={page+1}' in a.get('href', '')]

                if not page_links:
                    print(f"\n✅ 已到最后一页（第 {page} 页）")
                    break

                page += 1
                time.sleep(1)  # 礼貌性延迟

            except Exception as e:
                print(f"\n❌ 抓取第 {page} 页失败: {str(e)}")
                break

        print(f"\n✅ 共采集到 {len(articles)} 篇文章信息")
        return articles

    def scrape_article_content(self, url: str) -> Dict:
        """
        抓取单篇文章内容

        Args:
            url: 文章URL

        Returns:
            文章详细内容
        """
        try:
            print(f"  正在抓取: {url}")

            # 直接使用普通请求（Firecrawl有时不稳定）
            response = self.session.get(url, timeout=30)
            response.encoding = 'utf-8'

            if response.status_code != 200:
                return {'url': url, 'content': '', 'success': False, 'error': f'HTTP {response.status_code}'}

            soup = BeautifulSoup(response.text, 'html.parser')

            # 查找文章内容
            content_elem = soup.find('div', class_='post__content')
            if not content_elem:
                content_elem = soup.find('article')

            if content_elem:
                # 清理内容
                for script in content_elem(['script', 'style', 'nav', 'footer']):
                    script.decompose()

                content = content_elem.get_text(separator='\n', strip=True)
                return {'url': url, 'content': content, 'success': True}

            return {'url': url, 'content': '', 'success': False, 'error': '未找到文章内容'}

        except Exception as e:
            return {'url': url, 'content': '', 'success': False, 'error': str(e)}

    def collect_articles(self, target_count: int = 50, max_pages: int = 10) -> List[Dict]:
        """
        采集指定数量的文章

        Args:
            target_count: 目标采集数量
            max_pages: 最多翻页数

        Returns:
            完整的文章列表
        """
        print(f"\n{'='*60}")
        print(f"开始采集猫笔刀文章（目标：{target_count}篇）")
        print(f"{'='*60}")

        # 1. 获取文章列表
        article_list = self.get_article_list(max_pages=max_pages)

        if not article_list:
            print("❌ 未能获取文章列表")
            return []

        # 限制采集数量
        article_list = article_list[:target_count]

        # 2. 抓取每篇文章内容
        print(f"\n开始抓取文章内容（共 {len(article_list)} 篇）...")

        articles = []
        success_count = 0
        fail_count = 0

        for i, article_info in enumerate(article_list, 1):
            print(f"\n[{i}/{len(article_list)}] {article_info['title']}")

            # 抓取内容
            result = self.scrape_article_content(article_info['link'])

            if result['success']:
                article = {
                    'title': article_info['title'],
                    'link': article_info['link'],
                    'date': article_info['date'],
                    'excerpt': article_info['excerpt'],
                    'content': result['content'],
                    'author': '猫笔刀',
                    'published': article_info['date']
                }
                articles.append(article)
                success_count += 1
                print(f"  ✅ 成功（{len(result['content'])}字）")
            else:
                fail_count += 1
                error_msg = result.get('error', '未知错误')
                print(f"  ❌ 失败: {error_msg}")

            # 礼貌性延迟
            if i < len(article_list):
                time.sleep(2)

        # 3. 统计
        print(f"\n{'='*60}")
        print(f"采集完成！")
        print(f"{'='*60}")
        print(f"✅ 成功: {success_count} 篇")
        print(f"❌ 失败: {fail_count} 篇")
        print(f"📊 成功率: {success_count/len(article_list)*100:.1f}%")

        return articles

    def save_articles(self, articles: List[Dict], output_dir: str = "output/samples"):
        """
        保存文章到文件

        Args:
            articles: 文章列表
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)

        # 保存为JSON
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_file = os.path.join(output_dir, f"maobidao_articles_{timestamp}.json")

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)

        print(f"\n✅ 文章已保存到: {json_file}")

        # 同时保存到 maobidao_samples.json（追加模式）
        maobidao_file = os.path.join(output_dir, "maobidao_samples.json")

        existing_articles = []
        if os.path.exists(maobidao_file):
            with open(maobidao_file, 'r', encoding='utf-8') as f:
                existing_articles = json.load(f)

        # 合并（去重，基于链接）
        existing_links = {a['link'] for a in existing_articles}
        new_articles = [a for a in articles if a['link'] not in existing_links]

        if new_articles:
            all_articles = existing_articles + new_articles
            with open(maobidao_file, 'w', encoding='utf-8') as f:
                json.dump(all_articles, f, ensure_ascii=False, indent=2)
            print(f"✅ 已追加 {len(new_articles)} 篇新文章到: {maobidao_file}")
            print(f"📊 总计: {len(all_articles)} 篇")
        else:
            print(f"⚠️ 没有新文章需要追加")

        return json_file


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="采集猫笔刀网站文章")
    parser.add_argument(
        "-n", "--count",
        type=int,
        default=50,
        help="采集数量（默认50篇）"
    )
    parser.add_argument(
        "-p", "--pages",
        type=int,
        default=10,
        help="最多翻页数（默认10页）"
    )

    args = parser.parse_args()

    try:
        collector = MaobidaoCollector()

        # 采集文章
        articles = collector.collect_articles(
            target_count=args.count,
            max_pages=args.pages
        )

        if articles:
            # 保存文章
            collector.save_articles(articles)

            # 显示统计
            total_chars = sum(len(a['content']) for a in articles)
            avg_chars = total_chars / len(articles)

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
