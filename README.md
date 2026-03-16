# 代谢组学数据处理平台 (Metabolomics Data Processing Platform)

一个基于R包和FastAPI的代谢组学数据处理平台，支持多种质谱数据格式（WIFF2、mzML、mzXML、CSV等），提供完整的数据预处理、统计分析、差异代谢物挖掘和通路注释功能。

## 功能特性

### 核心功能
- ✅ **多格式数据支持**：WIFF2、mzML、mzXML、netCDF、RAW、CSV
- ✅ **数据预处理**：缺失值处理、数据变换、归一化
- ✅ **PCA分析**：主成分分析和可视化
- ✅ **差异分析**：t检验、fold change计算、显著性检验
- ✅ **通路注释**：代谢物通路注释和富集分析
- ✅ **可视化**：PCA得分图、火山图
- ✅ **报告生成**：自动化分析报告

### 技术特点
- 高精度差异代谢物挖掘（F1分数：96.77%）
- 前后端分离架构
- RESTful API接口
- 交互式Web界面
- 支持批量分析

## 快速开始

### 前置要求

- Python 3.8+
- R 4.0+
- FastAPI
- R包：ggplot2, scales, jsonlite, optparse

### 安装

1. 克隆仓库
```bash
git clone https://github.com/your-username/metabolomics-platform.git
cd metabolomics-platform
```

2. 安装Python依赖
```bash
pip install -r requirements.txt
```

3. 安装R包
```r
install.packages(c("ggplot2", "scales", "jsonlite", "optparse"))
```

### 启动服务

```bash
# 启动后端API服务（端口5001）
cd backend
python3 metabolomics_api.py
```

服务启动后，访问：
- 前端界面：http://localhost:5001/static/metabolomics.html
- API文档：http://localhost:5001/docs
- 健康检查：http://localhost:5001/api/health

## 使用指南

### 1. 上传数据

通过Web界面或API上传您的代谢组学数据文件：

```bash
curl -X POST http://localhost:5001/api/upload \
  -F "file=@your_data.csv"
```

### 2. 运行分析

```bash
curl -X POST http://localhost:5001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "fileName": "your_data.csv",
    "params": {
      "pca": true,
      "diff": true,
      "pvalue": 0.05,
      "fc": 1.5,
      "missingValue": "mean",
      "normalization": "none",
      "filterThreshold": 0.3,
      "transform": "none"
    }
  }'
```

### 3. 查看结果

分析完成后，您将获得：
- PCA分析结果（得分图、解释方差）
- 差异代谢物列表（含log2FC、p-value、trend）
- 火山图数据
- 通路富集分析结果
- 完整分析报告

## 数据格式

### CSV格式要求

CSV文件应包含：
- 第一列：代谢物名称
- 后续列：样本数据
- 第一行：列名（样本名称）

示例：
```
Metabolite,Control_1,Control_2,Treatment_1,Treatment_2
Glucose,4523.5,4568.9,4877.2,3679.1
Lactate,1234.5,1456.7,2890.3,2456.8
...
```

### WIFF2格式支持

WIFF2格式需要使用ProteoWizard的msconvert工具进行转换：

1. 安装ProteoWizard
2. 使用msconvert将WIFF2转换为mzML格式
3. 上传转换后的文件

详细说明请参考 [WIFF2集成指南](WIFF2_INTEGRATION_GUIDE.md)

## API文档

### 主要接口

#### 健康检查
```http
GET /api/health
```

#### 文件上传
```http
POST /api/upload
Content-Type: multipart/form-data

参数：
- file: 数据文件
```

#### 数据分析
```http
POST /api/analyze
Content-Type: application/json

{
  "fileName": "data.csv",
  "params": {
    "pca": true,
    "diff": true,
    "pvalue": 0.05,
    "fc": 1.5,
    "missingValue": "mean",
    "normalization": "median",
    "filterThreshold": 0.3,
    "transform": "log"
  }
}
```

#### 文件格式检测
```http
GET /api/formats
```

#### 格式转换
```http
POST /api/convert
Content-Type: application/json

{
  "fileName": "data.wiff2",
  "targetFormat": "mzml"
}
```

## 项目结构

```
metabolomics-platform/
├── backend/                    # 后端代码
│   ├── metabolomics_api.py    # FastAPI主服务
│   ├── metabolomics_r.R       # R分析脚本
│   ├── msconvert_handler.py   # MSConvert处理器
│   ├── pathway_annotation.py  # 通路注释模块
│   ├── generate_full_report.py # 报告生成器
│   └── create_benchmark_data.py # 测试数据生成
├── canvas/                     # 前端界面
│   └── metabolomics.html      # 主界面
├── scripts/                    # 辅助脚本
│   ├── restart.sh             # 重启服务
│   └── stop.sh                # 停止服务
├── docs/                       # 文档
│   ├── WIFF2_INTEGRATION_GUIDE.md
│   ├── VALIDATION_SUMMARY.md
│   └── README_METABOLOMICS.md
├── openclaw.json              # OpenClaw配置
├── .gitignore                 # Git忽略文件
└── README.md                  # 本文件
```

## 验证报告

平台已完成全面验证，验证结果：

- **准确率**: 100%
- **召回率**: 93.75%
- **F1分数**: 96.77%
- **检测率**: 15/16差异代谢物

详细验证报告请参考 [VALIDATION_SUMMARY.md](VALIDATION_SUMMARY.md)

## 示例数据

项目包含基于真实研究的模拟基准数据集：

- 代谢物数：38个
- 样本数：20个（10对照 + 10处理）
- 差异代谢物：16个
- 涉及通路：14条

测试数据生成脚本：
```bash
python3 backend/create_benchmark_data.py
```

## 性能指标

- 分析速度：< 10秒（38代谢物，20样本）
- 支持样本数：100+
- 支持代谢物数：1000+
- 内存占用：< 2GB

## 依赖项

### Python依赖
- fastapi>=0.68.0
- uvicorn>=0.15.0
- pandas>=1.3.0
- numpy>=1.21.0
- pyteomics>=4.5
- pymzml>=2.5

### R依赖
- ggplot2>=3.3.0
- scales>=1.1.0
- jsonlite>=1.7.0
- optparse>=1.6.6

## 配置

### 服务端口

- 代谢组学API服务：5001
- OpenClaw Gateway：5000

### 环境变量

创建 `.env` 文件：
```
UPLOAD_DIR=/tmp/metabolomics/uploads
RESULTS_DIR=/tmp/metabolomics/results
LOG_LEVEL=INFO
```

## 故障排查

### 服务无法启动

1. 检查端口占用：`lsof -i :5001`
2. 查看日志：`tail -f /tmp/metabolomics_api.log`
3. 检查依赖：`pip list | grep fastapi`

### 分析失败

1. 检查数据格式是否正确
2. 确认R包已安装：`Rscript -e "library(ggplot2)"`
3. 查看R脚本输出日志

### WIFF2转换问题

参考 [WIFF2集成指南](WIFF2_INTEGRATION_GUIDE.md) 获取详细说明。

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

- 项目主页：https://github.com/your-username/metabolomics-platform
- 问题反馈：提交Issue

## 更新日志

### v1.0.0 (2026-03-16)
- ✅ 初始版本发布
- ✅ 支持多种数据格式
- ✅ 实现PCA和差异分析
- ✅ 添加通路注释功能
- ✅ 完成平台验证

## 致谢

感谢以下开源项目：
- FastAPI
- R Project for Statistical Computing
- ProteoWizard
- Chart.js

---

**注意**：本平台基于OpenClaw框架开发，可集成飞书等消息渠道进行远程数据分析。
