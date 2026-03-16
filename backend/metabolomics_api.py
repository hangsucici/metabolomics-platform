#!/usr/bin/env python3
"""
代谢组学数据处理平台 - 后端API服务
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict, Any
import subprocess
import json
import os
import pandas as pd
import numpy as np
from pathlib import Path
import shutil

# 导入MSConvert处理器
from msconvert_handler import MSConvertHandler

app = FastAPI(title="代谢组学数据处理平台", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据存储目录
UPLOAD_DIR = Path("/tmp/metabolomics/uploads")
RESULTS_DIR = Path("/tmp/metabolomics/results")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 挂载静态文件（前端）
app.mount("/static", StaticFiles(directory="canvas"), name="static")

# 初始化MSConvert处理器
ms_handler = MSConvertHandler()


class PreprocessParams(BaseModel):
    missingValue: str
    normalization: str
    filterThreshold: float
    transform: str


class AnalysisParams(BaseModel):
    pca: bool
    plsda: bool
    diff: bool
    pvalue: float
    fc: float


class ProcessRequest(BaseModel):
    params: Any
    fileName: str


@app.get("/")
async def root():
    """根路径重定向到前端页面"""
    return {"message": "代谢组学数据处理平台 API", "frontend": "/static/metabolomics.html"}


@app.post("/api/preprocess")
async def preprocess_data(request: ProcessRequest):
    """数据预处理"""
    try:
        params = request.params
        file_path = UPLOAD_DIR / request.fileName
        
        if not file_path.exists():
            return {"success": False, "error": "文件不存在，请先上传数据"}
        
        # 检查文件格式，必要时进行转换
        file_format = ms_handler.detect_file_format(str(file_path))
        
        if file_format != 'csv':
            # 如果不是CSV格式，尝试转换为CSV
            conversion_result = ms_handler.convert_file(str(file_path), target_format='csv')
            
            if conversion_result['success']:
                # 使用转换后的CSV文件
                converted_file = conversion_result['output_file']
                file_path = Path(converted_file)
            elif conversion_result.get('requires_msconvert'):
                # 如果需要msconvert但不可用，返回错误信息
                return {
                    "success": False,
                    "error": "WIFF2格式需要msconvert工具进行转换",
                    "conversion_guide": conversion_result.get('conversion_guide'),
                    "download_links": conversion_result.get('download_links')
                }
            else:
                return {"success": False, "error": f"无法转换文件格式: {conversion_result.get('error')}"}
        
        # 调用R脚本进行预处理
        r_script = Path(__file__).parent / "metabolomics_r.R"
        cmd = [
            "Rscript", str(r_script),
            "--action", "preprocess",
            "--input", str(file_path),
            "--params", json.dumps(params),
            "--output", str(RESULTS_DIR)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            return {"success": False, "error": result.stderr}
        
        # 提取JSON输出（R可能输出警告信息）
        output_lines = result.stdout.strip().split('\n')
        json_line = None
        for line in reversed(output_lines):
            if line.startswith('{'):
                json_line = line
                break
        
        if not json_line:
            return {"success": False, "error": "No JSON output from R script"}
        
        output = json.loads(json_line)
        return {"success": True, **output}
        
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "处理超时"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/analyze")
async def analyze_data(request: ProcessRequest):
    """统计分析"""
    try:
        params = request.params
        file_path = UPLOAD_DIR / request.fileName
        
        if not file_path.exists():
            return {"success": False, "error": "文件不存在，请先上传数据"}
        
        # 检查文件格式，必要时进行转换
        file_format = ms_handler.detect_file_format(str(file_path))
        
        if file_format != 'csv':
            # 如果不是CSV格式，尝试转换为CSV
            conversion_result = ms_handler.convert_file(str(file_path), target_format='csv')
            
            if conversion_result['success']:
                # 使用转换后的CSV文件
                converted_file = conversion_result['output_file']
                file_path = Path(converted_file)
            elif conversion_result.get('requires_msconvert'):
                # 如果需要msconvert但不可用，返回错误信息
                return {
                    "success": False,
                    "error": "WIFF2格式需要msconvert工具进行转换",
                    "conversion_guide": conversion_result.get('conversion_guide'),
                    "download_links": conversion_result.get('download_links')
                }
            else:
                return {"success": False, "error": f"无法转换文件格式: {conversion_result.get('error')}"}
        
        # 调用R脚本进行统计分析
        r_script = Path(__file__).parent / "metabolomics_r.R"
        cmd = [
            "Rscript", str(r_script),
            "--action", "analyze",
            "--input", str(file_path),
            "--params", json.dumps(params),
            "--output", str(RESULTS_DIR)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode != 0:
            print("R script error:", result.stderr)
            return {"success": False, "error": result.stderr}
        
        # 提取JSON输出（R可能输出警告信息）
        output_lines = result.stdout.strip().split('\n')
        json_line = None
        for line in reversed(output_lines):
            if line.startswith('{'):
                json_line = line
                break
        
        if not json_line:
            print("No JSON found in output:", result.stdout)
            return {"success": False, "error": "No JSON output from R script"}
        
        output = json.loads(json_line)
        return {"success": True, **output}
        
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "处理超时"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """文件上传接口"""
    try:
        # 保存上传的文件
        file_path = UPLOAD_DIR / file.filename
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # 获取文件信息
        file_info = ms_handler.get_file_info(str(file_path))
        
        # 检测文件格式
        file_format = ms_handler.detect_file_format(str(file_path))
        
        return {
            "success": True,
            "filename": file.filename,
            "file_path": str(file_path),
            "file_size": file_info['size'],
            "file_format": file_format,
            "message": f"文件上传成功，检测到格式: {file_format}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/convert")
async def convert_file(request: ProcessRequest):
    """文件格式转换接口"""
    try:
        file_path = UPLOAD_DIR / request.fileName
        
        if not file_path.exists():
            return {"success": False, "error": "文件不存在"}
        
        # 执行格式转换
        result = ms_handler.convert_file(str(file_path), target_format='csv')
        
        return result
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.get("/api/formats")
async def get_supported_formats():
    """获取支持的文件格式"""
    return {
        "supported_formats": ms_handler.supported_formats,
        "description": {
            "wiff2": "Sciex WIFF2格式（需要msconvert工具）",
            "mzml": "开放质谱数据格式",
            "mzxml": "XML格式的质谱数据",
            "netcdf": "网络通用数据格式",
            "raw": "原始质谱数据",
            "csv": "逗号分隔值表格"
        }
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "metabolomics-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)
