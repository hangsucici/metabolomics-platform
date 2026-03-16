#!/usr/bin/env python3
"""
创建基于真实研究的模拟代谢组学数据集
模拟包含对照组和处理组的差异代谢物分析
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json

def create_benchmark_dataset():
    """创建模拟的真实代谢组学数据集"""
    
    np.random.seed(42)
    
    # 定义代谢物及其通路信息
    metabolites = {
        # 糖酵解通路
        'Glucose': {'pathway': 'Glycolysis', 'hmdb': 'HMDB0000122'},
        'Glucose-6-phosphate': {'pathway': 'Glycolysis', 'hmdb': 'HMDB0000128'},
        'Fructose-6-phosphate': {'pathway': 'Glycolysis', 'hmdb': 'HMDB0000142'},
        'Pyruvate': {'pathway': 'Glycolysis', 'hmdb': 'HMDB0000243'},
        'Lactate': {'pathway': 'Glycolysis', 'hmdb': 'HMDB0000190'},
        
        # TCA循环
        'Citrate': {'pathway': 'TCA cycle', 'hmdb': 'HMDB0000094'},
        'Alpha-ketoglutarate': {'pathway': 'TCA cycle', 'hmdb': 'HMDB0000208'},
        'Succinate': {'pathway': 'TCA cycle', 'hmdb': 'HMDB0000254'},
        'Fumarate': {'pathway': 'TCA cycle', 'hmdb': 'HMDB0000136'},
        'Malate': {'pathway': 'TCA cycle', 'hmdb': 'HMDB0000156'},
        
        # 氨基酸代谢
        'Alanine': {'pathway': 'Alanine metabolism', 'hmdb': 'HMDB0000161'},
        'Glutamate': {'pathway': 'Glutamate metabolism', 'hmdb': 'HMDB0000148'},
        'Glutamine': {'pathway': 'Glutamine metabolism', 'hmdb': 'HMDB0000641'},
        'Aspartate': {'pathway': 'Aspartate metabolism', 'hmdb': 'HMDB0000191'},
        'Asparagine': {'pathway': 'Asparagine metabolism', 'hmdb': 'HMDB0000167'},
        'Glycine': {'pathway': 'Glycine metabolism', 'hmdb': 'HMDB0000123'},
        'Serine': {'pathway': 'Serine metabolism', 'hmdb': 'HMDB0000187'},
        'Threonine': {'pathway': 'Threonine metabolism', 'hmdb': 'HMDB0000168'},
        'Valine': {'pathway': 'Valine metabolism', 'hmdb': 'HMDB0000883'},
        'Leucine': {'pathway': 'Leucine metabolism', 'hmdb': 'HMDB0000687'},
        'Isoleucine': {'pathway': 'Isoleucine metabolism', 'hmdb': 'HMDB0000172'},
        'Phenylalanine': {'pathway': 'Phenylalanine metabolism', 'hmdb': 'HMDB0000159'},
        'Tyrosine': {'pathway': 'Tyrosine metabolism', 'hmdb': 'HMDB0000158'},
        'Tryptophan': {'pathway': 'Tryptophan metabolism', 'hmdb': 'HMDB0000927'},
        
        # 脂质代谢
        'Acetate': {'pathway': 'Acetate metabolism', 'hmdb': 'HMDB0000042'},
        'Acetoacetate': {'pathway': 'Ketone body metabolism', 'hmdb': 'HMDB0000060'},
        '3-Hydroxybutyrate': {'pathway': 'Ketone body metabolism', 'hmdb': 'HMDB0000384'},
        'Palmitate': {'pathway': 'Fatty acid metabolism', 'hmdb': 'HMDB0000220'},
        'Oleate': {'pathway': 'Fatty acid metabolism', 'hmdb': 'HMDB0000207'},
        
        # 核苷酸代谢
        'Adenosine': {'pathway': 'Purine metabolism', 'hmdb': 'HMDB0000506'},
        'Inosine': {'pathway': 'Purine metabolism', 'hmdb': 'HMDB0000163'},
        'Uridine': {'pathway': 'Pyrimidine metabolism', 'hmdb': 'HMDB0000296'},
        
        # 其他代谢物
        'Creatine': {'pathway': 'Creatine metabolism', 'hmdb': 'HMDB0000064'},
        'Choline': {'pathway': 'Choline metabolism', 'hmdb': 'HMDB0000097'},
        'Betaine': {'pathway': 'Methionine metabolism', 'hmdb': 'HMDB0000049'},
        'Myo-inositol': {'pathway': 'Inositol metabolism', 'hmdb': 'HMDB0000121'},
        'Taurine': {'pathway': 'Taurine metabolism', 'hmdb': 'HMDB0000251'},
        'Carnitine': {'pathway': 'Fatty acid oxidation', 'hmdb': 'HMDB0000186'},
    }
    
    # 定义差异代谢物（这些在处理组会有显著变化）
    # fold_change > 1.5 或 < 0.67
    differential_metabolites = {
        'Lactate': 2.3,      # 上调
        'Glutamate': 1.8,    # 上调
        'Alanine': 1.6,      # 上调
        'Succinate': 2.1,    # 上调
        'Fumarate': 1.9,     # 上调
        'Acetoacetate': 2.5, # 上调
        '3-Hydroxybutyrate': 3.0, # 上调
        'Creatine': 0.5,     # 下调
        'Choline': 0.4,      # 下调
        'Betaine': 0.45,     # 下调
        'Glutamine': 0.6,    # 下调
        'Asparagine': 0.55,  # 下调
        'Glycine': 0.7,      # 下调
        'Myo-inositol': 0.65, # 下调
        'Taurine': 0.5,      # 下调
        'Carnitine': 0.6,     # 下调
    }
    
    # 创建样本信息
    n_control = 10
    n_treatment = 10
    samples = []
    
    # 对照组样本
    for i in range(1, n_control + 1):
        samples.append(f'Control_{i}')
    
    # 处理组样本
    for i in range(1, n_treatment + 1):
        samples.append(f'Treatment_{i}')
    
    # 生成数据矩阵
    data = {}
    
    for metabolite, info in metabolites.items():
        # 基础浓度（基于真实浓度范围）
        base_concentration = np.random.uniform(100, 10000)
        
        # 对照组数据（添加变异）
        control_data = []
        for i in range(n_control):
            cv = np.random.uniform(0.1, 0.3)  # 10-30% 变异系数
            noise = np.random.normal(0, cv * base_concentration)
            value = base_concentration + noise
            control_data.append(max(value, 0.1))  # 确保正值
        
        # 处理组数据
        treatment_data = []
        fc = differential_metabolites.get(metabolite, 1.0)  # 获取fold change
        
        for i in range(n_treatment):
            # 应用fold change
            adjusted_concentration = base_concentration * fc
            
            # 添加变异（处理组变异可能更大）
            cv = np.random.uniform(0.1, 0.35)
            noise = np.random.normal(0, cv * adjusted_concentration)
            value = adjusted_concentration + noise
            treatment_data.append(max(value, 0.1))
        
        # 合并数据
        data[metabolite] = control_data + treatment_data
    
    # 创建DataFrame
    df = pd.DataFrame(data, index=samples)
    df.index.name = 'Sample'
    df = df.T  # 转置，行为代谢物，列为样本
    
    # 添加分组信息
    groups = ['Control'] * n_control + ['Treatment'] * n_treatment
    
    # 保存数据
    output_dir = Path('/tmp/metabolomics/uploads')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存主数据文件
    df.to_csv(output_dir / 'benchmark_dataset.csv')
    
    # 创建样本信息文件
    sample_info = pd.DataFrame({
        'Sample': samples,
        'Group': groups
    })
    sample_info.to_csv(output_dir / 'sample_info.csv', index=False)
    
    # 创建代谢物信息文件
    metabolite_info = pd.DataFrame({
        'Metabolite': list(metabolites.keys()),
        'Pathway': [info['pathway'] for info in metabolites.values()],
        'HMDB_ID': [info['hmdb'] for info in metabolites.values()],
        'Is_Differential': [metabolite in differential_metabolites for metabolite in metabolites.keys()],
        'Expected_FC': [differential_metabolites.get(metabolite, 1.0) for metabolite in metabolites.keys()]
    })
    metabolite_info.to_csv(output_dir / 'metabolite_info.csv', index=False)
    
    # 保存ground truth（真实答案）
    ground_truth = {
        'differential_metabolites': list(differential_metabolites.keys()),
        'expected_fold_changes': differential_metabolites,
        'n_control': n_control,
        'n_treatment': n_treatment,
        'total_metabolites': len(metabolites),
        'n_differential': len(differential_metabolites),
        'pathways_affected': list(set([info['pathway'] for metabolite in differential_metabolites.keys() 
                                       for info in [metabolites[metabolite]] if metabolite in differential_metabolites]))
    }
    
    with open(output_dir / 'ground_truth.json', 'w') as f:
        json.dump(ground_truth, f, indent=2)
    
    print("✅ 基准数据集创建完成！")
    print(f"\n数据集信息：")
    print(f"  - 总代谢物数: {len(metabolites)}")
    print(f"  - 对照组样本数: {n_control}")
    print(f"  - 处理组样本数: {n_treatment}")
    print(f"  - 差异代谢物数: {len(differential_metabolites)}")
    print(f"  - 涉及通路数: {len(ground_truth['pathways_affected'])}")
    print(f"\n受影响的通路：")
    for pathway in ground_truth['pathways_affected']:
        affected_mets = [m for m in differential_metabolites.keys() if metabolites[m]['pathway'] == pathway]
        print(f"  - {pathway}: {', '.join(affected_mets)}")
    
    print(f"\n文件位置：")
    print(f"  - 数据: {output_dir / 'benchmark_dataset.csv'}")
    print(f"  - 样本信息: {output_dir / 'sample_info.csv'}")
    print(f"  - 代谢物信息: {output_dir / 'metabolite_info.csv'}")
    print(f"  - 标准答案: {output_dir / 'ground_truth.json'}")
    
    return ground_truth

if __name__ == "__main__":
    ground_truth = create_benchmark_dataset()
