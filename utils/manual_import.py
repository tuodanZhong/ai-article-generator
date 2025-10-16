"""
手动导入工具
用于导入无RSS源的公众号文章
"""
import json
import os
from datetime import datetime
from typing import List, Dict


class ManualImporter:
    """手动文章导入器"""

    def __init__(self, output_dir: str = "output/samples"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def import_from_text_files(self, files_dir: str, account_name: str) -> List[Dict]:
        """
        从文本文件批量导入

        Args:
            files_dir: 文本文件目录
            account_name: 公众号名称

        Returns:
            导入的文章列表
        """
        articles = []

        if not os.path.exists(files_dir):
            print(f"目录不存在: {files_dir}")
            return articles

        # 遍历txt文件
        for filename in os.listdir(files_dir):
            if filename.endswith('.txt'):
                filepath = os.path.join(files_dir, filename)
                article = self._parse_text_file(filepath, account_name)
                if article:
                    articles.append(article)

        print(f"成功导入 {len(articles)} 篇文章")
        return articles

    def _parse_text_file(self, filepath: str, account_name: str) -> Dict:
        """解析单个文本文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # 尝试提取标题（第一行或文件名）
            lines = content.strip().split('\n')
            title = lines[0].strip() if lines else os.path.basename(filepath)

            # 如果第一行看起来像标题，就把它作为标题
            if len(title) < 50 and not title.startswith('http'):
                content_text = '\n'.join(lines[1:])
            else:
                title = os.path.basename(filepath).replace('.txt', '')
                content_text = content

            return {
                'title': title,
                'content': content_text.strip(),
                'author': account_name,
                'published': datetime.now(),
                'source_type': 'manual_import',
                'link': ''
            }

        except Exception as e:
            print(f"解析文件失败 {filepath}: {str(e)}")
            return None

    def create_template_files(self, output_dir: str, count: int = 5):
        """
        创建模板文件供手动填写

        Args:
            output_dir: 输出目录
            count: 创建数量
        """
        os.makedirs(output_dir, exist_ok=True)

        template = """文章标题放这里（这一行会被识别为标题）

正文内容从这里开始...

可以包含多个段落。

建议每篇文章包含完整的内容，包括：
- 开头
- 主体观点
- 结尾

这样AI才能更好地学习风格。
"""

        for i in range(1, count + 1):
            filename = f"article_{i:02d}.txt"
            filepath = os.path.join(output_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(template)

        print(f"已创建 {count} 个模板文件到: {output_dir}")
        print(f"请编辑这些txt文件，填入真实的文章内容")

    def import_from_json(self, json_file: str) -> List[Dict]:
        """
        从JSON文件导入

        JSON格式：
        [
          {
            "title": "文章标题",
            "content": "文章内容...",
            "published": "2025-10-15"  // 可选
          },
          ...
        ]
        """
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            articles = []
            for item in data:
                article = {
                    'title': item.get('title', ''),
                    'content': item.get('content', ''),
                    'author': item.get('author', ''),
                    'published': item.get('published', datetime.now()),
                    'source_type': 'manual_import',
                    'link': item.get('link', '')
                }
                articles.append(article)

            print(f"从JSON导入 {len(articles)} 篇文章")
            return articles

        except Exception as e:
            print(f"JSON导入失败: {str(e)}")
            return []

    def save_articles(self, articles: List[Dict], filename: str):
        """保存导入的文章"""
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2, default=str)

        print(f"文章已保存到: {filepath}")


def quick_import_guide():
    """快速导入指南"""
    guide = """
    ╔═══════════════════════════════════════════════════════════╗
    ║   数字生命卡兹克文章导入指南                                ║
    ╚═══════════════════════════════════════════════════════════╝

    方式1: 从公众号复制粘贴（推荐）
    ─────────────────────────────────────
    1. 在微信里打开"数字生命卡兹克"公众号
    2. 选择最近的10-15篇文章
    3. 复制每篇文章的全文
    4. 粘贴到 data/kazike/article_01.txt, article_02.txt...
    5. 运行导入：
       python utils/manual_import.py

    方式2: 使用搜狗微信搜索
    ─────────────────────────────────────
    1. 访问: https://weixin.sogou.com/
    2. 搜索"数字生命卡兹克"
    3. 复制文章内容到txt文件
    4. 运行导入

    方式3: JSON批量导入
    ─────────────────────────────────────
    创建 kazike_articles.json:
    [
      {
        "title": "GPT-5的突破",
        "content": "最近OpenAI...",
        "published": "2025-10-15"
      }
    ]

    然后导入：
    importer = ManualImporter()
    articles = importer.import_from_json('kazike_articles.json')

    ═══════════════════════════════════════════════════════════

    Tips:
    - 建议导入10-15篇最近的文章
    - 确保文章内容完整，包含开头、正文、结尾
    - 导入后会自动保存到 output/samples/
    """
    print(guide)


if __name__ == "__main__":
    import sys

    importer = ManualImporter()

    # 显示使用指南
    quick_import_guide()

    # 创建模板文件
    print("\n是否创建导入模板？(y/n): ", end='')
    if input().lower() == 'y':
        importer.create_template_files("data/kazike_articles", count=10)
        print("\n✅ 模板已创建!")
        print("👉 请编辑 data/kazike_articles/ 目录下的txt文件")
        print("👉 填入真实文章后，再次运行此脚本导入")
    else:
        # 尝试导入
        print("\n开始导入...")
        articles = importer.import_from_text_files(
            files_dir="data/kazike_articles",
            account_name="数字生命卡兹克"
        )

        if articles:
            importer.save_articles(
                articles,
                f"kazike_style_samples_{datetime.now().strftime('%Y%m%d')}.json"
            )
            print(f"\n✅ 成功导入 {len(articles)} 篇文章!")
        else:
            print("\n⚠️  未找到文章，请先创建模板并填写内容")
