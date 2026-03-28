#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析模块单元测试
测试 DataAnalyzer 类的各项功能
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mod_analyzer import DataAnalyzer


class TestLevelAnalysis:
    """日志级别统计测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_analyzer = DataAnalyzer()
    
    def test_analyze_by_level_single_level(self):
        """测试单一级别的统计"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '日志1'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '日志2'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': '日志3'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_level(lst_records)
        
        assert dict_stats['INFO'] == 3
        assert len(dict_stats) == 1
    
    def test_analyze_by_level_multiple_levels(self):
        """测试多级别统计"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'DEBUG', 'content': '日志1'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '日志2'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'WARN', 'content': '日志3'},
            {'timestamp': '2024-01-01T10:03:00', 'level': 'ERROR', 'content': '日志4'},
            {'timestamp': '2024-01-01T10:04:00', 'level': 'FATAL', 'content': '日志5'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_level(lst_records)
        
        assert dict_stats['DEBUG'] == 1
        assert dict_stats['INFO'] == 1
        assert dict_stats['WARN'] == 1
        assert dict_stats['ERROR'] == 1
        assert dict_stats['FATAL'] == 1
    
    def test_analyze_by_level_empty_list(self):
        """测试空列表"""
        dict_stats = self.obj_analyzer.analyze_by_level([])
        
        assert dict_stats == {}
    
    def test_analyze_by_level_missing_level(self):
        """测试缺少级别字段"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'content': '日志1'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '日志2'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_level(lst_records)
        
        assert dict_stats.get('UNKNOWN') == 1
        assert dict_stats['INFO'] == 1


