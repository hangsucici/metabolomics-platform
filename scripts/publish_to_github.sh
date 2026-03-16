#!/bin/bash
# GitHub仓库创建和推送脚本

echo "================================"
echo "代谢组学平台 - GitHub发布助手"
echo "================================"
echo ""

# 检查是否已经配置了远程仓库
if git remote get-url origin &>/dev/null; then
    echo "⚠️  已存在远程仓库："
    git remote get-url origin
    echo ""
    read -p "是否要更换远程仓库？(y/n): " change_remote
    if [ "$change_remote" = "y" ] || [ "$change_remote" = "Y" ]; then
        read -p "请输入新的仓库URL: " new_url
        git remote set-url origin "$new_url"
        echo "✅ 远程仓库已更新"
    fi
else
    echo "请先在GitHub上创建一个新仓库："
    echo ""
    echo "步骤："
    echo "1. 访问 https://github.com/new"
    echo "2. 仓库名：metabolomics-platform"
    echo "3. 描述：代谢组学数据处理平台"
    echo "4. 选择 Public 或 Private"
    echo "5. 不要初始化README（我们已经有了）"
    echo "6. 点击 Create repository"
    echo ""
    read -p "按回车键继续..."
    echo ""

    read -p "请输入你的GitHub用户名: " username
    read -p "请输入仓库名称（默认：metabolomics-platform）: " repo_name
    repo_name=${repo_name:-metabolomics-platform}

    # 选择连接方式
    echo ""
    echo "选择连接方式："
    echo "1. HTTPS（推荐新手）"
    echo "2. SSH（需要配置SSH密钥）"
    read -p "请选择 (1/2): " connection_type

    if [ "$connection_type" = "2" ]; then
        remote_url="git@github.com:${username}/${repo_name}.git"
    else
        remote_url="https://github.com/${username}/${repo_name}.git"
    fi

    echo ""
    echo "添加远程仓库：$remote_url"
    git remote add origin "$remote_url"
    echo "✅ 远程仓库已添加"
fi

echo ""
echo "准备推送到GitHub..."
echo ""

# 检查当前分支
current_branch=$(git branch --show-current)
echo "当前分支：$current_branch"

# 推送代码
echo "正在推送代码..."
if git push -u origin "$current_branch"; then
    echo ""
    echo "✅ 推送成功！"
    echo ""
    echo "你的仓库地址："
    git remote get-url origin
    echo ""
    echo "🎉 恭喜！你的代谢组学平台已成功发布到GitHub！"
else
    echo ""
    echo "❌ 推送失败"
    echo ""
    echo "可能的原因："
    echo "1. 身份验证失败 - 请检查GitHub凭据"
    echo "2. 网络问题"
    echo "3. 远程仓库不存在或名称错误"
    echo ""
    echo "解决方法："
    echo ""
    echo "方法1：使用个人访问令牌"
    echo "1. 访问 https://github.com/settings/tokens"
    echo "2. 生成新的个人访问令牌"
    echo "3. 重新推送：git push -u origin master"
    echo ""
    echo "方法2：配置SSH"
    echo "1. 生成SSH密钥：ssh-keygen -t ed25519"
    echo "2. 添加到GitHub：cat ~/.ssh/id_ed25519.pub"
    echo "3. 更改远程URL：git remote set-url origin git@github.com:USER/REPO.git"
    echo "4. 重新推送：git push -u origin master"
    echo ""
    exit 1
fi

echo ""
echo "下一步操作："
echo "1. 访问你的GitHub仓库"
echo "2. 检查文件是否正确上传"
echo "3. 设置仓库描述和主题"
echo "4. 考虑添加License"
echo "5. 创建第一个Release"
