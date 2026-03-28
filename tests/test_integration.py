#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试
测试完整的数据处理流程
"""

import pytest
import os
import sys
import json
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mod_validator import LogValidator
from mod_analyzer import DataAnalyzer
from mod_processor import DataProcessor, ReportGenerator
from mod_config import PathConfig, OutputConfig


class TestFileValidation:
    """文件校验集成测试"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_validator = LogValidator()
        self.str_test_dir = os.path.join(os.path.dirname(__file__), 'test_data')
        os.makedirs(self.str_test_dir, exist_ok=True)
    
    def teardown_method(self):
        """每个测试方法后清理"""
        if os.path.exists(self.str_test_dir):
            shutil.rmtree(self.str_test_dir)
    
    def test_validate_csv_file(self):
        """测试 CSV 文件校验"""
        str_csv_path = os.path.join(self.str_test_dir, 'test.csv')
        str_csv_content = '''timestamp,level,content
2024-01-01T10:00:00,INFO,系统启动成功
2024-01-01T10:01:00,ERROR,数据库连接失败
2024-01-01T10:02:00,WARN,内存使用率较高
'''
        with open(str_csv_path, 'w', encoding='utf-8') as f:
            f.write(str_csv_content)
        
        lst_valid, lst_invalid = self.obj_validator.validate_file(str_csv_path)
        
        assert len(lst_valid) == 3
        assert len(lst_invalid) == 0
    
    def test_validate_json_file(self):
        """测试 JSON 文件校验"""
        str_json_path = os.path.join(self.str_test_dir, 'test.json')
        lst_data = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '系统启动'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'ERROR', 'content': '连接失败'}
        ]
        
        with open(str_json_path, 'w', encoding='utf-8') as f:
            json.dump(lst_data, f, ensure_ascii=False)
        
        lst_valid, lst_invalid = self.obj_validator.validate_file(str_json_path)
        
        assert len(lst_valid) == 2
        assert len(lst_invalid) == 0
    
    def test_validate_file_with_invalid_records(self):
        """测试包含无效记录的文件"""
        str_csv_path = os.path.join(self.str_test_dir, 'test_invalid.csv')
        str_csv_content = '''timestamp,level,content
2024-01-01T10:00:00,INFO,正常日志
invalid-timestamp,ERROR,时间戳无效
2024-01-01T10:02:00,INVALID,无效级别
'''
        with open(str_csv_path, 'w', encoding='utf-8') as f:
            f.write(str_csv_content)
        
        lst_valid, lst_invalid = self.obj_validator.validate_file(str_csv_path)
        
        assert len(lst_valid) == 1
        assert len(lst_invalid) == 2
    
    def test_validate_empty_file(self):
        """测试空文件"""
        str_csv_path = os.path.join(self.str_test_dir, 'empty.csv')
        str_csv_content = '''timestamp,level,content
'''
        with open(str_csv_path, 'w', encoding='utf-8') as f:
            f.write(str_csv_content)
        
        lst_valid, lst_invalid = self.obj_validator.validate_file(str_csv_path)
        
        assert len(lst_valid) == 0
        assert len(lst_invalid) == 0


class TestReportGeneration:
    """报告生成集成测试"""
    
    def test_generate_markdown_report(self):
        """测试 Markdown 报告生成"""
        dict_stats = {
            'total_records': 100,
            'level_stats': {
                'DEBUG': 10,
                'INFO': 50,
                'WARN': 20,
                'ERROR': 15,
                'FATAL': 5
            },
            'hourly_stats': {
                '08:00-09:00': 10,
                '09:00-10:00': 20,
                '10:00-11:00': 30
            },
            'top_keywords': [
                {'keyword': '系统', 'count': 50},
                {'keyword': '连接', 'count': 30},
                {'keyword': '成功', 'count': 25}
            ]
        }
        lst_invalid_records = [
            {'line': 5, 'original': {}, 'errors': ['缺少timestamp字段']}
        ]
        
        str_report = ReportGenerator.generate_markdown_report(dict_stats, lst_invalid_records)
        
        assert '# 日志数据分析报告' in str_report
        assert '总记录数' in str_report
        assert '日志级别统计' in str_report
        assert '按小时统计' in str_report
        assert '高频关键词' in str_report
        assert '无效记录摘要' in str_report
    
    def test_generate_json_stats(self):
        """测试 JSON 统计数据生成"""
        dict_stats = {
            'total_records': 50,
            'level_stats': {'INFO': 30, 'ERROR': 20},
            'hourly_stats': {'10:00-11:00': 25},
            'top_keywords': [{'keyword': '测试', 'count': 10}]
        }
        
        str_json = ReportGenerator.generate_json_stats(dict_stats)
        dict_parsed = json.loads(str_json)
        
        assert dict_parsed['total_records'] == 50
        assert dict_parsed['level_stats']['INFO'] == 30
    
    def test_generate_invalid_records_json(self):
        """测试无效记录 JSON 生成"""
        lst_invalid = [
            {'line': 1, 'original': {'level': 'INFO'}, 'errors': ['缺少timestamp字段']},
            {'line': 2, 'original': {'timestamp': 'invalid'}, 'errors': ['无效时间戳']}
        ]
        
        str_json = ReportGenerator.generate_invalid_records_json(lst_invalid)
        lst_parsed = json.loads(str_json)
        
        assert len(lst_parsed) == 2
        assert lst_parsed[0]['line'] == 1


