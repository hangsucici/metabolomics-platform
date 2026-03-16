# GitHub发布指南

## 方式一：使用GitHub CLI（推荐）

如果已安装GitHub CLI (`gh`)，使用以下命令：

```bash
# 1. 登录GitHub
gh auth login

# 2. 创建仓库
gh repo create metabolomics-platform --public --source=. --remote=origin --push

# 或创建私有仓库
gh repo create metabolomics-platform --private --source=. --remote=origin --push
```

## 方式二：手动创建仓库

### 步骤1：在GitHub上创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - Repository name: `metabolomics-platform`
   - Description: `代谢组学数据处理平台 - 基于R和FastAPI的完整数据分析解决方案`
   - Public/Private: 选择公开或私有
3. 勾选 "Initialize this repository with a README" （可选）
4. 点击 "Create repository"

### 步骤2：添加远程仓库并推送

```bash
# 添加远程仓库（替换 YOUR_USERNAME 为你的GitHub用户名）
git remote add origin https://github.com/YOUR_USERNAME/metabolomics-platform.git

# 或使用SSH（如果配置了SSH密钥）
git remote add origin git@github.com:YOUR_USERNAME/metabolomics-platform.git

# 推送到GitHub
git push -u origin master
```

## 验证

推送成功后，访问你的GitHub仓库页面：
```
https://github.com/YOUR_USERNAME/metabolomics-platform
```

你应该能看到所有提交的文件。

## 项目文件清单

已提交的核心文件：

### 后端代码
- `backend/metabolomics_api.py` - FastAPI主服务
- `backend/metabolomics_r.R` - R统计分析脚本
- `backend/msconvert_handler.py` - MSConvert处理器
- `backend/pathway_annotation.py` - 通路注释模块
- `backend/create_benchmark_data.py` - 测试数据生成
- `backend/generate_full_report.py` - 报告生成器

### 前端界面
- `canvas/metabolomics.html` - 主界面

### 脚本
- `scripts/restart.sh` - 服务重启脚本
- `scripts/stop.sh` - 服务停止脚本
- `.coze` - OpenClaw配置

### 文档
- `README.md` - 项目说明文档
- `README_METABOLOMICS.md` - 代谢组学平台使用指南
- `VALIDATION_SUMMARY.md` - 验证报告
- `WIFF2_INTEGRATION_GUIDE.md` - WIFF2集成指南

### 配置
- `.gitignore` - Git忽略规则

## 后续操作

### 1. 设置分支保护（可选）

如果你使用主分支进行开发，建议设置分支保护：

1. 进入仓库的 "Settings" → "Branches"
2. 点击 "Add rule"
3. 设置分支名称为 `master`
4. 勾选保护选项

### 2. 添加License（推荐）

1. 进入仓库页面
2. 点击 "Add file" → "Create new file"
3. 文件名为 `LICENSE`
4. 选择MIT License或其他合适的许可证

### 3. 设置GitHub Pages（可选）

如果需要部署文档页面：

1. 进入 "Settings" → "Pages"
2. 选择源分支为 `master`
3. 选择目录为 `/docs` 或 `/root`

### 4. 添加Issue模板（可选）

创建 `.github/ISSUE_TEMPLATE/bug_report.md` 和 `feature_request.md`

### 5. 添加PR模板（可选）

创建 `.github/pull_request_template.md`

## 常见问题

### 推送失败：身份验证错误

```bash
# 使用个人访问令牌
git remote set-url origin https://TOKEN@github.com/YOUR_USERNAME/metabolomics-platform.git

# 或配置SSH
git remote set-url origin git@github.com:YOUR_USERNAME/metabolomics-platform.git
```

### 推送失败：远程分支不存在

```bash
# 强制设置上游分支
git push -u origin master --force
```

### 推送成功但仓库为空

检查.gitignore是否意外忽略了所有文件：
```bash
git add -A
git status
```

## 项目徽章（Badges）

在README.md中添加以下徽章：

```markdown
![GitHub stars](https://img.shields.io/github/stars/YOUR_USERNAME/metabolomics-platform)
![GitHub forks](https://img.shields.io/github/forks/YOUR_USERNAME/metabolomics-platform)
![GitHub issues](https://img.shields.io/github/issues/YOUR_USERNAME/metabolomics-platform)
![License](https://img.shields.io/github/license/YOUR_USERNAME/metabolomics-platform)
```

## 发布版本

### 创建标签

```bash
# 创建标签
git tag -a v1.0.0 -m "Initial release"

# 推送标签
git push origin v1.0.0

# 推送所有标签
git push origin --tags
```

### 创建Release

1. 进入仓库的 "Releases" 页面
2. 点击 "Create a new release"
3. 选择标签 `v1.0.0`
4. 填写Release notes
5. 点击 "Publish release"

## 持续集成（可选）

### GitHub Actions

创建 `.github/workflows/ci.yml`：

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          python3 -m pytest
```

## 完成！

✅ 项目已成功发布到GitHub！

现在你可以：
- 分享仓库链接给其他人
- 接收Issue和Pull Request
- 进行协作开发
- 发布新版本

仓库地址：
```
https://github.com/YOUR_USERNAME/metabolomics-platform
```
