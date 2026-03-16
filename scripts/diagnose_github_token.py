#!/usr/bin/env python3
"""
GitHub Token诊断工具
检查Token权限并提供解决方案
"""

import requests
import sys


def diagnose_github_token(token):
    """诊断GitHub Token权限和问题"""

    print("=" * 60)
    print("GitHub Token 诊断工具")
    print("=" * 60)
    print()

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    # 1. 检查Token是否有效
    print("[1/5] 检查Token有效性...")
    try:
        response = requests.get("https://api.github.com/user", headers=headers)

        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ Token有效！")
            print(f"   用户: {user_data.get('login')}")
            print(f"   ID: {user_data.get('id')}")
            username = user_data.get('login')
        else:
            print(f"❌ Token无效或已过期")
            print(f"   状态码: {response.status_code}")
            print(f"   错误: {response.text}")
            return None, None
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return None, None

    print()

    # 2. 检查Token权限范围
    print("[2/5] 检查Token权限...")
    # 通过创建一个测试仓库来检查权限
    try:
        test_repo_data = {
            "name": "test-token-check-" + str(hash(token))[-8:],
            "description": "Token权限测试",
            "private": False,
            "auto_init": False
        }

        response = requests.post(
            "https://api.github.com/user/repos",
            json=test_repo_data,
            headers=headers
        )

        if response.status_code == 201:
            print("✅ Token有创建仓库的权限")

            # 删除测试仓库
            repo_full_name = f"{username}/{test_repo_data['name']}"
            delete_response = requests.delete(
                f"https://api.github.com/repos/{repo_full_name}",
                headers=headers
            )
            if delete_response.status_code == 204:
                print("✅ 测试仓库已清理")

            has_repo_permission = True
        elif response.status_code == 403:
            print("❌ Token没有创建仓库的权限")
            print(f"   错误: {response.json().get('message', 'Unknown error')}")
            has_repo_permission = False
        else:
            print(f"⚠️  权限检查失败: {response.status_code}")
            print(f"   错误: {response.text}")
            has_repo_permission = False
    except Exception as e:
        print(f"❌ 权限检查异常: {e}")
        has_repo_permission = False

    print()

    # 3. 检查账户状态
    print("[3/5] 检查账户状态...")
    try:
        response = requests.get(f"https://api.github.com/user/{username}", headers=headers)
        if response.status_code == 200:
            print(f"✅ 账户状态正常")
            print(f"   类型: {response.json().get('type')}")
            print(f"   站点管理员: {response.json().get('site_admin', False)}")
        else:
            print(f"⚠️  账户状态异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 账户检查失败: {e}")

    print()

    # 4. 检查是否需要使用组织端点
    print("[4/5] 检查用户类型...")
    try:
        response = requests.get("https://api.github.com/user", headers=headers)
        if response.status_code == 200:
            user_type = response.json().get('type')
            print(f"✅ 用户类型: {user_type}")
            if user_type == 'Organization':
                print("   ⚠️  检测到组织账户，可能需要不同的API端点")
    except Exception as e:
        print(f"❌ 用户类型检查失败: {e}")

    print()

    # 5. 生成诊断报告
    print("[5/5] 生成诊断报告...")
    print()

    return username, has_repo_permission


