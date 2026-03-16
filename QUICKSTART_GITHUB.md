# 🚀 GitHub发布快速启动指南

## 三步完成GitHub发布

### 第1步：获取GitHub Token（2分钟）

1. 访问：https://github.com/settings/tokens
2. 点击 "Generate new token (classic)"
3. 勾选权限：
   - ✅ **repo** (必须)
   - ✅ **workflow** (可选)
4. 点击生成并复制Token

### 第2步：运行发布脚本（1分钟）

```bash
cd /workspace/projects
python3 scripts/github_publisher.py
```

按照提示输入：
1. GitHub Token（粘贴刚才复制的）
2. GitHub用户名
3. 仓库名称（默认：metabolomics-platform）

### 第3步：确认发布（30秒）

脚本会自动：
- ✅ 创建GitHub仓库
- ✅ 推送代码
- ✅ 创建Release（可选）

完成后访问你的仓库！

## 常用命令

### 交互式发布
```bash
python3 scripts/github_publisher.py
```

### 查看帮助
```bash
python3 scripts/github_publisher.py --help
```

### 测试连接
```bash
# 在Python中测试
python3 -c "
from scripts.github_publisher import GitHubPublisher
publisher = GitHubPublisher(token='YOUR_TOKEN')
print(f'用户: {publisher.username}')
"
```

## 配置环境变量（可选）

如果不想每次都输入Token，可以设置环境变量：

```bash
# 临时设置（当前会话）
export GITHUB_TOKEN="your_token_here"
export GITHUB_USERNAME="your_username"

# 永久设置（添加到 ~/.bashrc）
echo 'export GITHUB_TOKEN="your_token_here"' >> ~/.bashrc
echo 'export GITHUB_USERNAME="your_username"' >> ~/.bashrc
source ~/.bashrc
```

## 发布选项

### 选项1：完全自动发布
```bash
# 设置环境变量后，直接发布
export GITHUB_TOKEN="xxx"
export GITHUB_USERNAME="yyy"
python3 scripts/github_publisher.py
```

### 选项2：使用Python脚本
```python
from scripts.github_publisher import GitHubPublisher, publish_to_github

# 一行代码完成发布
publish_to_github(
    token="your_token",
    username="your_username",
    repo_name="metabolomics-platform"
)
```

### 选项3：逐步控制
```python
publisher = GitHubPublisher(token="your_token", username="your_username")

# 1. 只创建仓库
repo = publisher.create_repository("my-project", "描述", private=False)

# 2. 只推送代码
publisher.add_remote_and_push("my-project")

# 3. 只创建Release
publisher.create_release(
    "my-project",
    tag_name="v1.0.0",
    release_name="v1.0.0",
    release_notes="第一个版本"
)
```

## 验证发布

发布成功后，检查以下内容：

1. **仓库页面**
   ```
   https://github.com/YOUR_USERNAME/metabolomics-platform
   ```

2. **文件列表**
   - README.md
   - backend/
   - canvas/
   - scripts/

3. **Release**
   - 检查Releases标签页
   - 确认v1.0.0已创建

4. **克隆测试**
   ```bash
   git clone https://github.com/YOUR_USERNAME/metabolomics-platform.git
   cd metabolomics-platform
   ls -la
   ```

## 常见问题速查

| 问题 | 解决方法 |
|------|----------|
| 401错误 | Token无效或过期，重新生成 |
| 422错误 | 仓库已存在，删除后重试 |
| 推送失败 | 检查网络和Token权限 |
| 找不到用户 | 检查用户名是否正确 |

## 下一步

发布成功后：

1. ✅ 访问仓库并设置描述
2. ✅ 添加Topics标签
3. ✅ 添加License（建议MIT）
4. ✅ 创建Issues模板
5. ✅ 分享给团队

## 需要帮助？

- 📖 详细文档：`OPENCLAW_GITHUB_PUBLISHING.md`
- 📋 发布指南：`GITHUB_PUBLISHING_GUIDE.md`
- 🤖 OpenClaw文档：https://docs.openclaw.ai/

## 开始发布

现在就运行命令开始发布吧！

```bash
cd /workspace/projects
python3 scripts/github_publisher.py
```

祝你发布顺利！🎉