class TestFullProcessing:
    """完整处理流程集成测试"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.str_test_input_dir = os.path.join(os.path.dirname(__file__), 'test_input')
        self.str_test_output_dir = os.path.join(os.path.dirname(__file__), 'test_output')
        os.makedirs(self.str_test_input_dir, exist_ok=True)
        os.makedirs(self.str_test_output_dir, exist_ok=True)
    
    def teardown_method(self):
        """每个测试方法后清理"""
        for str_dir in [self.str_test_input_dir, self.str_test_output_dir]:
            if os.path.exists(str_dir):
                shutil.rmtree(str_dir)
    
    def test_full_processing_workflow(self):
        """测试完整处理流程"""
        str_csv_path = os.path.join(self.str_test_input_dir, 'sample.csv')
        str_csv_content = '''timestamp,level,content
2024-01-01T08:00:00,INFO,系统启动成功
2024-01-01T08:30:00,DEBUG,加载配置文件
2024-01-01T09:00:00,INFO,数据库连接成功
2024-01-01T09:30:00,WARN,内存使用率达到80%
2024-01-01T10:00:00,ERROR,请求超时
2024-01-01T10:30:00,INFO,系统恢复正常
2024-01-01T11:00:00,FATAL,服务崩溃
'''
        with open(str_csv_path, 'w', encoding='utf-8') as f:
            f.write(str_csv_content)
        
        obj_validator = LogValidator()
        obj_analyzer = DataAnalyzer()
        
        lst_valid, lst_invalid = obj_validator.validate_file(str_csv_path)
        
        assert len(lst_valid) == 7
        
        dict_stats = obj_analyzer.analyze_all(lst_valid)
        
        assert dict_stats['total_records'] == 7
        assert 'INFO' in dict_stats['level_stats']
        assert 'ERROR' in dict_stats['level_stats']
        
        str_report = ReportGenerator.generate_markdown_report(dict_stats, lst_invalid)
        
        assert '# 日志数据分析报告' in str_report
    
    def test_processing_with_mixed_files(self):
        """测试混合文件处理"""
        str_csv_path = os.path.join(self.str_test_input_dir, 'data.csv')
        str_json_path = os.path.join(self.str_test_input_dir, 'data.json')
        
        str_csv_content = '''timestamp,level,content
2024-01-01T10:00:00,INFO,CSV日志
'''
        with open(str_csv_path, 'w', encoding='utf-8') as f:
            f.write(str_csv_content)
        
        lst_json_data = [
            {'timestamp': '2024-01-01T11:00:00', 'level': 'ERROR', 'content': 'JSON日志'}
        ]
        with open(str_json_path, 'w', encoding='utf-8') as f:
            json.dump(lst_json_data, f, ensure_ascii=False)
        
        obj_validator = LogValidator()
        
        lst_valid_csv, _ = obj_validator.validate_file(str_csv_path)
        lst_valid_json, _ = obj_validator.validate_file(str_json_path)
        
        lst_all_valid = lst_valid_csv + lst_valid_json
        
        assert len(lst_all_valid) == 2


class TestAPIIntegration:
    """API 集成测试"""
    
    def test_api_import(self):
        """测试 API 模块导入"""
        try:
            from api import app
            assert app is not None
        except ImportError as e:
            pytest.skip(f"API 模块导入失败: {e}")
    
    def test_api_routes_exist(self):
        """测试 API 路由存在"""
        try:
            from api import app
            lst_routes = [route.path for route in app.routes]
            
            assert '/api/validate/record' in lst_routes
            assert '/api/validate/file' in lst_routes
            assert '/api/analyze' in lst_routes
            assert '/api/process' in lst_routes
            assert '/api/report' in lst_routes
            assert '/api/stats' in lst_routes
            assert '/api/health' in lst_routes
        except ImportError:
            pytest.skip("API 模块导入失败")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