def print_solutions(username, has_repo_permission):
    """打印解决方案"""

    print("=" * 60)
    print("解决方案")
    print("=" * 60)
    print()

    if not has_repo_permission:
        print("问题：Token没有创建仓库的权限")
        print()
        print("解决方案 1：重新生成Token（推荐）")
        print("-" * 60)
        print("1. 访问：https://github.com/settings/tokens")
        print("2. 点击 'Generate new token (classic)'")
        print("3. 确保勾选以下权限：")
        print("   ✓ repo (full control of private repositories)")
        print("   ✓ repo:status")
        print("   ✓ repo_deployment")
        print("   ✓ public_repo")
        print("   ✓ workflow")
        print("4. 设置过期时间（建议90天）")
        print("5. 点击生成并复制Token")
        print()

        print("解决方案 2：使用现有的GitHub仓库")
        print("-" * 60)
        print("如果无法创建新仓库，可以：")
        print("1. 在GitHub网页上手动创建仓库")
        print("2. 使用脚本只推送代码")
        print("3. 跳过仓库创建步骤")
        print()

    print("解决方案 3：手动推送（绕过API）")
    print("-" * 60)
    print("使用传统Git命令：")
    print(f"```bash")
    print(f"# 1. 在GitHub创建仓库")
    print(f"# 访问：https://github.com/new")
    print(f"# 仓库名：metabolomics-platform")
    print(f"")
    print(f"# 2. 推送代码")
    print(f"cd /workspace/projects")
    print(f"git remote add origin https://github.com/{username}/metabolomics-platform.git")
    print(f"git push -u origin master")
    print(f"```")
    print()

    print("解决方案 4：检查账户限制")
    print("-" * 60)
    print("某些情况下账户可能有限制：")
    print("1. 检查邮箱是否验证")
    print("2. 检查是否有未支付的费用")
    print("3. 检查账户是否被限制")
    print("4. 联系GitHub支持")
    print()

    print("解决方案 5：使用GitHub CLI")
    print("-" * 60)
    print("安装并使用GitHub CLI：")
    print(f"```bash")
    print(f"# 安装gh CLI")
    print(f"curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg")
    print(f"echo \"deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main\" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null")
    print(f"sudo apt update")
    print(f"sudo apt install gh")
    print(f"")
    print(f"# 登录")
    print(f"gh auth login")
    print(f"")
    print(f"# 创建仓库")
    print(f"cd /workspace/projects")
    print(f"gh repo create metabolomics-platform --public --source=. --push")
    print(f"```")
    print()


def test_manual_push(username, token):
    """测试手动推送"""

    print("=" * 60)
    print("测试手动推送")
    print("=" * 60)
    print()

    # 尝试先手动创建仓库
    print("步骤1：请先在GitHub上手动创建仓库")
    print(f"访问：https://github.com/new")
    print(f"仓库名：metabolomics-platform")
    print(f"描述：代谢组学数据处理平台")
    print(f"选择：Public或Private")
    print(f"不要初始化README")
    print()

    input("按回车键继续...")

    # 检查远程仓库
    import subprocess
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"⚠️  已存在远程仓库：{result.stdout.strip()}")
            choice = input("是否替换？(y/n): ")
            if choice.lower() == 'y':
                subprocess.run(["git", "remote", "remove", "origin"])
            else:
                print("保留现有远程仓库")
                return
    except:
        pass

    # 添加远程仓库
    remote_url = f"https://{token}@github.com/{username}/metabolomics-platform.git"
    print(f"添加远程仓库...")
    subprocess.run(["git", "remote", "add", "origin", remote_url])

    # 推送
    print(f"推送代码...")
    result = subprocess.run(
        ["git", "push", "-u", "origin", "master"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print("✅ 推送成功！")
        print(f"\n访问仓库：https://github.com/{username}/metabolomics-platform")
    else:
        print(f"❌ 推送失败：{result.stderr}")


def main():
    """主函数"""

    print("\n🔍 GitHub Token 诊断工具")
    print()

    token = input("请输入GitHub Token: ").strip()

    if not token:
        print("❌ Token不能为空")
        sys.exit(1)

    print()

    # 诊断Token
    username, has_repo_permission = diagnose_github_token(token)

    if not username:
        print("\n❌ 无法继续，请检查Token")
        sys.exit(1)

    # 打印解决方案
    print_solutions(username, has_repo_permission)

    # 询问是否测试手动推送
    print("\n" + "=" * 60)
    print("是否测试手动推送？（绕过API创建仓库）")
    print("=" * 60)
    choice = input("\n输入 y 测试，其他键退出: ").strip()

    if choice.lower() == 'y':
        test_manual_push(username, token)

    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