class TestHourlyAnalysis:
    """按小时统计测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_analyzer = DataAnalyzer()
    
    def test_analyze_by_hour_single_hour(self):
        """测试单小时统计"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '日志1'},
            {'timestamp': '2024-01-01T10:30:00', 'level': 'INFO', 'content': '日志2'},
            {'timestamp': '2024-01-01T10:59:00', 'level': 'INFO', 'content': '日志3'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_hour(lst_records)
        
        assert '10:00-11:00' in dict_stats
        assert dict_stats['10:00-11:00'] == 3
    
    def test_analyze_by_hour_multiple_hours(self):
        """测试多小时统计"""
        lst_records = [
            {'timestamp': '2024-01-01T08:00:00', 'level': 'INFO', 'content': '日志1'},
            {'timestamp': '2024-01-01T09:00:00', 'level': 'INFO', 'content': '日志2'},
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '日志3'},
            {'timestamp': '2024-01-01T11:00:00', 'level': 'INFO', 'content': '日志4'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_hour(lst_records)
        
        assert dict_stats['08:00-09:00'] == 1
        assert dict_stats['09:00-10:00'] == 1
        assert dict_stats['10:00-11:00'] == 1
        assert dict_stats['11:00-12:00'] == 1
    
    def test_analyze_by_hour_empty_list(self):
        """测试空列表"""
        dict_stats = self.obj_analyzer.analyze_by_hour([])
        
        assert dict_stats == {}
    
    def test_analyze_by_hour_invalid_timestamp(self):
        """测试无效时间戳"""
        lst_records = [
            {'timestamp': 'invalid', 'level': 'INFO', 'content': '日志1'},
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '日志2'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_hour(lst_records)
        
        assert len(dict_stats) == 1
        assert '10:00-11:00' in dict_stats
    
    def test_analyze_by_hour_sorted(self):
        """测试结果是否按时间排序"""
        lst_records = [
            {'timestamp': '2024-01-01T15:00:00', 'level': 'INFO', 'content': '日志1'},
            {'timestamp': '2024-01-01T08:00:00', 'level': 'INFO', 'content': '日志2'},
            {'timestamp': '2024-01-01T12:00:00', 'level': 'INFO', 'content': '日志3'}
        ]
        
        dict_stats = self.obj_analyzer.analyze_by_hour(lst_records)
        lst_keys = list(dict_stats.keys())
        
        assert lst_keys == sorted(lst_keys)


class TestKeywordExtraction:
    """关键词提取测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_analyzer = DataAnalyzer()
    
    def test_extract_keywords_chinese(self):
        """测试中文关键词提取"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '系统启动成功，系统运行正常'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '系统连接数据库成功'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': '系统处理请求成功'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert len(lst_keywords) > 0
        assert any('系统' in kw['keyword'] for kw in lst_keywords)
    
    def test_extract_keywords_english(self):
        """测试英文关键词提取"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': 'Server started successfully'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': 'Server connected to database'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': 'Server processing request'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert len(lst_keywords) > 0
        assert any('server' in kw['keyword'].lower() for kw in lst_keywords)
    
    def test_extract_keywords_mixed_language(self):
        """测试中英文混合关键词提取"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': 'Server 服务器启动成功'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': 'Database 数据库连接正常'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': 'Request 请求处理完成'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert len(lst_keywords) > 0
    
    def test_extract_keywords_empty_list(self):
        """测试空列表"""
        lst_keywords = self.obj_analyzer.extract_keywords([])
        
        assert lst_keywords == []
    
    def test_extract_keywords_empty_content(self):
        """测试空内容"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': ''},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': None}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert lst_keywords == []
    
    def test_extract_keywords_stop_words_filtered(self):
        """测试停用词过滤"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '系统日志内容测试'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '系统日志内容测试'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        for kw in lst_keywords:
            assert kw['keyword'] not in ['这是', '我的', '他的', '是', '的']
    
    def test_extract_keywords_limit(self):
        """测试关键词数量限制"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '关键词测试内容一'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '关键词测试内容二'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': '关键词测试内容三'},
            {'timestamp': '2024-01-01T10:03:00', 'level': 'INFO', 'content': '关键词测试内容四'},
            {'timestamp': '2024-01-01T10:04:00', 'level': 'INFO', 'content': '关键词测试内容五'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert len(lst_keywords) <= self.obj_analyzer.int_top_keywords
    
    def test_extract_keywords_with_count(self):
        """测试关键词计数"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '测试内容测试'},
            {'timestamp': '2024-01-01T10:01:00', 'level': 'INFO', 'content': '测试内容测试'},
            {'timestamp': '2024-01-01T10:02:00', 'level': 'INFO', 'content': '测试内容测试'}
        ]
        
        lst_keywords = self.obj_analyzer.extract_keywords(lst_records)
        
        assert all('count' in kw for kw in lst_keywords)
        assert all(kw['count'] > 0 for kw in lst_keywords)


class TestAnalyzeAll:
    """综合分析测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_analyzer = DataAnalyzer()
    
    def test_analyze_all_complete(self):
        """测试完整分析"""
        lst_records = [
            {'timestamp': '2024-01-01T10:00:00', 'level': 'INFO', 'content': '系统启动成功'},
            {'timestamp': '2024-01-01T10:30:00', 'level': 'WARN', 'content': '内存使用率较高'},
            {'timestamp': '2024-01-01T11:00:00', 'level': 'ERROR', 'content': '数据库连接失败'},
            {'timestamp': '2024-01-01T11:30:00', 'level': 'INFO', 'content': '系统恢复正常'}
        ]
        
        dict_result = self.obj_analyzer.analyze_all(lst_records)
        
        assert 'total_records' in dict_result
        assert 'level_stats' in dict_result
        assert 'hourly_stats' in dict_result
        assert 'top_keywords' in dict_result
        
        assert dict_result['total_records'] == 4
        assert dict_result['level_stats']['INFO'] == 2
        assert dict_result['level_stats']['WARN'] == 1
        assert dict_result['level_stats']['ERROR'] == 1
    
    def test_analyze_all_empty_list(self):
        """测试空列表分析"""
        dict_result = self.obj_analyzer.analyze_all([])
        
        assert dict_result['total_records'] == 0
        assert dict_result['level_stats'] == {}
        assert dict_result['hourly_stats'] == {}
        assert dict_result['top_keywords'] == []


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
