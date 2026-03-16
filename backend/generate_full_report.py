#!/usr/bin/env python3
"""
生成完整的代谢组学分析报告
整合PCA、差异分析、通路注释等所有结果
"""

import json
import subprocess
from pathlib import Path
from datetime import datetime
from pathway_annotation import PathwayAnnotator


def run_analysis(input_file, params, output_dir):
    """运行代谢组学分析
    
    Args:
        input_file: 输入数据文件
        params: 分析参数
        output_dir: 输出目录
        
    Returns:
        分析结果字典
    """
    # 调用R脚本
    cmd = [
        'Rscript', 'backend/metabolomics_r.R',
        '--action', 'analyze',
        '--input', str(input_file),
        '--params', json.dumps(params),
        '--output', str(output_dir)
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # 解析JSON输出
    output_lines = result.stdout.strip().split('\n')
    json_line = None
    for line in reversed(output_lines):
        if line.startswith('{'):
            json_line = line
            break
    
    if json_line:
        return json.loads(json_line)
    else:
        return None


def generate_full_report(data_file, output_file=None):
    """生成完整的分析报告
    
    Args:
        data_file: 数据文件路径
        output_file: 输出报告文件路径（可选）
        
    Returns:
        报告字典
    """
    
    # 输出目录
    output_dir = Path('/tmp/metabolomics/results')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 分析参数
    params = {
        'pca': True,
        'diff': True,
        'pvalue': 0.05,
        'fc': 1.5,
        'missingValue': 'mean',
        'normalization': 'none',
        'filterThreshold': 0.3,
        'transform': 'none'
    }
    
    print("=" * 60)
    print("代谢组学数据分析 - 完整报告")
    print("=" * 60)
    print(f"\n开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"数据文件: {data_file}")
    
    # 1. 运行统计分析
    print("\n[1/4] 运行统计分析...")
    analysis_result = run_analysis(data_file, params, output_dir)
    
    if not analysis_result:
        print("❌ 分析失败")
        return None
    
    print("✅ 统计分析完成")
    print(f"   - 代谢物数: {analysis_result['n_metabolites']}")
    print(f"   - 样本数: {analysis_result['n_samples']}")
    
    # 2. 提取差异代谢物
    print("\n[2/4] 提取差异代谢物...")
    if analysis_result.get('differential_analysis'):
        diff_analysis = analysis_result['differential_analysis']
        differential_mets = [m['metabolite'] for m in diff_analysis['differential_metabolites']]
        
        print("✅ 差异代谢物提取完成")
        print(f"   - 总数: {diff_analysis['n_differential']}")
        print(f"   - 上调: {diff_analysis['n_upregulated']}")
        print(f"   - 下调: {diff_analysis['n_downregulated']}")
    else:
        differential_mets = []
        print("⚠️  未找到差异代谢物")
    
    # 3. 通路富集分析
    print("\n[3/4] 执行通路富集分析...")
    info_file = Path('/tmp/metabolomics/uploads/metabolite_info.csv')
    
    if info_file.exists() and differential_mets:
        annotator = PathwayAnnotator(str(info_file))
        pathway_report = annotator.generate_pathway_report(differential_mets)
        print("✅ 通路富集分析完成")
        print(f"   - 受影响通路: {pathway_report['summary']['affected_pathways']}")
        print(f"   - 最富集通路: {pathway_report['summary']['most_enriched_pathway']}")
    else:
        pathway_report = None
        print("⚠️  通路注释不可用")
    
    # 4. 生成完整报告
    print("\n[4/4] 生成完整报告...")
    
    report = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'data_file': str(data_file),
            'parameters': params
        },
        'summary': {
            'total_metabolites': analysis_result['n_metabolites'],
            'total_samples': analysis_result['n_samples'],
            'differential_metabolites': len(differential_mets),
            'upregulated': analysis_result.get('differential_analysis', {}).get('n_upregulated', 0),
            'downregulated': analysis_result.get('differential_analysis', {}).get('n_downregulated', 0),
            'affected_pathways': pathway_report['summary']['affected_pathways'] if pathway_report else 0
        },
        'pca_analysis': analysis_result.get('pca'),
        'differential_analysis': analysis_result.get('differential_analysis'),
        'pathway_analysis': pathway_report,
        'conclusions': generate_conclusions(analysis_result, pathway_report)
    }
    
    print("✅ 报告生成完成")
    
    # 保存报告
    if output_file is None:
        output_file = output_dir / 'full_analysis_report.json'
    else:
        output_file = Path(output_file)
    
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n报告已保存: {output_file}")
    
    # 打印摘要
    print_report_summary(report)
    
    return report


