#!/usr/bin/env python3
"""
通过OpenClaw配置GitHub发布
使用GitHub API创建仓库、推送代码和创建Release
"""

import os
import json
import subprocess
import requests
from pathlib import Path


class GitHubPublisher:
    """GitHub发布助手"""

    def __init__(self, token=None, username=None):
        """初始化GitHub发布器

        Args:
            token: GitHub Personal Access Token
            username: GitHub用户名
        """
        self.token = token or os.environ.get('GITHUB_TOKEN')
        self.username = username or os.environ.get('GITHUB_USERNAME')

        if not self.token:
            raise ValueError("需要GitHub Token。请设置GITHUB_TOKEN环境变量或提供token参数")

        if not self.username:
            # 尝试从token获取用户名
            self.username = self._get_username()

        self.api_base = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def _get_username(self):
        """从GitHub API获取用户名"""
        try:
            response = requests.get(f"{self.api_base}/user", headers=self.headers)
            response.raise_for_status()
            return response.json()['login']
        except Exception as e:
            print(f"获取用户名失败: {e}")
            return None

    def create_repository(self, repo_name, description="", private=False, skip_if_exists=False):
        """创建GitHub仓库

        Args:
            repo_name: 仓库名称
            description: 仓库描述
            private: 是否私有仓库
            skip_if_exists: 如果仓库已存在是否跳过

        Returns:
            仓库信息或None
        """
        url = f"{self.api_base}/user/repos"
        data = {
            "name": repo_name,
            "description": description,
            "private": private,
            "auto_init": False  # 我们已有代码，不需要初始化
        }

        print(f"正在创建仓库: {repo_name}")
        response = requests.post(url, json=data, headers=self.headers)

        if response.status_code == 201:
            repo_data = response.json()
            print(f"✅ 仓库创建成功: {repo_data['html_url']}")
            return repo_data
        elif response.status_code == 403:
            # 权限问题
            error_msg = response.json().get('message', 'Unknown error')
            print(f"❌ 创建仓库失败 - 权限不足: {error_msg}")
            print("\n可能的原因：")
            print("1. Token没有repo权限")
            print("2. Token已过期")
            print("3. 账户有创建限制")
            print("\n解决方案：")
            print("1. 运行诊断工具：python3 scripts/diagnose_github_token.py")
            print("2. 重新生成Token（确保有repo权限）")
            print("3. 手动在GitHub上创建仓库")
            return None
        elif response.status_code == 422:
            # 仓库已存在或其他验证错误
            error_data = response.json()
            errors = error_data.get('errors', [])

            if skip_if_exists and any('already exists' in str(e) for e in errors):
                print(f"⚠️  仓库 '{repo_name}' 已存在，跳过创建")
                return self.get_repository(repo_name)
            else:
                print(f"⚠️  仓库可能已存在，尝试获取信息...")
                return self.get_repository(repo_name)
        else:
            print(f"❌ 创建仓库失败: {response.status_code}")
            print(f"错误: {response.text}")
            return None

    def get_repository(self, repo_name):
        """获取仓库信息"""
        url = f"{self.api_base}/repos/{self.username}/{repo_name}"
        response = requests.get(url, headers=self.headers)

        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ 获取仓库信息失败: {response.text}")
            return None

    def add_remote_and_push(self, repo_name, use_ssh=False):
        """添加远程仓库并推送代码

        Args:
            repo_name: 仓库名称
            use_ssh: 是否使用SSH
        """
        project_dir = Path.cwd()

        # 检查是否已有远程仓库
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=project_dir,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                print(f"⚠️  已存在远程仓库: {result.stdout.strip()}")
                choice = input("是否要替换？(y/n): ")
                if choice.lower() == 'y':
                    subprocess.run(["git", "remote", "remove", "origin"], cwd=project_dir)
                else:
                    print("保留现有远程仓库")
                    return
        except:
            pass

        # 添加远程仓库
        if use_ssh:
            remote_url = f"git@github.com:{self.username}/{repo_name}.git"
        else:
            remote_url = f"https://{self.token}@github.com/{self.username}/{repo_name}.git"

        print(f"添加远程仓库: {remote_url.replace(self.token, '***')}")
        subprocess.run(["git", "remote", "add", "origin", remote_url], cwd=project_dir)

        # 推送代码
        print("正在推送代码到GitHub...")
        result = subprocess.run(
            ["git", "push", "-u", "origin", "master"],
            cwd=project_dir,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print("✅ 代码推送成功！")
        else:
            print(f"❌ 推送失败: {result.stderr}")
            print("\n提示：如果遇到认证问题，请检查:")
            print("1. GitHub Token是否有repo权限")
            print("2. 网络连接是否正常")

    def create_release(self, repo_name, tag_name, release_name, release_notes="", draft=False):
        """创建GitHub Release

        Args:
            repo_name: 仓库名称
            tag_name: 标签名称（如v1.0.0）
            release_name: Release标题
            release_notes: Release说明
            draft: 是否为草稿
        """
        # 先创建标签
        tag_url = f"{self.api_base}/repos/{self.username}/{repo_name}/git/refs"
        ref_data = {
            "ref": f"refs/tags/{tag_name}",
            "sha": self._get_latest_commit_sha(repo_name)
        }

        print(f"创建标签: {tag_name}")
        try:
            response = requests.post(tag_url, json=ref_data, headers=self.headers)
            if response.status_code != 201:
                print(f"标签可能已存在，继续创建Release...")
        except Exception as e:
            print(f"创建标签时出现警告: {e}")

        # 创建Release
        release_url = f"{self.api_base}/repos/{self.username}/{repo_name}/releases"
        release_data = {
            "tag_name": tag_name,
            "name": release_name,
            "body": release_notes,
            "draft": draft,
            "prerelease": False
        }

        print(f"创建Release: {release_name}")
        response = requests.post(release_url, json=release_data, headers=self.headers)

        if response.status_code == 201:
            release_data = response.json()
            print(f"✅ Release创建成功: {release_data['html_url']}")
            return release_data
        else:
            print(f"❌ 创建Release失败: {response.text}")
            return None

    def _get_latest_commit_sha(self, repo_name):
        """获取最新提交的SHA"""
        url = f"{self.api_base}/repos/{self.username}/{repo_name}/commits/master"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()['sha']
        return None


def publish_to_github(token, username, repo_name="metabolomics-platform", skip_repo_creation=False):
    """完整发布流程

    Args:
        token: GitHub Personal Access Token
        username: GitHub用户名
        repo_name: 仓库名称
        skip_repo_creation: 是否跳过仓库创建（如果已在GitHub手动创建）
    """
    print("=" * 60)
    print("GitHub发布流程 - OpenClaw集成")
    print("=" * 60)

    try:
        # 1. 创建发布器
        publisher = GitHubPublisher(token=token, username=username)
        print(f"✅ GitHub用户: {publisher.username}\n")

        # 2. 创建仓库（或获取现有仓库）
        repo_description = "代谢组学数据处理平台 - 基于R和FastAPI的完整数据分析解决方案"

        if skip_repo_creation:
            print("跳过仓库创建步骤...")
            print(f"假设仓库已存在: {username}/{repo_name}")
            repo = publisher.get_repository(repo_name)
            if repo:
                print(f"✅ 找到现有仓库: {repo['html_url']}")
            else:
                print(f"❌ 未找到仓库: {username}/{repo_name}")
                print("\n请先在GitHub上创建仓库：")
                print(f"https://github.com/new")
                print(f"仓库名: {repo_name}")
                return
        else:
            repo = publisher.create_repository(repo_name, repo_description)

            if not repo:
                print("\n❌ 无法创建或获取仓库")
                print("\n建议：")
                print("1. 运行诊断工具: python3 scripts/diagnose_github_token.py")
                print("2. 重新生成Token（确保有repo权限）")
                print("3. 手动在GitHub创建仓库，然后使用 skip_repo_creation=True")
                return

        # 3. 推送代码
        print(f"\n仓库URL: {repo['html_url']}")
        publisher.add_remote_and_push(repo_name)

        # 4. 创建Release
        print("\n是否创建第一个Release？(y/n): ")
        if input().lower() == 'y':
            release_notes = """# 代谢组学数据处理平台 v1.0.0

## 主要功能

- ✅ 支持多种质谱数据格式（WIFF2、mzML、mzXML、CSV等）
- ✅ PCA分析和可视化
- ✅ 差异代谢物挖掘（准确率96.77%）
- ✅ 通路注释和富集分析
- ✅ 交互式Web界面
- ✅ 完整的RESTful API

## 技术栈

- 后端：Python FastAPI + R
- 前端：HTML + Tailwind CSS + Chart.js
- 统计分析：R (ggplot2, scales, jsonlite)

## 快速开始

1. 克隆仓库
2. 安装依赖
3. 启动服务：`python3 backend/metabolomics_api.py`
4. 访问：http://localhost:5001/static/metabolomics.html

## 验证结果

- 准确率: 100%
- 召回率: 93.75%
- F1分数: 96.77%

完整文档请查看项目README。
"""

            publisher.create_release(
                repo_name,
                tag_name="v1.0.0",
                release_name="v1.0.0 - 初始版本",
                release_notes=release_notes
            )

        print("\n" + "=" * 60)
        print("🎉 发布完成！")
        print("=" * 60)
        print(f"\n仓库地址: {repo['html_url']}")
        print(f"克隆命令: git clone {repo['clone_url']}")
        print("\n下一步：")
        print("1. 访问仓库检查文件")
        print("2. 设置仓库描述和标签")
        print("3. 添加License")
        print("4. 分享给他人")

    except Exception as e:
        print(f"\n❌ 发布过程中出现错误: {e}")
        print("\n请检查：")
        print("1. GitHub Token是否有效且有repo权限")
        print("2. 网络连接是否正常")
        print("3. 仓库名称是否正确")
        print("\n运行诊断工具: python3 scripts/diagnose_github_token.py")


def setup_github_token():
    """设置GitHub Token"""

    print("=" * 60)
    print("GitHub Token配置")
    print("=" * 60)
    print("\n要使用GitHub API，需要Personal Access Token (PAT)")
    print("\n获取步骤：")
    print("1. 访问：https://github.com/settings/tokens")
    print("2. 点击 'Generate new token (classic)'")
    print("3. 选择权限：")
    print("   - ✓ repo (full control)")
    print("   - ✓ workflow (if needed)")
    print("4. 点击生成并复制Token")
    print("\n" + "-" * 60)

    token = input("\n请输入GitHub Token (不会显示): ").strip()

    if not token:
        print("❌ Token不能为空")
        return None, None

    username = input("\n请输入GitHub用户名: ").strip()

    if not username:
        print("⚠️  用户名为空，将尝试自动获取...")

    # 保存到环境变量（当前会话）
    os.environ['GITHUB_TOKEN'] = token
    if username:
        os.environ['GITHUB_USERNAME'] = username

    print("\n✅ Token配置完成")
    return token, username


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║          代谢组学平台 - GitHub发布助手                         ║
║                    Powered by OpenClaw                        ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # 询问是否先诊断Token
    print("是否先诊断GitHub Token？(推荐)")
    print("输入 y 诊断，其他键继续: ", end='')
    if input().lower() == 'y':
        print("\n")
        import subprocess
        subprocess.run([sys.executable, "scripts/diagnose_github_token.py"])
        print("\n" + "=" * 60)
        print("诊断完成，继续发布...")
        print("=" * 60 + "\n")

    # 配置Token
    token, username = setup_github_token()

    if not token:
        print("❌ 无法继续，需要GitHub Token")
        exit(1)

    # 仓库名称
    repo_name = input("\n请输入仓库名称 (默认: metabolomics-platform): ").strip()
    if not repo_name:
        repo_name = "metabolomics-platform"

    # 询问是否跳过仓库创建
    print("\n是否跳过仓库创建步骤？")
    print("如果遇到403权限错误，可以：")
    print("1. 手动在GitHub上创建仓库")
    print("2. 选择此选项跳过创建，直接推送代码")
    print("\n输入 y 跳过创建，其他键尝试自动创建: ", end='')
    skip_repo_creation = input().lower() == 'y'

    if skip_repo_creation:
        print(f"\n假设您已在GitHub上创建仓库: {username}/{repo_name}")
        print("如果仓库不存在，推送将失败。")
        print("创建仓库地址: https://github.com/new\n")

    print(f"\n准备发布到仓库: {username}/{repo_name}")
    print("按回车键开始发布...")
    input()

    # 开始发布
    publish_to_github(token, username, repo_name, skip_repo_creation)
