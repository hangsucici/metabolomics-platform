#!/usr/bin/env python3
"""
验证R脚本的真实差异代谢物检测结果
"""

import json
import pandas as pd

# 读取ground truth
with open('/tmp/metabolomics/uploads/ground_truth.json', 'r') as f:
    ground_truth = json.load(f)

# 运行R脚本
import subprocess
result = subprocess.run([
    'Rscript', 'backend/metabolomics_r_real.R',
    '--action', 'analyze',
    '--input', '/tmp/metabolomics/uploads/benchmark_dataset.csv',
    '--params', json.dumps({
        'pca': True,
        'diff': True,
        'pvalue': 0.05,
        'fc': 1.5,
        'missingValue': 'mean',
        'normalization': 'none',
        'filterThreshold': 0.3,
        'transform': 'none'
    }),
    '--output', '/tmp/metabolomics/results'
], capture_output=True, text=True)

# 解析结果
output_lines = result.stdout.strip().split('\n')
json_line = None
for line in reversed(output_lines):
    if line.startswith('{'):
        json_line = line
        break

result_data = json.loads(json_line)
detected_mets = [m['metabolite'] for m in result_data['differential_analysis']['differential_metabolites']]
true_mets = ground_truth['differential_metabolites']

# 计算指标
tp = len(set(detected_mets) & set(true_mets))
fp = len(set(detected_mets) - set(true_mets))
fn = len(set(true_mets) - set(detected_mets))

precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

print("=" * 60)
print("差异代谢物检测结果验证")
print("=" * 60)
print(f"\nGround Truth信息:")
print(f"  - 预期差异代谢物数: {len(true_mets)}")
print(f"  - 涉及通路: {len(ground_truth['pathways_affected'])}")
print(f"\n检测结果:")
print(f"  - 检测到差异代谢物数: {len(detected_mets)}")
print(f"  - 上调: {result_data['differential_analysis']['n_upregulated']}")
print(f"  - 下调: {result_data['differential_analysis']['n_downregulated']}")

print(f"\n性能指标:")
print(f"  - 准确率 (Precision): {precision:.2%}")
print(f"  - 召回率 (Recall): {recall:.2%}")
print(f"  - F1分数: {f1:.2%}")

print(f"\n混淆矩阵:")
print(f"  - 真阳性 (TP): {tp}")
print(f"  - 假阳性 (FP): {fp}")
print(f"  - 假阴性 (FN): {fn}")

if fn > 0:
    print(f"\n漏检的差异代谢物:")
    for met in sorted(set(true_mets) - set(detected_mets)):
        print(f"  - {met}")

if fp > 0:
    print(f"\n误检的差异代谢物:")
    for met in sorted(set(detected_mets) - set(true_mets)):
        print(f"  - {met}")

print(f"\n检测到的差异代谢物:")
for met in detected_mets:
    trend = "↑" if met in [m['metabolite'] for m in result_data['differential_analysis']['differential_metabolites'] if m['trend'] == 'up'] else "↓"
    expected = ground_truth['expected_fold_changes'].get(met, 'N/A')
    print(f"  {trend} {met:25} (预期FC: {expected})")

print("\n" + "=" * 60)
if f1 >= 0.8:
    print("✅ 优秀！差异代谢物挖掘准确率很高。")
elif f1 >= 0.6:
    print("⚠️  良好，但仍有改进空间。")
else:
    print("❌ 需要进一步优化参数。")
print("=" * 60)