def generate_conclusions(analysis_result, pathway_report):
    """生成结论
    
    Args:
        analysis_result: 分析结果
        pathway_report: 通路报告
        
    Returns:
        结论字典
    """
    conclusions = []
    
    # PCA分析结论
    if analysis_result.get('pca'):
        pca = analysis_result['pca']
        total_variance = pca['explained_variance'][0] + pca['explained_variance'][1]
        conclusions.append({
            'type': 'PCA',
            'text': f"PCA分析显示前两个主成分解释了{total_variance:.2f}%的变异，"
                   f"其中PC1解释{pca['explained_variance'][0]:.2f}%，"
                   f"PC2解释{pca['explained_variance'][1]:.2f}%。"
        })
    
    # 差异代谢物结论
    if analysis_result.get('differential_analysis'):
        diff = analysis_result['differential_analysis']
        if diff['n_differential'] > 0:
            conclusions.append({
                'type': 'Differential',
                'text': f"共检测到{diff['n_differential']}个差异代谢物，"
                       f"其中{diff['n_upregulated']}个上调，{diff['n_downregulated']}个下调。"
            })
    
    # 通路分析结论
    if pathway_report and pathway_report['summary']['affected_pathways'] > 0:
        conclusions.append({
            'type': 'Pathway',
            'text': f"差异代谢物涉及{pathway_report['summary']['affected_pathways']}条代谢通路，"
                   f"最富集的通路是{pathway_report['summary']['most_enriched_pathway']}。"
        })
    
    return conclusions


def print_report_summary(report):
    """打印报告摘要
    
    Args:
        report: 报告字典
    """
    print("\n" + "=" * 60)
    print("分析摘要")
    print("=" * 60)
    
    summary = report['summary']
    print(f"\n数据概况:")
    print(f"  - 代谢物总数: {summary['total_metabolites']}")
    print(f"  - 样本总数: {summary['total_samples']}")
    print(f"  - 差异代谢物: {summary['differential_metabolites']}")
    print(f"    ├─ 上调: {summary['upregulated']}")
    print(f"    └─ 下调: {summary['downregulated']}")
    print(f"  - 受影响通路: {summary['affected_pathways']}")
    
    # PCA结果
    if report.get('pca_analysis'):
        pca = report['pca_analysis']
        print(f"\nPCA分析:")
        print(f"  - PC1解释方差: {pca['explained_variance'][0]:.2f}%")
        print(f"  - PC2解释方差: {pca['explained_variance'][1]:.2f}%")
        print(f"  - 总解释方差: {sum(pca['explained_variance']):.2f}%")
    
    # 前10个差异代谢物
    if report.get('differential_analysis'):
        diff = report['differential_analysis']
        print(f"\n前10个最显著的差异代谢物:")
        for i, met in enumerate(diff['differential_metabolites'][:10], 1):
            trend_icon = "↑" if met['trend'] == 'up' else "↓"
            print(f"  {i:2d}. {trend_icon} {met['metabolite']:<20} "
                  f"FC={met['fold_change']:.2f}  p={met['p_value']:.4e}")
    
    # 主要通路
    if report.get('pathway_analysis'):
        pathways = report['pathway_analysis']['enrichment_analysis']['pathways'][:5]
        print(f"\n主要受影响的通路:")
        for pathway in pathways:
            print(f"  - {pathway['pathway']}: {pathway['differential_metabolites']}个差异代谢物 "
                  f"({pathway['percentage']:.1f}%)")
    
    # 结论
    if report.get('conclusions'):
        print(f"\n主要结论:")
        for conclusion in report['conclusions']:
            print(f"  • {conclusion['text']}")
    
    print("\n" + "=" * 60)


def main():
    """主函数"""
    data_file = '/tmp/metabolomics/uploads/benchmark_dataset.csv'
    report = generate_full_report(data_file)
    
    if report:
        print("\n✅ 完整分析报告生成成功！")
    else:
        print("\n❌ 报告生成失败")


if __name__ == "__main__":
    main()
