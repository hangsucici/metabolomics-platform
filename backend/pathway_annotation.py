#!/usr/bin/env python3
"""
通路注释和富集分析模块
"""

import json
import pandas as pd
from pathlib import Path
from collections import defaultdict

class PathwayAnnotator:
    """代谢通路注释器"""
    
    def __init__(self, metabolite_info_file):
        """初始化通路注释器
        
        Args:
            metabolite_info_file: 代谢物信息文件路径
        """
        self.metabolite_info = pd.read_csv(metabolite_info_file)
        self.pathway_dict = defaultdict(list)
        
        # 构建通路字典
        for _, row in self.metabolite_info.iterrows():
            self.pathway_dict[row['Pathway']].append(row['Metabolite'])
    
    def annotate_metabolites(self, metabolite_list):
        """为代谢物列表添加通路注释
        
        Args:
            metabolite_list: 代谢物名称列表
            
        Returns:
            包含通路信息的字典列表
        """
        annotated = []
        for metabolite in metabolite_list:
            met_info = self.metabolite_info[
                self.metabolite_info['Metabolite'] == metabolite
            ]
            if not met_info.empty:
                annotated.append({
                    'metabolite': metabolite,
                    'pathway': met_info.iloc[0]['Pathway'],
                    'hmdb_id': met_info.iloc[0]['HMDB_ID']
                })
            else:
                annotated.append({
                    'metabolite': metabolite,
                    'pathway': 'Unknown',
                    'hmdb_id': 'N/A'
                })
        return annotated
    
    def pathway_enrichment(self, differential_metabolites, total_metabolites=None):
        """通路富集分析
        
        Args:
            differential_metabolites: 差异代谢物列表
            total_metabolites: 总代谢物列表（可选）
            
        Returns:
            富集分析结果
        """
        if total_metabolites is None:
            total_metabolites = list(self.metabolite_info['Metabolite'])
        
        # 统计各通路中的差异代谢物
        pathway_counts = defaultdict(list)
        for met in differential_metabolites:
            met_info = self.metabolite_info[
                self.metabolite_info['Metabolite'] == met
            ]
            if not met_info.empty:
                pathway = met_info.iloc[0]['Pathway']
                pathway_counts[pathway].append(met)
        
        # 计算富集统计
        results = []
        for pathway, met_list in pathway_counts.items():
            total_in_pathway = len(self.pathway_dict[pathway])
            n_diff_in_pathway = len(met_list)
            
            # 计算富集分数
            total_mets = len(total_metabolites)
            total_diff = len(differential_metabolites)
            
            expected = (total_in_pathway / total_mets) * total_diff
            enrichment_ratio = n_diff_in_pathway / expected if expected > 0 else 0
            
            results.append({
                'pathway': pathway,
                'total_metabolites': total_in_pathway,
                'differential_metabolites': n_diff_in_pathway,
                'metabolite_list': met_list,
                'expected_count': expected,
                'enrichment_ratio': enrichment_ratio,
                'percentage': (n_diff_in_pathway / total_diff) * 100
            })
        
        # 按富集比例排序
        results.sort(key=lambda x: x['enrichment_ratio'], reverse=True)
        
        return {
            'pathways': results,
            'total_pathways': len(results),
            'summary': {
                'most_enriched': results[0]['pathway'] if results else None,
                'total_differential': len(differential_metabolites)
            }
        }
    
    def generate_pathway_report(self, differential_metabolites):
        """生成通路分析报告
        
        Args:
            differential_metabolites: 差异代谢物列表
            
        Returns:
            格式化的通路报告
        """
        # 执行富集分析
        enrichment = self.pathway_enrichment(differential_metabolites)
        
        # 添加注释信息
        annotated = self.annotate_metabolites(differential_metabolites)
        
        report = {
            'enrichment_analysis': enrichment,
            'metabolite_annotations': annotated,
            'summary': {
                'total_differential_metabolites': len(differential_metabolites),
                'affected_pathways': enrichment['total_pathways'],
                'most_enriched_pathway': enrichment['summary']['most_enriched']
            }
        }
        
        return report


def main():
    """主函数 - 演示通路注释功能"""
    
    # 初始化
    info_file = Path('/tmp/metabolomics/uploads/metabolite_info.csv')
    annotator = PathwayAnnotator(str(info_file))
    
    # 示例：从ground truth读取差异代谢物
    with open('/tmp/metabolomics/uploads/ground_truth.json', 'r') as f:
        ground_truth = json.load(f)
    
    differential_mets = ground_truth['differential_metabolites']
    
    # 生成通路报告
    report = annotator.generate_pathway_report(differential_mets)
    
    # 打印结果
    print("=" * 60)
    print("代谢通路富集分析报告")
    print("=" * 60)
    
    print(f"\n总体统计:")
    print(f"  - 差异代谢物总数: {report['summary']['total_differential_metabolites']}")
    print(f"  - 受影响通路数: {report['summary']['affected_pathways']}")
    print(f"  - 最富集通路: {report['summary']['most_enriched_pathway']}")
    
    print(f"\n通路富集结果:")
    print(f"{'通路':<30} {'差异代谢物':<15} {'总代谢物':<10} {'富集比例':<10} {'百分比'}")
    print("-" * 80)
    
    for pathway in report['enrichment_analysis']['pathways']:
        print(f"{pathway['pathway']:<30} {pathway['differential_metabolites']:<15} "
              f"{pathway['total_metabolites']:<10} {pathway['enrichment_ratio']:<10.2f} "
              f"{pathway['percentage']:.1f}%")
    
    print(f"\n代谢物通路注释:")
    for anno in report['metabolite_annotations']:
        print(f"  - {anno['metabolite']:<25} {anno['pathway']}")
    
    # 保存报告
    output_file = Path('/tmp/metabolomics/results/pathway_report.json')
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n报告已保存到: {output_file}")
    
    return report


if __name__ == "__main__":
    main()
