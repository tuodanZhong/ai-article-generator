#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理搜狐文章中的无关内容
删除"返回搜狐，查看更多"及其后面的所有内容
"""

import os
import sys
import re

def clean_article(filepath):
    """清理单个文章文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # 查找"返回搜狐"相关内容的位置
        patterns = [
            r'\[返回搜狐.*',
            r'返回搜狐.*',
            r'\*\*返回搜狐.*',
        ]

        original_length = len(content)
        cleaned = content

        for pattern in patterns:
            # 删除匹配的内容及其后面的所有内容
            match = re.search(pattern, cleaned, re.IGNORECASE | re.DOTALL)
            if match:
                cleaned = cleaned[:match.start()]
                break

        # 去除末尾多余的空行
        cleaned = cleaned.rstrip() + '\n'

        if len(cleaned) < original_length:
            # 内容被清理了，保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            removed = original_length - len(cleaned)
            return True, removed

        return False, 0

    except Exception as e:
        print(f"错误: {filepath} - {str(e)}")
        return False, 0


def main():
    """清理所有文章"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    articles_dir = os.path.join(base_dir, 'data', 'kazike_sohu')

    if not os.path.exists(articles_dir):
        print(f"目录不存在: {articles_dir}")
        sys.exit(1)

    print("开始清理搜狐文章...")
    print("="*80)

    cleaned_count = 0
    total_removed = 0

    # 遍历所有文章文件
    for filename in sorted(os.listdir(articles_dir)):
        if filename.startswith('article_') and filename.endswith('.txt'):
            filepath = os.path.join(articles_dir, filename)

            was_cleaned, removed_chars = clean_article(filepath)

            if was_cleaned:
                cleaned_count += 1
                total_removed += removed_chars
                print(f"✓ {filename}: 删除了 {removed_chars} 个字符")
            else:
                print(f"- {filename}: 无需清理")

    print("="*80)
    print(f"清理完成！")
    print(f"  处理文件数: {len([f for f in os.listdir(articles_dir) if f.startswith('article_')])}")
    print(f"  清理文件数: {cleaned_count}")
    print(f"  删除字符数: {total_removed}")
    print("="*80)


if __name__ == '__main__':
    main()
