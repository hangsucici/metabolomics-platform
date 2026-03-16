#!/usr/bin/env python3
"""
代谢组学数据平台 - MS文件格式转换模块
支持WIFF2、mzML、mzXML等质谱文件格式的转换和处理
"""

import os
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Dict, List, Any
import json
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MSConvertHandler:
    """质谱数据文件转换处理器"""
    
    def __init__(self, upload_dir: str = "/tmp/metabolomics/uploads", 
                 output_dir: str = "/tmp/metabolomics/converted"):
        self.upload_dir = Path(upload_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 支持的文件格式
        self.supported_formats = {
            'wiff2': ['.wiff2', '.wiff', '.d'],
            'mzml': ['.mzml', '.mzML'],
            'mzxml': ['.mzxml', '.mzXML'],
            'netcdf': ['.cdf', '.nc'],
            'raw': ['.raw'],
            'csv': ['.csv']
        }
    
    def detect_file_format(self, file_path: str) -> str:
        """检测文件格式"""
        file_ext = Path(file_path).suffix.lower()
        
        for format_name, extensions in self.supported_formats.items():
            if file_ext in extensions:
                return format_name
        
        return 'unknown'
    
    def convert_wiff2_to_mzml(self, wiff2_path: str) -> Dict[str, Any]:
        """
        将WIFF2文件转换为mzML格式
        
        注意：这需要msconvert工具（ProteoWizard的一部分）
        如果系统中没有安装msconvert，将返回转换指导
        """
        file_name = Path(wiff2_path).stem
        output_path = self.output_dir / f"{file_name}.mzml"
        
        # 检查msconvert是否可用
        msconvert_available = shutil.which('msconvert') is not None
        
        if msconvert_available:
            try:
                # 使用msconvert进行转换
                cmd = [
                    'msconvert',
                    str(wiff2_path),
                    '-o', str(self.output_dir),
                    '--mzML',
                    '--filter', 'peakPicking true 1-'
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                
                if result.returncode == 0 and output_path.exists():
                    return {
                        'success': True,
                        'output_file': str(output_path),
                        'format': 'mzml',
                        'method': 'msconvert'
                    }
                else:
                    logger.error(f"msconvert转换失败: {result.stderr}")
                    return self._provide_wiff2_conversion_guide(wiff2_path)
                    
            except subprocess.TimeoutExpired:
                logger.error("转换超时")
                return self._provide_wiff2_conversion_guide(wiff2_path)
            except Exception as e:
                logger.error(f"转换过程中发生错误: {str(e)}")
                return self._provide_wiff2_conversion_guide(wiff2_path)
        else:
            return self._provide_wiff2_conversion_guide(wiff2_path)
    
    def _provide_wiff2_conversion_guide(self, wiff2_path: str) -> Dict[str, Any]:
        """提供WIFF2转换指导"""
        file_name = Path(wiff2_path).stem
        
        return {
            'success': False,
            'requires_msconvert': True,
            'error': 'msconvert工具未安装，无法直接转换WIFF2文件',
            'conversion_guide': {
                'step1': '安装ProteoWizard (包含msconvert)',
                'step2': f'使用命令: msconvert {wiff2_path} -o {self.output_dir} --mzML',
                'step3': '将转换后的mzML文件上传到平台',
                'alternative': '使用商业软件如Analyst、MultiQuant等导出为CSV格式'
            },
            'download_links': {
                'proteowizard': 'https://proteowizard.sourceforge.io/',
                'documentation': 'https://proteowizard.sourceforge.io/tools/msconvert.html'
            }
        }
    
    def convert_mzml_to_csv(self, mzml_path: str) -> Optional[str]:
        """
        将mzML文件转换为CSV格式（提取峰表数据）
        """
        try:
            import pymzml
            
            csv_output = self.output_dir / f"{Path(mzml_path).stem}_peaks.csv"
            
            # 读取mzML文件
            run = pymzml.run.Reader(str(mzml_path))
            
            # 提取质谱数据
            peaks_data = []
            
            for spectrum in run:
                if spectrum.ms_level == 1:  # 只处理MS1谱图
                    mz_values = spectrum.mz
                    intensity_values = spectrum.i
                    
                    for mz, intensity in zip(mz_values, intensity_values):
                        if intensity > 0:  # 只保留有强度的峰
                            peaks_data.append({
                                'mz': round(mz, 6),
                                'intensity': round(intensity, 2),
                                'scan_id': spectrum.ID,
                                'rt': spectrum.scan_time[0] if spectrum.scan_time else 0
                            })
            
            # 转换为DataFrame并保存为CSV
            if peaks_data:
                import pandas as pd
                df = pd.DataFrame(peaks_data)
                df.to_csv(csv_output, index=False)
                return str(csv_output)
            
            return None
            
        except ImportError:
            logger.error("pymzml未安装")
            return None
        except Exception as e:
            logger.error(f"mzML转CSV失败: {str(e)}")
            return None
    
    def convert_file(self, input_file: str, target_format: str = 'csv') -> Dict[str, Any]:
        """
        主转换函数：将输入文件转换为目标格式
        
        参数:
            input_file: 输入文件路径
            target_format: 目标格式 ('csv', 'mzml')
        
        返回:
            转换结果字典
        """
        file_format = self.detect_file_format(input_file)
        
        if file_format == 'unknown':
            return {
                'success': False,
                'error': f'不支持的文件格式: {Path(input_file).suffix}'
            }
        
        if file_format == 'wiff2':
            # WIFF2文件需要先转换为mzML
            result = self.convert_wiff2_to_mzml(input_file)
            
            if not result['success'] and result.get('requires_msconvert'):
                return result
            
            # 如果成功转换为mzML，继续转换为CSV
            if result['success'] and target_format == 'csv':
                mzml_file = result['output_file']
                csv_file = self.convert_mzml_to_csv(mzml_file)
                
                if csv_file:
                    return {
                        'success': True,
                        'original_file': input_file,
                        'intermediate_file': mzml_file,
                        'output_file': csv_file,
                        'format': 'csv',
                        'conversion_chain': ['wiff2', 'mzml', 'csv']
                    }
            
            return result
        
        elif file_format == 'mzml':
            if target_format == 'csv':
                csv_file = self.convert_mzml_to_csv(input_file)
                if csv_file:
                    return {
                        'success': True,
                        'original_file': input_file,
                        'output_file': csv_file,
                        'format': 'csv'
                    }
                else:
                    return {
                        'success': False,
                        'error': 'mzML转CSV失败'
                    }
            else:
                return {
                    'success': True,
                    'message': '文件已经是mzML格式，无需转换',
                    'file': input_file
                }
        
        elif file_format == 'csv':
            return {
                'success': True,
                'message': '文件已经是CSV格式，无需转换',
                'file': input_file
            }
        
        else:
            return {
                'success': False,
                'error': f'从{file_format}到{target_format}的转换暂未实现',
                'supported_formats': list(self.supported_formats.keys())
            }
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """获取文件信息"""
        file_info = {
            'path': file_path,
            'name': Path(file_path).name,
            'size': os.path.getsize(file_path),
            'format': self.detect_file_format(file_path),
            'exists': os.path.exists(file_path)
        }
        return file_info
    
    def create_test_data(self) -> str:
        """创建测试用的模拟WIFF2数据（实际上是mzML格式）"""
        test_file = self.output_dir / "test_scidata.mzml"
        
        # 创建一个简单的模拟mzML文件
        mzml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<mzML xmlns="http://psi.hupo.org/ms/mzml" version="1.1.0">
  <cvList count="2">
    <cv id="MS" fullName="Proteomics Standards Initiative Mass Spectrometry Ontology" version="3.54.0" URI="https://raw.githubusercontent.com/HUPO-PSI/psi-ms-CV/master/psi-ms.obo"/>
    <cv id="UO" fullName="Unit Ontology" version="1.15" URI="https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/master/unit.obo"/>
  </cvList>
  <fileDescription>
    <fileContent>
      <cvParam cvRef="MS" accession="MS:1000579" name="MS1 spectrum" value=""/>
      <cvParam cvRef="MS" accession="MS:1000128" name="profile spectrum" value=""/>
    </fileContent>
  </fileDescription>
  <run id="experiment_run" defaultInstrumentConfigurationRef="IC1">
    <spectrumList count="3" defaultDataProcessingRef="DP1">
      <spectrum id="scan=1" index="0" defaultArrayLength="5">
        <cvParam cvRef="MS" accession="MS:1000511" name="ms level" value="1"/>
        <scanList count="1">
          <scan>
            <cvParam cvRef="MS" accession="MS:1000016" name="scan start time" value="0.5" unitCvRef="UO" unitAccession="UO:0000010"/>
          </scan>
        </scanList>
        <binaryDataArrayList count="2">
          <binaryDataArray encodedLength="0">
            <cvParam cvRef="MS" accession="MS:1000514" name="m/z array" value="" unitCvRef="MS" unitAccession="MS:1000040"/>
            <binary>MTAwLjAwMTEwMTAwMTIwMTEwMDIwMTEwMDMwMTEwMDQwMTEwMDUwMTEwMDYwMTEwMDcwMTEwMDgwMTEwMDkwMTEwMTAw</binary>
          </binaryDataArray>
          <binaryDataArray encodedLength="0">
            <cvParam cvRef="MS" accession="MS:1000515" name="intensity array" value="" unitCvRef="MS" unitAccession="MS:1000131"/>
            <binary>NTAwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUwMDUw</binary>
          </binaryDataArray>
        </binaryDataArrayList>
      </spectrum>
    </spectrumList>
  </run>
</mzML>'''
        
        with open(test_file, 'w') as f:
            f.write(mzml_content)
        
        return str(test_file)


def test_msconvert_handler():
    """测试MSConvert处理器"""
    handler = MSConvertHandler()
    
    print("=== MSConvert Handler 测试 ===\n")
    
    # 测试文件格式检测
    test_files = [
        '/tmp/test.wiff2',
        '/tmp/test.mzml',
        '/tmp/test.csv',
        '/tmp/test.unknown'
    ]
    
    print("1. 文件格式检测:")
    for file in test_files:
        format_detected = handler.detect_file_format(file)
        print(f"   {file}: {format_detected}")
    
    print("\n2. 创建测试数据:")
    test_mzml = handler.create_test_data()
    print(f"   测试文件已创建: {test_mzml}")
    
    print("\n3. 获取文件信息:")
    info = handler.get_file_info(test_mzml)
    for key, value in info.items():
        print(f"   {key}: {value}")
    
    print("\n4. 支持的格式:")
    for format_name, extensions in handler.supported_formats.items():
        print(f"   {format_name}: {', '.join(extensions)}")


if __name__ == "__main__":
    test_msconvert_handler()
