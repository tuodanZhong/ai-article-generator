#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知乎文章简易采集器 - 使用手动列表
由于知乎API限制，这个版本需要手动提供文章URL列表
"""

import os
import sys
import json
import time
from typing import List, Dict
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def collect_from_url_list(url_list_file: str, save_dir: str):
    """
    从URL列表文件采集文章

    Args:
        url_list_file: 包含文章URL的文本文件，每行一个URL
        save_dir: 保存目录
    """
    print("知乎文章简易采集器")
    print("="*80)
    print(f"URL列表文件: {url_list_file}")
    print(f"保存目录: {save_dir}")
    print("="*80)

    # 读取URL列表
    try:
        with open(url_list_file, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        print(f"❌ 找不到文件: {url_list_file}")
        print("\n请创建该文件，每行一个知乎文章URL，例如：")
        print("https://zhuanlan.zhihu.com/p/123456")
        print("https://www.zhihu.com/question/123456/answer/789012")
        return

    if not urls:
        print("❌ URL列表为空")
        return

    print(f"\n找到 {len(urls)} 个URL")
    print("\n说明:")
    print("由于知乎反爬虫限制，本脚本只生成采集配置。")
    print("请使用以下两种方式之一进行实际采集：\n")
    print("方式1: 使用 Claude Code 的 MCP Firecrawl 工具")
    print("  - 在 Claude Code 中运行命令采集每个URL")
    print("  - 自动保存到指定目录\n")
    print("方式2: 手动复制粘贴")
    print("  - 打开每个URL")
    print("  - 复制文章内容")
    print("  - 保存为 article_XX.txt\n")

    # 创建保存目录
    os.makedirs(save_dir, exist_ok=True)

    # 生成采集清单
    manifest = {
        'total_urls': len(urls),
        'created_at': datetime.now().isoformat(),
        'urls': []
    }

    for idx, url in enumerate(urls, 1):
        manifest['urls'].append({
            'index': idx,
            'url': url,
            'filename': f"article_{idx:02d}.txt",
            'status': 'pending'
        })

    # 保存清单
    manifest_file = os.path.join(save_dir, 'collection_manifest.json')
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"\n✓ 采集清单已生成: {manifest_file}")
    print("\n" + "="*80)
    print("URL列表:")
    print("="*80)

    for idx, url in enumerate(urls, 1):
        print(f"{idx:2d}. {url}")

    print("\n" + "="*80)
    print("采集命令示例（在 Claude Code 中执行）:")
    print("="*80)

    for idx, url in enumerate(urls, 1):
        output_file = os.path.join(save_dir, f"article_{idx:02d}.txt")
        print(f"\n# 文章 {idx}")
        print(f"# URL: {url}")
        print(f"# 输出: {output_file}")
        print(f"# 使用 MCP firecrawl_scrape 工具采集并保存")


def create_sample_url_list():
    """创建示例URL列表文件"""
    sample_file = "data/zhihu_urls.txt"

    sample_content = """# 知乎文章URL列表
# 每行一个URL，# 开头的行为注释
#
# 如何获取URL：
# 1. 访问 https://www.zhihu.com/people/Khazix/posts
# 2. 找到感兴趣的文章
# 3. 复制文章链接
# 4. 粘贴到此文件
#
# 示例：
# https://zhuanlan.zhihu.com/p/123456789
# https://www.zhihu.com/question/123456/answer/789012

"""

    os.makedirs(os.path.dirname(sample_file), exist_ok=True)

    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write(sample_content)

    print(f"✓ 示例文件已创建: {sample_file}")
    print("\n请编辑该文件，添加要采集的知乎文章URL")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='知乎文章简易采集器')
    parser.add_argument('--urls', '-u', help='URL列表文件 (默认: data/zhihu_urls.txt)')
    parser.add_argument('--output', '-o', help='保存目录 (默认: data/zhihu_articles)')
    parser.add_argument('--create-sample', action='store_true', help='创建示例URL列表文件')

    args = parser.parse_args()

    if args.create_sample:
        create_sample_url_list()
        return

    # 设置默认值
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    urls_file = args.urls or os.path.join(base_dir, 'data', 'zhihu_urls.txt')
    output_dir = args.output or os.path.join(base_dir, 'data', 'zhihu_articles')

    # 检查URL列表文件是否存在
    if not os.path.exists(urls_file):
        print(f"URL列表文件不存在: {urls_file}")
        print("\n使用以下命令创建示例文件：")
        print(f"python3 {sys.argv[0]} --create-sample")
        return

    # 执行采集
    collect_from_url_list(urls_file, output_dir)


if __name__ == '__main__':
    main()
