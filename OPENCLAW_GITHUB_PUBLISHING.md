# 通过OpenClaw配置GitHub发布

本指南介绍如何使用OpenClaw集成能力，通过GitHub API自动完成代码发布流程。

## 概述

OpenClaw支持通过Python脚本调用GitHub API实现：
- ✅ 自动创建GitHub仓库
- ✅ 推送代码到仓库
- ✅ 创建GitHub Release
- ✅ 管理标签和版本

## 前置准备

### 1. 获取GitHub Personal Access Token

1. 访问：https://github.com/settings/tokens
2. 点击 **"Generate new token (classic)"**
3. 设置Token名称（如：OpenClaw-Publisher）
4. 选择权限（必须勾选）：
   - ✅ **repo** - 完整的仓库访问权限
   - ✅ **workflow** - 工作流权限（可选）
5. 点击生成并**复制Token**（只显示一次！）

⚠️ **重要**：妥善保管Token，不要泄露给他人。

### 2. 安装依赖

```bash
pip install requests
```

## 使用方法

### 方法一：交互式发布（推荐）

```bash
cd /workspace/projects
python3 scripts/github_publisher.py
```

脚本会引导你完成：
1. 输入GitHub Token
2. 输入用户名（可选）
3. 输入仓库名称
4. 自动创建仓库
5. 推送代码
6. 创建Release

### 方法二：程序化调用

在Python代码中使用：

```python
from scripts.github_publisher import GitHubPublisher, publish_to_github

# 方式1：使用环境变量
import os
os.environ['GITHUB_TOKEN'] = 'your_github_token_here'
os.environ['GITHUB_USERNAME'] = 'your_username'

publish_to_github(
    token=os.environ['GITHUB_TOKEN'],
    username=os.environ['GITHUB_USERNAME'],
    repo_name='metabolomics-platform'
)

# 方式2：直接创建实例
publisher = GitHubPublisher(
    token='your_github_token_here',
    username='your_username'
)

# 创建仓库
repo = publisher.create_repository(
    repo_name='metabolomics-platform',
    description='代谢组学数据处理平台',
    private=False
)

# 推送代码
publisher.add_remote_and_push('metabolomics-platform')

# 创建Release
publisher.create_release(
    repo_name='metabolomics-platform',
    tag_name='v1.0.0',
    release_name='v1.0.0 - 初始版本',
    release_notes='第一个正式版本'
)
```

## 高级功能

### 1. 创建私有仓库

```python
repo = publisher.create_repository(
    repo_name='metabolomics-platform',
    description='私有仓库',
    private=True
)
```

### 2. 使用SSH推送

```python
publisher.add_remote_and_push(
    repo_name='metabolomics-platform',
    use_ssh=True
)
```

注意：使用SSH需要先配置SSH密钥。

### 3. 创建草稿Release

```python
publisher.create_release(
    repo_name='metabolomics-platform',
    tag_name='v1.0.0',
    release_name='v1.0.0',
    release_notes='内容...',
    draft=True  # 草稿模式
)
```

### 4. 批量操作

```python
# 创建多个仓库
repos = ['project-1', 'project-2', 'project-3']
for repo_name in repos:
    publisher.create_repository(repo_name)
    publisher.add_remote_and_push(repo_name)
```

## 集成到OpenClaw

### 1. 作为Skill使用

创建自定义Skill文件 `workspace/skills/github-publisher/skill.json`:

```json
{
  "name": "github-publisher",
  "description": "GitHub仓库自动发布工具",
  "version": "1.0.0",
  "entrypoint": "scripts/github_publisher.py",
  "parameters": {
    "token": "GitHub Personal Access Token",
    "username": "GitHub用户名",
    "repo_name": "仓库名称"
  }
}
```

### 2. 通过飞书触发

在飞书中发送消息：

```
发布到GitHub metabolomics-platform
```

配置OpenClaw响应规则，自动调用发布脚本。

### 3. 定时任务

使用OpenClaw的cron功能定时发布：

```json
{
  "cron": {
    "schedule": "0 0 * * 0",
    "command": "python3 scripts/github_publisher.py",
    "description": "每周发布一次"
  }
}
```

## 故障排查

### 问题1：Token无效

**错误信息**：
```
401 Unauthorized
```

**解决方法**：
1. 检查Token是否正确复制
2. 确认Token有repo权限
3. Token可能已过期，重新生成

