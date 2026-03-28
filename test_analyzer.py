#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析模块单元测试
测试 DataAnalyzer 类的各项功能
"""

import pytest
from mod_analyzer import DataAnalyzer


class TestDataAnalyzer:
    """DataAnalyzer 测试类"""
    
    @pytest.fixture
    def analyzer(self):
        """创建分析器实例"""
        return DataAnalyzer()
    
    @pytest.fixture
    def sample_records(self):
        """示例日志记录"""
        return [
            {"timestamp": "2024-03-18T08:15:30", "level": "INFO", "content": "系统启动成功"},
            {"timestamp": "2024-03-18T08:30:00", "level": "DEBUG", "content": "调试信息输出"},
            {"timestamp": "2024-03-18T09:00:00", "level": "INFO", "content": "用户登录成功"},
            {"timestamp": "2024-03-18T09:15:00", "level": "WARN", "content": "内存使用率较高"},
            {"timestamp": "2024-03-18T10:00:00", "level": "ERROR", "content": "数据库连接失败"},
            {"timestamp": "2024-03-18T10:30:00", "level": "INFO", "content": "定时任务执行"},
            {"timestamp": "2024-03-18T11:00:00", "level": "DEBUG", "content": "性能监控数据"},
            {"timestamp": "2024-03-18T11:30:00", "level": "FATAL", "content": "系统核心崩溃"},
        ]
    
    # ============ 级别统计测试 ============
    
    class TestLevelStats:
        """日志级别统计测试"""
        
        def test_analyze_by_level(self, analyzer, sample_records):
            """测试按级别统计"""
            stats = analyzer.analyze_by_level(sample_records)
            
            assert isinstance(stats, dict)
            assert stats["INFO"] == 3
            assert stats["DEBUG"] == 2
            assert stats["WARN"] == 1
            assert stats["ERROR"] == 1
            assert stats["FATAL"] == 1
        
        def test_empty_records_level(self, analyzer):
            """测试空记录的级别统计"""
            stats = analyzer.analyze_by_level([])
            assert stats == {}
        
        def test_single_level(self, analyzer):
            """测试单一级别"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "test1"},
                {"timestamp": "2024-03-18T09:00:00", "level": "INFO", "content": "test2"},
            ]
            stats = analyzer.analyze_by_level(records)
            assert stats == {"INFO": 2}
        
        def test_missing_level_field(self, analyzer):
            """测试缺少 level 字段"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "content": "test"},
            ]
            stats = analyzer.analyze_by_level(records)
            assert stats.get("UNKNOWN") == 1
    
    # ============ 小时统计测试 ============
    
    class TestHourlyStats:
        """小时统计测试"""
        
        def test_analyze_by_hour(self, analyzer, sample_records):
            """测试按小时统计"""
            stats = analyzer.analyze_by_hour(sample_records)
            
            assert isinstance(stats, dict)
            # 08:00-09:00 应该有 2 条记录
            assert stats.get("08:00-09:00") == 2
            # 09:00-10:00 应该有 2 条记录
            assert stats.get("09:00-10:00") == 2
            # 10:00-11:00 应该有 2 条记录
            assert stats.get("10:00-11:00") == 2
            # 11:00-12:00 应该有 2 条记录
            assert stats.get("11:00-12:00") == 2
        
        def test_empty_records_hour(self, analyzer):
            """测试空记录的小时统计"""
            stats = analyzer.analyze_by_hour([])
            assert stats == {}
        
        def test_invalid_timestamp(self, analyzer):
            """测试无效时间戳"""
            records = [
                {"timestamp": "invalid", "level": "INFO", "content": "test"},
                {"timestamp": "", "level": "INFO", "content": "test"},
            ]
            stats = analyzer.analyze_by_hour(records)
            assert stats == {}
        
        def test_sorted_hours(self, analyzer):
            """测试小时统计是否按时间排序"""
            records = [
                {"timestamp": "2024-03-18T15:00:00", "level": "INFO", "content": "test"},
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "test"},
                {"timestamp": "2024-03-18T10:00:00", "level": "INFO", "content": "test"},
            ]
            stats = analyzer.analyze_by_hour(records)
            hours = list(stats.keys())
            assert hours == ["08:00-09:00", "10:00-11:00", "15:00-16:00"]
    
    # ============ 关键词提取测试 ============
    
    class TestKeywordExtraction:
        """关键词提取测试"""
        
        def test_extract_keywords(self, analyzer):
            """测试关键词提取"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "系统启动成功，系统运行正常"},
                {"timestamp": "2024-03-18T09:00:00", "level": "INFO", "content": "用户登录系统，系统响应成功"},
                {"timestamp": "2024-03-18T10:00:00", "level": "ERROR", "content": "系统错误，数据库连接失败"},
            ]
            
            keywords = analyzer.extract_keywords(records)
            
            assert isinstance(keywords, list)
            assert len(keywords) > 0
            
            # 检查返回格式
            for item in keywords:
                assert "keyword" in item
                assert "count" in item
                assert isinstance(item["count"], int)
        
        def test_english_keywords(self, analyzer):
            """测试英文关键词提取"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "database connection established successfully"},
                {"timestamp": "2024-03-18T09:00:00", "level": "INFO", "content": "database query executed successfully"},
                {"timestamp": "2024-03-18T10:00:00", "level": "ERROR", "content": "database connection failed"},
            ]
            
            keywords = analyzer.extract_keywords(records)
            
            # 检查是否提取了英文关键词
            keyword_words = [k["keyword"] for k in keywords]
            assert "database" in keyword_words or "connection" in keyword_words
        
        def test_mixed_content_keywords(self, analyzer):
            """测试中英文混合内容"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "User用户登录login成功success"},
                {"timestamp": "2024-03-18T09:00:00", "level": "INFO", "content": "System系统运行running正常normal"},
            ]
            
            keywords = analyzer.extract_keywords(records)
            assert isinstance(keywords, list)
        
        def test_empty_content(self, analyzer):
            """测试空内容"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": ""},
                {"timestamp": "2024-03-18T09:00:00", "level": "INFO"},  # 缺少 content
            ]
            
            keywords = analyzer.extract_keywords(records)
            assert keywords == []
        
        def test_stop_words_filtered(self, analyzer):
            """测试停用词过滤"""
            records = [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "这是一个测试，的测试"},
            ]
            
            keywords = analyzer.extract_keywords(records)
            keyword_words = [k["keyword"] for k in keywords]
            
            # 停用词 "的" 应该被过滤
            assert "的" not in keyword_words
    
    # ============ 综合分析测试 ============
    
    class TestAnalyzeAll:
        """综合分析测试"""
        
        def test_analyze_all(self, analyzer, sample_records):
            """测试完整分析流程"""
            result = analyzer.analyze_all(sample_records)
            
            assert "total_records" in result
            assert "level_stats" in result
            assert "hourly_stats" in result
            assert "top_keywords" in result
            
            assert result["total_records"] == len(sample_records)
            assert isinstance(result["level_stats"], dict)
            assert isinstance(result["hourly_stats"], dict)
            assert isinstance(result["top_keywords"], list)
        
        def test_analyze_empty_records(self, analyzer):
            """测试空记录分析"""
            result = analyzer.analyze_all([])
            
            assert result["total_records"] == 0
            assert result["level_stats"] == {}
            assert result["hourly_stats"] == {}
            assert result["top_keywords"] == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
