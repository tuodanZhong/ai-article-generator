"""
增强版素材收集器
整合多个渠道：Firecrawl搜索、Twitter、Reddit、微信公众号、小红书
"""
import os
import json
import requests
from typing import List, Dict, Optional
from datetime import datetime
import time


class EnhancedCollector:
    """增强版素材收集器"""

    def __init__(self, firecrawl_api_key: str = None, twitter_bearer_token: str = None):
        """
        初始化收集器

        Args:
            firecrawl_api_key: Firecrawl API密钥
            twitter_bearer_token: Twitter API Bearer Token (可选)
        """
        self.firecrawl_api_key = firecrawl_api_key or os.getenv("FIRECRAWL_API_KEY")
        self.twitter_bearer_token = twitter_bearer_token or os.getenv("TWITTER_BEARER_TOKEN")

    def collect_all_sources(self, topic: str, limit_per_source: int = 5) -> Dict[str, List[Dict]]:
        """
        从所有渠道收集素材

        Args:
            topic: 话题关键词
            limit_per_source: 每个渠道收集的数量

        Returns:
            按渠道分类的素材字典
        """
        print(f"\n开始从多渠道收集【{topic}】相关素材...")

        results = {
            "web_search": [],
            "twitter": [],
            "reddit": [],
            "zhihu": [],
            "xiaohongshu": [],
            "wechat": []
        }

        # 1. Web搜索 (Firecrawl)
        print("\n1. 搜索网络资讯...")
        results["web_search"] = self._search_web(topic, limit=limit_per_source)

        # 2. Twitter热门讨论
        print("\n2. 搜索Twitter讨论...")
        results["twitter"] = self._search_twitter(topic, limit=limit_per_source)

        # 3. Reddit讨论
        print("\n3. 搜索Reddit讨论...")
        results["reddit"] = self._search_reddit(topic, limit=limit_per_source)

        # 4. 知乎内容（中文互联网重要来源）
        print("\n4. 搜索知乎内容...")
        results["zhihu"] = self._search_zhihu(topic, limit=limit_per_source)

        # 5. 小红书内容（中文互联网重要来源）
        print("\n5. 搜索小红书内容...")
        results["xiaohongshu"] = self._search_xiaohongshu(topic, limit=limit_per_source)

        # 6. 微信公众号
        print("\n6. 搜索微信公众号文章...")
        results["wechat"] = self._search_wechat(topic, limit=limit_per_source)

        # 统计
        total = sum(len(v) for v in results.values())
        print(f"\n✅ 共收集到 {total} 篇素材:")
        for source, items in results.items():
            if items:
                print(f"  - {source}: {len(items)} 篇")

        return results

    def _search_web(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        使用Firecrawl搜索网络资讯

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            搜索结果列表
        """
        if not self.firecrawl_api_key:
            print("  ⚠️  未配置Firecrawl API Key")
            return []

        try:
            url = "https://api.firecrawl.dev/v1/search"
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }

            # 搜索中英文内容
            payload = {
                "query": f"{topic} AI technology news",
                "limit": limit,
                "lang": "zh",
                "scrapeOptions": {
                    "formats": ["markdown"],
                    "onlyMainContent": True
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                results = []

                if data.get("success") and data.get("data"):
                    for item in data["data"][:limit]:
                        article = {
                            "title": item.get("title", ""),
                            "content": item.get("markdown", item.get("content", ""))[:1000],  # 截取前1000字
                            "link": item.get("url", ""),
                            "author": "Web Search",
                            "published": datetime.now().isoformat()
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 篇网络资讯")
                else:
                    print(f"  ⚠️  未找到相关内容")

                return results
            else:
                print(f"  ❌ 搜索失败: {response.status_code}")
                return []

        except Exception as e:
            print(f"  ❌ Web搜索失败: {str(e)}")
            return []

    def _search_twitter(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        搜索Twitter上的热门讨论

        优先使用Twitter API (如果配置了Bearer Token)，否则使用Firecrawl搜索

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            Twitter讨论列表
        """
        # 方法1: 使用官方Twitter API (需要Bearer Token)
        if self.twitter_bearer_token:
            try:
                return self._search_twitter_api(topic, limit)
            except Exception as e:
                print(f"  ⚠️  Twitter API失败，尝试备用方案: {str(e)}")

        # 方法2: 使用Firecrawl搜索 (备用方案)
        if not self.firecrawl_api_key:
            print("  ⚠️  未配置Firecrawl API Key")
            return []

        try:
            url = "https://api.firecrawl.dev/v1/search"
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "query": f"site:twitter.com OR site:x.com {topic}",
                "limit": limit,
                "scrapeOptions": {
                    "formats": ["markdown"],
                    "onlyMainContent": True
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                results = []

                if data.get("success") and data.get("data"):
                    for item in data["data"][:limit]:
                        article = {
                            "title": f"Twitter: {item.get('title', '')[:100]}",
                            "content": item.get("markdown", item.get("content", ""))[:800],
                            "link": item.get("url", ""),
                            "author": "Twitter",
                            "published": datetime.now().isoformat()
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 条Twitter讨论 (via Firecrawl)")
                else:
                    print(f"  ⚠️  未找到Twitter讨论")

                return results
            else:
                print(f"  ⚠️  Twitter搜索返回: {response.status_code}")
                return []

        except Exception as e:
            print(f"  ❌ Twitter搜索失败: {str(e)}")
            return []

    def _search_twitter_api(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        使用Twitter官方API搜索 (需要Bearer Token)

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            Twitter讨论列表
        """
        try:
            # Twitter API v2 搜索端点
            url = "https://api.twitter.com/2/tweets/search/recent"
            headers = {
                "Authorization": f"Bearer {self.twitter_bearer_token}"
            }
            params = {
                "query": topic,
                "max_results": min(limit, 100),  # API限制最多100
                "tweet.fields": "created_at,public_metrics,author_id",
                "expansions": "author_id",
                "user.fields": "username"
            }

            response = requests.get(url, headers=headers, params=params, timeout=15)

            if response.status_code == 200:
                data = response.json()
                results = []

                # 构建用户ID到用户名的映射
                users_map = {}
                if "includes" in data and "users" in data["includes"]:
                    for user in data["includes"]["users"]:
                        users_map[user["id"]] = user["username"]

                if "data" in data:
                    for tweet in data["data"][:limit]:
                        author_id = tweet.get("author_id", "")
                        username = users_map.get(author_id, "unknown")

                        article = {
                            "title": f"Twitter @{username}: {tweet.get('text', '')[:80]}",
                            "content": tweet.get("text", "")[:800],
                            "link": f"https://twitter.com/{username}/status/{tweet['id']}",
                            "author": f"@{username}",
                            "published": tweet.get("created_at", datetime.now().isoformat()),
                            "likes": tweet.get("public_metrics", {}).get("like_count", 0),
                            "retweets": tweet.get("public_metrics", {}).get("retweet_count", 0)
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 条Twitter讨论 (via Twitter API)")
                    return results
                else:
                    print("  ⚠️  未找到Twitter内容")
                    return []
            else:
                error_msg = response.json().get("detail", "Unknown error")
                raise Exception(f"Twitter API返回 {response.status_code}: {error_msg}")

        except Exception as e:
            raise Exception(f"Twitter API调用失败: {str(e)}")

    def _search_reddit(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        搜索Reddit上的讨论 (使用Reddit JSON API)

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            Reddit讨论列表
        """
        try:
            results = []

            # 搜索多个AI相关subreddit
            subreddits = ['artificial', 'MachineLearning', 'OpenAI', 'LocalLLaMA']

            for subreddit in subreddits:
                if len(results) >= limit:
                    break

                # 使用Reddit JSON API (无需认证)
                url = f"https://www.reddit.com/r/{subreddit}/search.json"
                params = {
                    'q': topic,
                    'limit': min(5, limit - len(results)),
                    'sort': 'relevance',
                    'restrict_sr': 'on'
                }

                headers = {
                    'User-Agent': 'Mozilla/5.0 (compatible; ArticleGenerator/1.0)'
                }

                response = requests.get(url, params=params, headers=headers, timeout=15)

                if response.status_code == 200:
                    data = response.json()

                    if 'data' in data and 'children' in data['data']:
                        for post in data['data']['children']:
                            post_data = post['data']

                            # 提取帖子内容
                            content = post_data.get('selftext', '')[:800]
                            if not content:
                                content = post_data.get('title', '')

                            article = {
                                "title": f"Reddit r/{subreddit}: {post_data.get('title', '')[:80]}",
                                "content": content,
                                "link": f"https://www.reddit.com{post_data.get('permalink', '')}",
                                "author": f"u/{post_data.get('author', 'unknown')}",
                                "published": datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                                "upvotes": post_data.get('ups', 0),
                                "comments": post_data.get('num_comments', 0)
                            }
                            results.append(article)

                            if len(results) >= limit:
                                break

                # 避免请求过快
                time.sleep(0.5)

            if results:
                print(f"  ✅ 获取到 {len(results)} 条Reddit讨论")
            else:
                print(f"  ⚠️  未找到Reddit讨论")

            return results[:limit]

        except Exception as e:
            print(f"  ❌ Reddit搜索失败: {str(e)}")
            return []

    def _search_wechat(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        搜索微信公众号文章 (通过搜狗微信搜索)

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            微信文章列表
        """
        if not self.firecrawl_api_key:
            print("  ⚠️  未配置Firecrawl API Key")
            return []

        try:
            # 使用Firecrawl搜索搜狗微信
            url = "https://api.firecrawl.dev/v1/search"
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "query": f"site:weixin.sogou.com {topic}",
                "limit": limit,
                "scrapeOptions": {
                    "formats": ["markdown"],
                    "onlyMainContent": True
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                results = []

                if data.get("success") and data.get("data"):
                    for item in data["data"][:limit]:
                        article = {
                            "title": item.get("title", "")[:100],
                            "content": item.get("markdown", item.get("content", ""))[:1000],
                            "link": item.get("url", ""),
                            "author": "微信公众号",
                            "published": datetime.now().isoformat()
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 篇微信文章")
                else:
                    print(f"  ⚠️  未找到微信文章")

                return results
            else:
                print(f"  ⚠️  微信搜索返回: {response.status_code}")
                return []

        except Exception as e:
            print(f"  ❌ 微信搜索失败: {str(e)}")
            return []

    def _search_zhihu(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        搜索知乎内容 (使用Firecrawl搜索知乎站内)

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            知乎内容列表
        """
        if not self.firecrawl_api_key:
            print("  ⚠️  未配置Firecrawl API Key")
            return []

        try:
            # 使用Firecrawl搜索知乎
            url = "https://api.firecrawl.dev/v1/search"
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }

            # 搜索知乎的文章和问答
            payload = {
                "query": f"site:zhihu.com {topic} (zhuanlan OR question)",
                "limit": limit,
                "lang": "zh",
                "scrapeOptions": {
                    "formats": ["markdown"],
                    "onlyMainContent": True
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                results = []

                if data.get("success") and data.get("data"):
                    for item in data["data"][:limit]:
                        # 提取内容
                        content = item.get("markdown", item.get("content", ""))

                        # 提取标题（去掉"知乎"后缀）
                        title = item.get("title", "").replace(" - 知乎", "")

                        article = {
                            "title": f"知乎: {title[:80]}",
                            "content": content[:1000],  # 知乎内容通常较长，多保留一些
                            "link": item.get("url", ""),
                            "author": "知乎",
                            "published": datetime.now().isoformat(),
                            "source": "zhihu"
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 篇知乎内容")
                else:
                    print(f"  ⚠️  未找到知乎内容")

                return results
            else:
                print(f"  ⚠️  知乎搜索返回: {response.status_code}")
                return []

        except Exception as e:
            print(f"  ❌ 知乎搜索失败: {str(e)}")
            return []

    def _search_xiaohongshu(self, topic: str, limit: int = 5) -> List[Dict]:
        """
        搜索小红书内容 (使用Firecrawl搜索)

        Args:
            topic: 搜索关键词
            limit: 结果数量

        Returns:
            小红书内容列表
        """
        if not self.firecrawl_api_key:
            print("  ⚠️  未配置Firecrawl API Key")
            return []

        try:
            # 使用Firecrawl搜索小红书
            url = "https://api.firecrawl.dev/v1/search"
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "query": f"site:xiaohongshu.com {topic}",
                "limit": limit,
                "lang": "zh",
                "scrapeOptions": {
                    "formats": ["markdown"],
                    "onlyMainContent": True
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                results = []

                if data.get("success") and data.get("data"):
                    for item in data["data"][:limit]:
                        article = {
                            "title": f"小红书: {item.get('title', '')[:80]}",
                            "content": item.get("markdown", item.get("content", ""))[:800],
                            "link": item.get("url", ""),
                            "author": "小红书",
                            "published": datetime.now().isoformat(),
                            "source": "xiaohongshu"
                        }
                        results.append(article)

                    print(f"  ✅ 获取到 {len(results)} 条小红书内容")
                else:
                    print(f"  ⚠️  未找到小红书内容")

                return results
            else:
                print(f"  ⚠️  小红书搜索返回: {response.status_code}")
                return []

        except Exception as e:
            print(f"  ❌ 小红书搜索失败: {str(e)}")
            return []

    def merge_results(self, results: Dict[str, List[Dict]]) -> List[Dict]:
        """
        合并所有渠道的结果为统一格式

        Args:
            results: 按渠道分类的结果

        Returns:
            合并后的文章列表
        """
        merged = []

        for source, items in results.items():
            for item in items:
                # 统一格式
                article = {
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "author": item.get("author", source),
                    "link": item.get("link", ""),
                    "published": item.get("published", datetime.now().isoformat()),
                    "source": source
                }
                merged.append(article)

        return merged

    def save_results(self, results: Dict[str, List[Dict]], topic: str, output_dir: str = "output/references"):
        """
        保存收集结果

        Args:
            results: 收集结果
            topic: 话题
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_'))[:30]

        filename = os.path.join(output_dir, f"{timestamp}_{safe_topic}.json")

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)

        print(f"\n💾 素材已保存: {filename}")


# 测试代码
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    collector = EnhancedCollector()
    results = collector.collect_all_sources("AI大模型开源", limit_per_source=5)

    # 保存结果
    collector.save_results(results, "AI大模型开源")

    # 合并结果
    merged = collector.merge_results(results)
    print(f"\n合并后共 {len(merged)} 篇文章")
