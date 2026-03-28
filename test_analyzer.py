#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析模块单元测试
测试 DataAnalyzer 类的各项功能
"""

import pytest
from mod_analyzer import DataAnalyzer


class TestDataAnalyzer:
    """测试数据分析器"""

    def setup_method(self):
        """初始化测试"""
        self.analyzer = DataAnalyzer()
        self.test_records = [
            {"timestamp": "2024-01-01T08:15:30", "level": "INFO", "content": "用户登录成功，用户ID1001"},
            {"timestamp": "2024-01-01T08:30:45", "level": "DEBUG", "content": "数据库连接池初始化完成"},
            {"timestamp": "2024-01-01T09:00:00", "level": "INFO", "content": "系统启动成功"},
            {"timestamp": "2024-01-01T09:15:30", "level": "WARN", "content": "内存使用率达到80%"},
            {"timestamp": "2024-01-01T10:30:00", "level": "ERROR", "content": "数据库查询超时"},
            {"timestamp": "2024-01-01T10:45:15", "level": "INFO", "content": "用户登录成功，用户ID1002"},
            {"timestamp": "2024-01-01T11:00:00", "level": "INFO", "content": "系统健康检查通过"},
            {"timestamp": "2024-01-01T12:30:00", "level": "DEBUG", "content": "缓存命中率95%"},
            {"timestamp": "2024-01-01T13:15:30", "level": "WARN", "content": "磁盘空间不足"},
            {"timestamp": "2024-01-01T14:00:00", "level": "ERROR", "content": "API接口调用失败"},
            {"timestamp": "2024-01-01T14:30:00", "level": "FATAL", "content": "系统核心服务崩溃"},
            {"timestamp": "2024-01-01T15:00:00", "level": "INFO", "content": "系统重启完成，恢复正常运行"},
        ]

    def test_analyze_by_level(self):
        """测试按日志级别统计"""
        dict_stats = self.analyzer.analyze_by_level(self.test_records)
        
        assert dict_stats.get("INFO") == 5
        assert dict_stats.get("DEBUG") == 2
        assert dict_stats.get("WARN") == 2
        assert dict_stats.get("ERROR") == 2
        assert dict_stats.get("FATAL") == 1

    def test_analyze_by_level_empty(self):
        """测试空数据的级别统计"""
        dict_stats = self.analyzer.analyze_by_level([])
        assert dict_stats == {}

    def test_analyze_by_hour(self):
        """测试按小时统计"""
        dict_stats = self.analyzer.analyze_by_hour(self.test_records)
        assert isinstance(dict_stats, dict)
        assert len(dict_stats) > 0
        
        for str_hour in dict_stats.keys():
            assert ":" in str_hour
            assert "-" in str_hour

    def test_analyze_by_hour_invalid_timestamp(self):
        """测试包含无效时间戳的情况"""
        lst_records = [
            {"timestamp": "invalid", "level": "INFO", "content": "test"},
            {"timestamp": "", "level": "INFO", "content": "test"},
        ]
        dict_stats = self.analyzer.analyze_by_hour(lst_records)
        assert dict_stats == {}

    def test_extract_keywords(self):
        """测试关键词提取"""
        lst_keywords = self.analyzer.extract_keywords(self.test_records)
        
        assert isinstance(lst_keywords, list)
        assert len(lst_keywords) > 0
        
        for dict_kw in lst_keywords:
            assert "keyword" in dict_kw
            assert "count" in dict_kw
            assert isinstance(dict_kw["keyword"], str)
            assert isinstance(dict_kw["count"], int)

    def test_extract_keywords_empty_content(self):
        """测试空内容的关键词提取"""
        lst_records = [
            {"timestamp": "2024-01-01T00:00:00", "level": "INFO", "content": ""},
        ]
        lst_keywords = self.analyzer.extract_keywords(lst_records)
        assert isinstance(lst_keywords, list)

    def test_extract_keywords_stop_words(self):
        """测试停用词过滤"""
        lst_records = [
            {"timestamp": "2024-01-01T00:00:00", "level": "INFO", "content": "这是一个测试的内容"},
        ]
        lst_keywords = self.analyzer.extract_keywords(lst_records)
        assert isinstance(lst_keywords, list)

    def test_extract_keywords_chinese(self):
        """测试中文关键词提取"""
        lst_records = [
            {"timestamp": "2024-01-01T00:00:00", "level": "INFO", "content": "用户登录系统"},
        ]
        lst_keywords = self.analyzer.extract_keywords(lst_records)
        assert isinstance(lst_keywords, list)

    def test_extract_keywords_english(self):
        """测试英文关键词提取"""
        lst_records = [
            {"timestamp": "2024-01-01T00:00:00", "level": "INFO", "content": "User login successful"},
        ]
        lst_keywords = self.analyzer.extract_keywords(lst_records)
        assert isinstance(lst_keywords, list)

    def test_analyze_all(self):
        """测试完整分析功能"""
        dict_result = self.analyzer.analyze_all(self.test_records)
        
        assert "total_records" in dict_result
        assert "level_stats" in dict_result
        assert "hourly_stats" in dict_result
        assert "top_keywords" in dict_result
        
        assert dict_result["total_records"] == len(self.test_records)
        assert isinstance(dict_result["level_stats"], dict)
        assert isinstance(dict_result["hourly_stats"], dict)
        assert isinstance(dict_result["top_keywords"], list)

    def test_analyze_all_empty(self):
        """测试空数据的完整分析"""
        dict_result = self.analyzer.analyze_all([])
        
        assert dict_result["total_records"] == 0
        assert dict_result["level_stats"] == {}
        assert dict_result["hourly_stats"] == {}
        assert dict_result["top_keywords"] == []

    def test_tokenize_chinese(self):
        """测试中文分词"""
        str_text = "这是一个中文测试的系统"
        lst_words = self.analyzer._tokenize(str_text)
        assert isinstance(lst_words, list)

    def test_tokenize_english(self):
        """测试英文分词"""
        str_text = "This is a test of the system"
        lst_words = self.analyzer._tokenize(str_text)
        assert isinstance(lst_words, list)
        assert len(lst_words) > 0

    def test_tokenize_mixed(self):
        """测试中英文混合分词"""
        str_text = "用户User登录login系统system"
        lst_words = self.analyzer._tokenize(str_text)
        assert isinstance(lst_words, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
