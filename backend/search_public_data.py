#!/usr/bin/env python3
"""
搜索公开代谢组学数据集
"""

import sys
sys.path.insert(0, '/skills/public/prod/web-search/python')

from coze_coding_dev_sdk import SearchClient

def search_metabolomics_datasets():
    """搜索公开的代谢组学数据集"""
    
    client = SearchClient()
    
    # 搜索关键词
    queries = [
        "MetaboLights public metabolomics dataset",
        "metabolomics benchmark dataset control treatment",
        "Metabolomics Workbench public data",
        "metabolomics differential analysis example"
    ]
    
    all_results = []
    
    for query in queries:
        print(f"\n{'='*60}")
        print(f"搜索: {query}")
        print(f"{'='*60}")
        
        response = client.web_search(
            query=query,
            count=5,
            need_summary=True
        )
        
        if response.web_items:
            for i, item in enumerate(response.web_items, 1):
                print(f"\n{i}. {item.title}")
                print(f"   来源: {item.site_name}")
                print(f"   URL: {item.url}")
                if item.snippet:
                    print(f"   摘要: {item.snippet[:200]}...")
                if item.summary:
                    print(f"   AI摘要: {item.summary[:300]}...")
                
                all_results.append({
                    'title': item.title,
                    'url': item.url,
                    'site': item.site_name,
                    'snippet': item.snippet,
                    'summary': item.summary
                })
    
    return all_results

if __name__ == "__main__":
    results = search_metabolomics_datasets()
    print(f"\n总共找到 {len(results)} 个相关结果")
