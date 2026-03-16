# 🔧 解决403权限错误指南

## 问题说明

当你遇到以下错误时：
```
❌ 创建仓库失败: {"message":"Resource not accessible by personal access token"}
```

这表示你的GitHub Token没有足够的权限来创建仓库。

## 解决方案

### 方案1：重新生成Token（推荐）⭐

1. **访问Token设置**
   ```
   https://github.com/settings/tokens
   ```

2. **生成新Token**
   - 点击 "Generate new token (classic)"
   - 设置名称：`OpenClaw-Publisher-v2`
   - 设置过期时间：`90 days`（推荐）

3. **配置权限（重要！）**
   必须勾选以下权限：
   ```
   ✅ repo (full control of private repositories)
      ├─ repo:status
      ├─ repo_deployment
      ├─ public_repo
      └─ repo:invite
   ✅ workflow (GitHub Actions)
   ```

4. **生成并复制Token**
   - 点击生成按钮
   - **立即复制**（只显示一次！）
   - 保存到安全位置

5. **重新发布**
   ```bash
   cd /workspace/projects
   python3 scripts/github_publisher.py
   ```

### 方案2：使用诊断工具

运行诊断工具检查Token状态：

```bash
python3 scripts/diagnose_github_token.py
```

诊断工具会：
- ✅ 检查Token有效性
- ✅ 检查Token权限
- ✅ 检查账户状态
- ✅ 提供详细解决方案

### 方案3：手动创建仓库 + 推送

如果Token无法创建仓库，可以手动创建：

#### 步骤1：在GitHub创建仓库

1. 访问：https://github.com/new
2. 填写信息：
   - Repository name: `metabolomics-platform`
   - Description: `代谢组学数据处理平台`
   - Public 或 Private: 根据需要选择
   - **不要**初始化README（我们已有代码）
3. 点击 "Create repository"

#### 步骤2：推送代码

```bash
cd /workspace/projects

# 替换YOUR_USERNAME为你的GitHub用户名
git remote add origin https://github.com/YOUR_USERNAME/metabolomics-platform.git

# 推送代码
git push -u origin master
```

#### 步骤3：创建Release（可选）

在GitHub仓库页面：
1. 点击 "Releases" 标签
2. 点击 "Create a new release"
3. 标签：`v1.0.0`
4. 标题：`v1.0.0 - 初始版本`
5. 复制Release Notes内容
6. 点击 "Publish release"

### 方案4：使用更新后的发布脚本

更新后的脚本支持跳过仓库创建：

```bash
python3 scripts/github_publisher.py

# 当提示时：
# 1. 输入新的Token
# 2. 输入用户名
# 3. 输入仓库名称
# 4. 选择 y 跳过创建（如果已手动创建）
```

## 常见权限问题

### 问题1：Token只有public_repo权限

**错误**：`Resource not accessible by personal access token`

**原因**：只有public_repo权限，没有repo权限

**解决**：
1. 删除旧Token
2. 重新生成并勾选 `repo (full control)`

### 问题2：Token已过期

**错误**：`Bad credentials`

**原因**：Token过期

**解决**：
1. 访问Token设置
2. 重新生成Token

### 问题3：账户限制

**错误**：`Repository creation disabled`

**原因**：账户有创建限制

**解决**：
1. 检查邮箱是否验证
2. 检查是否有未支付费用
3. 联系GitHub支持

## 验证Token权限

在Python中测试：

```python
import requests

token = "your_token_here"
headers = {"Authorization": f"token {token}"}

# 测试用户信息
response = requests.get("https://api.github.com/user", headers=headers)
print(response.json())

# 测试创建仓库权限
test_data = {
    "name": "test-token-check",
    "description": "权限测试",
    "private": False
}
response = requests.post(
    "https://api.github.com/user/repos",
    json=test_data,
    headers=headers
)

if response.status_code == 201:
    print("✅ Token有创建仓库权限")
    # 删除测试仓库
    # ...
elif response.status_code == 403:
    print("❌ Token没有创建仓库权限")
else:
    print(f"⚠️  其他错误: {response.status_code}")
```

## 快速检查清单

在发布前，确保：

- [ ] Token已生成并复制
- [ ] Token有`repo`权限（不是只有`public_repo`）
- [ ] Token未过期
- [ ] 账户邮箱已验证
- [ ] 网络连接正常
- [ ] 仓库名称可用（未与现有仓库冲突）

## 推荐的Token配置

```
Token名称: OpenClaw-Publisher
过期时间: 90 days
权限:
  ✓ repo (full control)
  ✓ workflow (可选)
```

## 需要更多帮助？

1. 运行诊断工具：`python3 scripts/diagnose_github_token.py`
2. 查看完整文档：`OPENCLAW_GITHUB_PUBLISHING.md`
3. 查看GitHub文档：https://docs.github.com/en/rest

## 下一步

解决权限问题后：

```bash
cd /workspace/projects
python3 scripts/github_publisher.py
```

按照提示操作即可完成发布！

---

**提示**：妥善保管你的Token，不要分享给他人。定期更新Token以保持安全。
