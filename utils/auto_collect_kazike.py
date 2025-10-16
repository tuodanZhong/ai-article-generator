"""
自动采集数字生命卡兹克文章
尝试多种方法获取公众号文章
"""
import os
import json
import time
from datetime import datetime
from typing import List, Dict
import feedparser
from bs4 import BeautifulSoup


class KazikeCollector:
    """数字生命卡兹克文章采集器"""

    def __init__(self):
        self.account_name = "数字生命卡兹克"
        self.account_id = "Rockhazix"

    def try_rss_sources(self, limit: int = 100) -> List[Dict]:
        """
        尝试多个RSS源
        """
        print(f"\n正在尝试采集【{self.account_name}】的文章...")

        # 尝试的RSS源列表
        rss_sources = [
            # RSSHub方式
            f"https://rsshub.app/wechat/mp/{self.account_id}",
            f"https://rsshub.rssforever.com/wechat/mp/{self.account_id}",

            # 其他RSSHub实例
            f"https://rss.fatpandac.com/wechat/mp/{self.account_id}",

            # WeRSS方式（如果用户有配置）
            f"https://werss.app/api/v1/wxmp/{self.account_id}",
        ]

        articles = []

        for i, rss_url in enumerate(rss_sources, 1):
            print(f"\n尝试源 {i}/{len(rss_sources)}: {rss_url}")

            try:
                feed = feedparser.parse(rss_url)

                if feed.entries and len(feed.entries) > 0:
                    print(f"✅ 成功！找到 {len(feed.entries)} 篇文章")

                    for entry in feed.entries[:limit]:
                        article = {
                            'title': entry.get('title', ''),
                            'content': self._extract_content(entry),
                            'link': entry.get('link', ''),
                            'published': entry.get('published', datetime.now()),
                            'author': self.account_name,
                            'source_type': 'rss',
                            'source_url': rss_url
                        }

                        if article['content']:  # 只添加有内容的文章
                            articles.append(article)

                    if articles:
                        return articles

                else:
                    print(f"⚠️  该源无文章")

            except Exception as e:
                print(f"❌ 失败: {str(e)}")
                continue

            time.sleep(1)  # 避免请求过快

        return articles

    def _extract_content(self, entry) -> str:
        """从RSS entry提取正文"""
        content = ""

        # 尝试多个字段
        if hasattr(entry, 'content') and entry.content:
            content = entry.content[0].value
        elif hasattr(entry, 'summary'):
            content = entry.summary
        elif hasattr(entry, 'description'):
            content = entry.description

        # 清理HTML
        if content:
            soup = BeautifulSoup(content, 'html.parser')
            # 移除脚本和样式
            for script in soup(['script', 'style']):
                script.decompose()
            content = soup.get_text(separator='\n', strip=True)

        return content

    def search_via_sogou(self, limit: int = 100) -> List[Dict]:
        """
        通过搜狗微信搜索（需要爬虫，可能需要处理反爬）
        """
        print("\n⚠️  搜狗微信搜索需要处理反爬，建议手动访问：")
        print("   https://weixin.sogou.com/")
        print("   搜索【数字生命卡兹克】并复制文章链接")
        return []

    def save_articles(self, articles: List[Dict], output_dir: str = "output/samples"):
        """保存采集的文章"""
        if not articles:
            print("\n未采集到文章")
            return

        os.makedirs(output_dir, exist_ok=True)

        # 保存JSON
        json_file = os.path.join(
            output_dir,
            f"kazike_samples_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2, default=str)

        print(f"\n✅ 已保存 {len(articles)} 篇文章到: {json_file}")

        # 同时保存为文本文件格式
        txt_dir = "data/kazike_articles"
        os.makedirs(txt_dir, exist_ok=True)

        for i, article in enumerate(articles[:50], 1):  # 最多保存50篇到txt
            txt_file = os.path.join(txt_dir, f"article_{i:02d}.txt")

            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(f"{article['title']}\n\n")
                f.write(article['content'])

        print(f"✅ 已保存前 {min(len(articles), 50)} 篇到: {txt_dir}/")

        return json_file


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="自动采集数字生命卡兹克文章")
    parser.add_argument(
        "-n", "--limit",
        type=int,
        default=100,
        help="采集数量（默认100篇）"
    )

    args = parser.parse_args()

    collector = KazikeCollector()

    print("=" * 60)
    print("数字生命卡兹克文章自动采集器")
    print("=" * 60)

    # 尝试RSS采集
    articles = collector.try_rss_sources(limit=args.limit)

    if articles:
        print(f"\n✅ 成功采集 {len(articles)} 篇文章")
        collector.save_articles(articles)

        # 显示前3篇标题
        print("\n采集的文章预览（前3篇）:")
        for i, article in enumerate(articles[:3], 1):
            print(f"  {i}. {article['title']}")
            print(f"     发布时间: {article.get('published', 'N/A')}")
            print(f"     内容长度: {len(article['content'])} 字")

    else:
        print("\n" + "=" * 60)
        print("⚠️  自动采集失败")
        print("=" * 60)
        print("\n建议使用以下备选方案：")
        print("\n方案1: 使用搜狗微信搜索（推荐）")
        print("  1. 访问 https://weixin.sogou.com/")
        print("  2. 搜索【数字生命卡兹克】")
        print("  3. 复制文章URL列表")
        print("  4. 运行: python3 utils/fetch_from_urls.py urls.txt")

        print("\n方案2: 手动导入")
        print("  1. 从微信公众号复制文章")
        print("  2. 运行: python3 utils/manual_import.py")

        print("\n方案3: 使用第三方RSS服务")
        print("  - 今天看啥: http://www.jintiankansha.me/")
        print("  - 瓦斯阅读: https://qnmlgb.tech/")

        # 提供搜狗搜索提示
        collector.search_via_sogou()


if __name__ == "__main__":
    main()
