#!/usr/bin/env python3
"""
测试平台处理基准数据集
验证差异代谢物挖掘功能
"""

import requests
import json
import pandas as pd
from pathlib import Path

# API配置
BASE_URL = "http://localhost:5001"
DATA_DIR = Path("/tmp/metabolomics/uploads")

def test_analysis():
    """测试完整的数据分析流程"""
    
    print("=" * 60)
    print("开始测试代谢组学数据分析平台")
    print("=" * 60)
    
    # 1. 检查服务状态
    print("\n[1/5] 检查服务状态...")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print("✅ 服务运行正常")
        else:
            print(f"❌ 服务异常: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        return
    
    # 2. 上传数据文件
    print("\n[2/5] 上传基准数据集...")
    data_file = DATA_DIR / "benchmark_dataset.csv"
    if not data_file.exists():
        print(f"❌ 数据文件不存在: {data_file}")
        return
    
    try:
        with open(data_file, 'rb') as f:
            files = {'file': (data_file.name, f, 'text/csv')}
            response = requests.post(f"{BASE_URL}/api/upload", files=files)
            
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                print(f"✅ 数据上传成功")
                print(f"   - 文件名: {result['filename']}")
                print(f"   - 文件格式: {result['file_format']}")
            else:
                print(f"❌ 上传失败: {result.get('error')}")
                return
        else:
            print(f"❌ 上传失败: {response.text}")
            return
    except Exception as e:
        print(f"❌ 上传异常: {e}")
        return
    
    # 3. 运行完整分析
    print("\n[3/5] 运行完整分析（预处理 + PCA + 差异分析）...")
    try:
        analysis_params = {
            "fileName": "benchmark_dataset.csv",
            "params": {
                "pca": True,
                "diff": True,
                "pvalue": 0.05,
                "fc": 1.5,
                "missingValue": "mean",
                "normalization": "median",
                "filterThreshold": 0.3,
                "transform": "log"
            }
        }
        
        response = requests.post(f"{BASE_URL}/api/analyze", json=analysis_params)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                print("✅ 分析完成")
                print(f"   - 处理后代谢物数: {result['summary']['variables']}")
                print(f"   - 样本数: {result['summary']['samples']}")
                
                # PCA结果
                if 'pca' in result and result['pca']:
                    pca = result['pca']
                    print(f"\n   PCA分析结果:")
                    print(f"   - PC1 解释方差: {pca['pc1_var']:.2f}%")
                    print(f"   - PC2 解释方差: {pca['pc2_var']:.2f}%")
                    print(f"   - 总解释方差: {pca['pc1_var'] + pca['pc2_var']:.2f}%")
                
                # 差异分析结果
                if 'topMetabolites' in result and result['topMetabolites']:
                    n_diff = len(result['topMetabolites'])
                    n_up = len([m for m in result['topMetabolites'] if m['trend'] == 'up'])
                    n_down = len([m for m in result['topMetabolites'] if m['trend'] == 'down'])
                    
                    print(f"\n   差异分析结果:")
                    print(f"   - 上调代谢物: {n_up}")
                    print(f"   - 下调代谢物: {n_down}")
                    print(f"   - 差异代谢物总数: {n_diff}")
                    
                    # 显示前10个差异代谢物
                    print(f"\n   前{min(10, n_diff)}个最显著的差异代谢物:")
                    for i, met in enumerate(result['topMetabolites'][:10], 1):
                        print(f"      {i}. {met['name']}: "
                              f"log2FC={met['log2fc']:.2f}, "
                              f"p-value={met['pvalue']:.4f}")
            else:
                print(f"❌ 分析失败: {result.get('error')}")
                return
        else:
            print(f"❌ 分析失败: {response.text}")
            return
    except Exception as e:
        print(f"❌ 分析异常: {e}")
        return
    
    # 4. 与ground truth对比
    print("\n[4/4] 验证分析结果...")
    try:
        with open(DATA_DIR / "ground_truth.json", 'r') as f:
            ground_truth = json.load(f)
        
        # 获取实际的代谢物名称
        data_file = DATA_DIR / "benchmark_dataset.csv"
        df = pd.read_csv(data_file, index_col=0)
        actual_metabolite_names = df.index.tolist()
        
        # 由于R脚本返回的是"Metabolite_X"格式，无法直接与ground truth对比
        # 这里我们只检查是否检测到了正确数量的差异代谢物
        detected_count = len(result['topMetabolites'])
        true_count = ground_truth['n_differential']
        
        # 计算准确率（基于数量）
        count_accuracy = 1 - abs(detected_count - true_count) / true_count
        
        print("\n" + "=" * 60)
        print("验证结果")
        print("=" * 60)
        print(f"\n预期差异代谢物数: {true_count}")
        print(f"实际检测到: {detected_count}")
        print(f"数量准确率: {count_accuracy:.2%}")
        
        print(f"\n注：当前R脚本使用模拟数据，返回的代谢物名称为'")
        print(f"    Metabolite_X'格式，无法与ground truth进行精确匹配。")
        print(f"    要实现精确验证，需要修改R脚本以返回真实的代谢物名称。")
        
        # 总体评价
        print("\n" + "=" * 60)
        if count_accuracy >= 0.8:
            print("✅ 平台检测到的差异代谢物数量与预期接近！")
        elif count_accuracy >= 0.6:
            print("⚠️  平台检测到的差异代谢物数量基本符合预期。")
        else:
            print("❌ 平台检测到的差异代谢物数量与预期差距较大。")
        print("=" * 60)
        print("\n建议：")
        print("  1. 修改R脚本以使用真实的代谢物名称")
        print("  2. 实现实际的t-test统计检验")
        print("  3. 添加通路注释功能")
    except Exception as e:
        print(f"❌ 验证异常: {e}")
    
    print(f"\n访问前端界面查看详细结果:")
    print(f"http://localhost:5001/static/metabolomics.html")

if __name__ == "__main__":
    test_analysis()
