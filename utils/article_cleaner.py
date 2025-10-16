"""
文章清洗工具
清理采集的文章，移除无效内容，准备作为知识库
"""
import os
import json
import re
from datetime import datetime
from typing import List, Dict, Tuple


class ArticleCleaner:
    """文章清洗器"""

    def __init__(self):
        """初始化清洗器"""
        self.stats = {
            'total': 0,
            'cleaned': 0,
            'removed': 0,
            'issues_fixed': {}
        }

    def clean_article(self, article: Dict) -> Tuple[Dict, List[str]]:
        """
        清洗单篇文章

        Args:
            article: 原始文章数据

        Returns:
            (清洗后的文章, 问题列表)
        """
        issues = []
        cleaned = article.copy()

        # 1. 清理标题
        title = cleaned.get('title', '').strip()
        if not title or title == '无标题':
            # 尝试从内容提取标题（第一个#标题）
            content = cleaned.get('content', '')
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            if title_match:
                title = title_match.group(1).strip()
                issues.append('从内容提取标题')
            else:
                # 使用URL或日期作为标题
                url = cleaned.get('url') or cleaned.get('link', '')
                if url:
                    # 从URL提取数字ID作为标题
                    url_match = re.search(r'/a/(\d+)', url)
                    if url_match:
                        title = f"文章_{url_match.group(1)}"
                        issues.append('使用URL生成标题')

        cleaned['title'] = title

        # 2. 清理内容
        content = cleaned.get('content', '')
        original_length = len(content)

        # 移除常见的无用内容
        patterns_to_remove = [
            # 版权声明
            r'版权声明.*?(?=\n\n|\Z)',
            # 返回搜狐等导航文字
            r'返回搜狐.*?(?=\n|\Z)',
            r'查看更多.*?(?=\n|\Z)',
            # 广告文字
            r'声明：.*?仅代表作者本人.*?(?=\n|\Z)',
            # 多余的空行（3个以上）
            r'\n{3,}',
            # 页脚信息
            r'阅读\s*\(\s*\d+\s*\).*?(?=\n|\Z)',
            # 社交媒体链接提示
            r'(微信|公众号|关注|订阅|分享).*?(?=\n|\Z)',
        ]

        for pattern in patterns_to_remove:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE | re.DOTALL)

        # 规范化空行
        content = re.sub(r'\n{3,}', '\n\n', content)

        # 清理首尾空白
        content = content.strip()

        if len(content) < original_length:
            issues.append(f'移除了{original_length - len(content)}字符的无用内容')

        cleaned['content'] = content

        # 3. 标准化字段
        # 确保有必要的字段
        if 'url' not in cleaned and 'link' in cleaned:
            cleaned['url'] = cleaned['link']

        if 'author' not in cleaned:
            if 'kazike' in cleaned.get('url', '').lower():
                cleaned['author'] = '数字生命卡兹克'
            elif 'maobidao' in cleaned.get('url', '').lower():
                cleaned['author'] = '猫笔刀'

        # 添加清洗时间戳
        cleaned['cleaned_at'] = datetime.now().isoformat()

        return cleaned, issues

    def should_remove_article(self, article: Dict) -> Tuple[bool, str]:
        """
        判断是否应该移除文章

        Args:
            article: 文章数据

        Returns:
            (是否移除, 原因)
        """
        content = article.get('content', '')
        title = article.get('title', '')

        # 1. 内容过短（可能采集失败）
        if len(content) < 200:
            return True, f"内容过短({len(content)}字)"

        # 2. 包含明显错误信息
        error_patterns = [
            r'404.*not\s*found',
            r'页面不存在',
            r'内容已删除',
            r'访问出错'
        ]
        for pattern in error_patterns:
            if re.search(pattern, content[:1000], re.IGNORECASE):
                return True, "包含错误信息"

        # 3. 标题和内容都为空
        if not title.strip() and len(content) < 100:
            return True, "标题和内容都为空"

        # 4. 内容重复度过高（全是重复文本）
        # 检查前1000字符中是否有大量重复
        if len(content) > 1000:
            sample = content[:1000]
            # 简单检查：看是否有超过50%的行是重复的
            lines = [l.strip() for l in sample.split('\n') if l.strip()]
            if len(lines) > 10:
                unique_lines = set(lines)
                if len(unique_lines) / len(lines) < 0.5:
                    return True, "内容重复度过高"

        return False, ""

    def clean_articles(self, articles: List[Dict], output_path: str = None) -> Dict:
        """
        批量清洗文章

        Args:
            articles: 文章列表
            output_path: 输出文件路径

        Returns:
            清洗结果统计
        """
        print(f"\n{'='*60}")
        print(f"开始清洗文章（共{len(articles)}篇）")
        print(f"{'='*60}\n")

        cleaned_articles = []
        removed_articles = []

        for i, article in enumerate(articles, 1):
            print(f"[{i}/{len(articles)}] 处理: {article.get('title', '无标题')[:50]}...")

            # 检查是否应该移除
            should_remove, reason = self.should_remove_article(article)
            if should_remove:
                print(f"  ❌ 移除: {reason}")
                removed_articles.append({
                    'article': article,
                    'reason': reason
                })
                self.stats['removed'] += 1
                continue

            # 清洗文章
            cleaned, issues = self.clean_article(article)

            if issues:
                print(f"  ✓ 已清洗: {', '.join(issues)}")
                for issue in issues:
                    self.stats['issues_fixed'][issue] = self.stats['issues_fixed'].get(issue, 0) + 1
            else:
                print(f"  ✓ 无需清洗")

            cleaned_articles.append(cleaned)
            self.stats['cleaned'] += 1

        self.stats['total'] = len(articles)

        # 保存清洗后的文章
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(cleaned_articles, f, ensure_ascii=False, indent=2)
            print(f"\n✅ 清洗后的文章已保存到: {output_path}")

        # 保存移除的文章记录
        if removed_articles and output_path:
            removed_path = output_path.replace('.json', '_removed.json')
            with open(removed_path, 'w', encoding='utf-8') as f:
                json.dump(removed_articles, f, ensure_ascii=False, indent=2)
            print(f"✅ 已移除的文章记录保存到: {removed_path}")

        # 打印统计
        print(f"\n{'='*60}")
        print(f"清洗完成!")
        print(f"{'='*60}")
        print(f"总文章数: {self.stats['total']}")
        print(f"✅ 保留: {self.stats['cleaned']} 篇")
        print(f"❌ 移除: {self.stats['removed']} 篇")
        print(f"保留率: {self.stats['cleaned']/self.stats['total']*100:.1f}%")

        if self.stats['issues_fixed']:
            print(f"\n修复的问题:")
            for issue, count in sorted(self.stats['issues_fixed'].items(), key=lambda x: x[1], reverse=True):
                print(f"  - {issue}: {count} 次")

        return {
            'cleaned_articles': cleaned_articles,
            'removed_articles': removed_articles,
            'stats': self.stats
        }


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='清洗采集的文章')
    parser.add_argument(
        'input_file',
        help='输入JSON文件路径'
    )
    parser.add_argument(
        '-o', '--output',
        help='输出文件路径（默认：在原文件名后加_cleaned）'
    )

    args = parser.parse_args()

    # 读取文章
    with open(args.input_file, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        base, ext = os.path.splitext(args.input_file)
        output_path = f"{base}_cleaned{ext}"

    # 清洗文章
    cleaner = ArticleCleaner()
    result = cleaner.clean_articles(articles, output_path)

    # 打印最终统计
    print(f"\n✅ 文章清洗完成!")
    print(f"📊 清洗后: {len(result['cleaned_articles'])} 篇文章")
    print(f"📁 保存位置: {output_path}")


if __name__ == '__main__':
    main()
