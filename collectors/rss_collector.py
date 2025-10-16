"""
RSS内容采集器
支持从RSS源采集文章内容
"""
import feedparser
import requests
from typing import List, Dict, Optional
from datetime import datetime
import time
from bs4 import BeautifulSoup
import ssl
import certifi


class RSSCollector:
    """RSS内容采集器"""

    def __init__(self, timeout: int = 30, retry: int = 3):
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def fetch_articles(self, rss_url: str, limit: Optional[int] = None) -> List[Dict]:
        """
        从RSS源获取文章列表

        Args:
            rss_url: RSS订阅地址
            limit: 限制获取数量

        Returns:
            文章列表，每篇文章包含标题、内容、链接等信息
        """
        for attempt in range(self.retry):
            try:
                print(f"正在获取RSS: {rss_url} (尝试 {attempt + 1}/{self.retry})")

                # 创建SSL上下文，使用certifi证书
                ssl_context = ssl.create_default_context(cafile=certifi.where())

                # 使用requests获取RSS内容（更好地处理SSL）
                response = self.session.get(rss_url, timeout=self.timeout, verify=certifi.where())
                response.raise_for_status()

                # 解析RSS内容
                feed = feedparser.parse(response.content)

                if not feed.entries:
                    print(f"警告: RSS源无内容 - {rss_url}")
                    if feed.bozo:
                        print(f"RSS解析警告: {feed.bozo_exception}")
                    return []

                articles = []
                entries = feed.entries[:limit] if limit else feed.entries

                for entry in entries:
                    article = self._parse_entry(entry, feed)
                    if article:
                        articles.append(article)

                print(f"成功获取 {len(articles)} 篇文章")
                return articles

            except Exception as e:
                print(f"获取失败 (尝试 {attempt + 1}/{self.retry}): {str(e)}")
                if attempt < self.retry - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    return []

        return []

    def _parse_entry(self, entry, feed) -> Optional[Dict]:
        """解析单个RSS条目"""
        try:
            # 提取内容
            content = ""
            if hasattr(entry, 'content'):
                content = entry.content[0].value
            elif hasattr(entry, 'summary'):
                content = entry.summary
            elif hasattr(entry, 'description'):
                content = entry.description

            # 清理HTML标签
            content_text = self._clean_html(content)

            # 提取发布时间
            published_time = None
            if hasattr(entry, 'published_parsed'):
                published_time = datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'updated_parsed'):
                published_time = datetime(*entry.updated_parsed[:6])

            return {
                'title': entry.get('title', ''),
                'content': content_text,
                'content_html': content,
                'link': entry.get('link', ''),
                'published': published_time,
                'author': feed.feed.get('title', ''),
                'source_type': 'rss'
            }

        except Exception as e:
            print(f"解析条目失败: {str(e)}")
            return None

    def _clean_html(self, html_content: str) -> str:
        """清理HTML标签，提取纯文本"""
        if not html_content:
            return ""

        try:
            soup = BeautifulSoup(html_content, 'lxml')

            # 移除script和style标签
            for tag in soup(['script', 'style', 'img']):
                tag.decompose()

            # 获取文本
            text = soup.get_text(separator='\n', strip=True)

            # 清理多余空行
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            return '\n'.join(lines)

        except Exception as e:
            print(f"清理HTML失败: {str(e)}")
            return html_content


class WeChatRSSCollector(RSSCollector):
    """专门用于微信公众号RSS采集"""

    def fetch_target_style_samples(self, rss_url: str, count: int = 15) -> List[Dict]:
        """
        获取目标公众号的风格样本

        Args:
            rss_url: 公众号RSS地址
            count: 样本数量

        Returns:
            风格样本文章列表
        """
        print(f"\n开始采集目标公众号风格样本...")
        articles = self.fetch_articles(rss_url, limit=count)

        if articles:
            print(f"成功采集 {len(articles)} 篇样本文章")
            # 打印第一篇文章的摘要信息
            if articles:
                first = articles[0]
                print(f"\n最新文章预览:")
                print(f"标题: {first['title']}")
                print(f"发布时间: {first['published']}")
                print(f"内容长度: {len(first['content'])} 字符")
        else:
            print("警告: 未能采集到样本文章")

        return articles


# 测试代码
if __name__ == "__main__":
    collector = WeChatRSSCollector()

    # 测试采集猫笔刀公众号
    articles = collector.fetch_target_style_samples(
        rss_url="https://plink.anyfeeder.com/weixin/maobidao",
        count=5
    )

    print(f"\n共采集到 {len(articles)} 篇文章")

    for i, article in enumerate(articles, 1):
        print(f"\n文章 {i}:")
        print(f"  标题: {article['title']}")
        print(f"  时间: {article['published']}")
        print(f"  内容: {article['content'][:100]}...")