### 问题2：仓库已存在

**错误信息**：
```
422 Unprocessable Entity
```

**解决方法**：
脚本会自动检测并尝试使用现有仓库，或手动删除后重试。

### 问题3：推送失败

**错误信息**：
```
fatal: Authentication failed
```

**解决方法**：
1. 检查网络连接
2. 验证Token权限
3. 尝试使用SSH方式

### 问题4：分支名称问题

如果GitHub默认分支不是`master`：

```python
# 修改脚本中的分支名
subprocess.run(["git", "push", "-u", "origin", "main"], ...)
```

## 安全建议

### 1. Token管理

- ✅ 使用环境变量存储Token
- ✅ 不要将Token提交到Git
- ✅ 定期轮换Token
- ✅ 使用最小权限原则

### 2. .gitignore配置

确保.gitignore包含：
```
.env
*.token
github_credentials.json
```

### 3. 访问控制

```python
# 只读Token用于发布到其他仓库
read_only_token = "github_pat_xxx"
# 完整权限Token用于自己管理
full_token = "github_pat_yyy"
```

## 扩展功能

### 1. 自动生成Release Notes

```python
def generate_release_notes():
    """从Git历史生成Release Notes"""
    result = subprocess.run(
        ["git", "log", "--oneline", "-10"],
        capture_output=True,
        text=True
    )

    commits = result.stdout.strip().split('\n')
    notes = "## 最近更新\n\n"
    for commit in commits:
        notes += f"- {commit}\n"

    return notes
```

### 2. 多仓库管理

```python
class MultiRepoManager:
    """管理多个GitHub仓库"""

    def __init__(self, token):
        self.publisher = GitHubPublisher(token)

    def publish_to_multiple(self, repos):
        """发布到多个仓库"""
        for repo_config in repos:
            self.publisher.create_repository(**repo_config)
```

### 3. 自动化测试集成

```python
def publish_with_tests():
    """先测试后发布"""
    # 运行测试
    test_result = subprocess.run(["pytest", "--cov"])
    if test_result.returncode != 0:
        print("❌ 测试失败，取消发布")
        return

    # 测试通过，发布
    publish_to_github(...)
```

## 完整示例

```python
#!/usr/bin/env python3
"""完整的GitHub发布流程示例"""

import os
from pathlib import Path
from scripts.github_publisher import GitHubPublisher

def main():
    # 配置
    TOKEN = os.environ.get('GITHUB_TOKEN')
    USERNAME = "your-username"
    REPO_NAME = "metabolomics-platform"

    if not TOKEN:
        print("请设置GITHUB_TOKEN环境变量")
        return

    # 创建发布器
    publisher = GitHubPublisher(token=TOKEN, username=USERNAME)

    # 1. 创建仓库
    repo = publisher.create_repository(
        REPO_NAME,
        description="代谢组学数据处理平台",
        private=False
    )

    if not repo:
        print("❌ 创建仓库失败")
        return

    print(f"✅ 仓库已创建: {repo['html_url']}")

    # 2. 推送代码
    publisher.add_remote_and_push(REPO_NAME)

    # 3. 创建Release
    release_notes = f"""## v1.0.0

### 主要功能
- 支持多种质谱数据格式
- PCA分析和可视化
- 差异代谢物挖掘
- 通路注释功能

### 技术栈
- Python FastAPI
- R统计分析
- Chart.js可视化

### 快速开始
\`\`\`bash
git clone {repo['clone_url']}
cd metabolomics-platform
python3 backend/metabolomics_api.py
\`\`\`
"""

    publisher.create_release(
        REPO_NAME,
        tag_name="v1.0.0",
        release_name="v1.0.0 - 初始版本",
        release_notes=release_notes
    )

    print("🎉 发布完成！")

if __name__ == "__main__":
    main()
```

## 相关链接

- GitHub Token创建：https://github.com/settings/tokens
- GitHub API文档：https://docs.github.com/en/rest
- OpenClaw文档：https://docs.openclaw.ai/

## 总结

通过OpenClaw配置GitHub发布，你可以：

1. ✅ 自动化创建和配置GitHub仓库
2. ✅ 一键推送代码
3. ✅ 自动创建Release
4. ✅ 集成到OpenClaw的工作流
5. ✅ 通过飞书等渠道触发

现在你可以开始使用OpenClaw的GitHub发布功能了！🚀
