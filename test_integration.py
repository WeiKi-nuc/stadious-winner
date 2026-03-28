#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试
测试完整的数据处理流程
"""

import os
import json
import pytest
from pathlib import Path

from mod_processor import DataProcessor
from mod_config import PathConfig, OutputConfig
from mod_utils import FileUtils


class TestIntegration:
    """集成测试类"""

    def setup_method(self):
        """初始化测试"""
        self.processor = DataProcessor()
        self.output_dir = PathConfig.str_output_dir
        self.input_dir = PathConfig.str_input_dir
        
        self.report_path = os.path.join(self.output_dir, OutputConfig.str_report_filename)
        self.stats_path = os.path.join(self.output_dir, OutputConfig.str_stats_filename)
        self.invalid_path = os.path.join(self.output_dir, OutputConfig.str_invalid_filename)

    def teardown_method(self):
        """清理测试输出"""
        for str_path in [self.report_path, self.stats_path, self.invalid_path]:
            if os.path.exists(str_path):
                os.remove(str_path)

    def test_full_processing_flow(self):
        """测试完整的数据处理流程"""
        bool_success = self.processor.process_files()
        
        assert bool_success is True
        
        assert os.path.exists(self.report_path)
        assert os.path.exists(self.stats_path)
        
        with open(self.stats_path, 'r', encoding='utf-8') as f:
            dict_stats = json.load(f)
        
        assert "total_records" in dict_stats
        assert "level_stats" in dict_stats
        assert "hourly_stats" in dict_stats
        assert "top_keywords" in dict_stats
        
        assert dict_stats["total_records"] > 0
        assert isinstance(dict_stats["level_stats"], dict)
        assert isinstance(dict_stats["hourly_stats"], dict)
        assert isinstance(dict_stats["top_keywords"], list)
        
        with open(self.report_path, 'r', encoding='utf-8') as f:
            str_report = f.read()
        
        assert "# 日志数据分析报告" in str_report
        assert "## 1. 数据概览" in str_report
        assert "## 2. 日志级别统计" in str_report

    def test_output_file_formats(self):
        """测试输出文件格式"""
        self.processor.process_files()
        
        with open(self.stats_path, 'r', encoding='utf-8') as f:
            try:
                dict_stats = json.load(f)
                assert isinstance(dict_stats, dict)
            except json.JSONDecodeError:
                pytest.fail("统计文件不是有效的JSON格式")
        
        with open(self.report_path, 'r', encoding='utf-8') as f:
            str_report = f.read()
            assert len(str_report) > 0
            assert "日志数据分析报告" in str_report

    def test_level_stats_calculation(self):
        """测试级别统计计算的正确性"""
        self.processor.process_files()
        
        with open(self.stats_path, 'r', encoding='utf-8') as f:
            dict_stats = json.load(f)
        
        dict_levels = dict_stats.get("level_stats", {})
        int_total = dict_stats.get("total_records", 0)
        
        if dict_levels:
            int_sum = sum(dict_levels.values())
            assert int_sum == int_total

    def test_invalid_records_handling(self):
        """测试无效记录处理"""
        self.processor.process_files()
        
        if os.path.exists(self.invalid_path):
            with open(self.invalid_path, 'r', encoding='utf-8') as f:
                lst_invalid = json.load(f)
            
            for dict_record in lst_invalid:
                assert "line" in dict_record
                assert "original" in dict_record
                assert "errors" in dict_record

    def test_directory_creation(self):
        """测试目录创建功能"""
        assert FileUtils.ensure_directories() is True
        
        assert os.path.exists(self.input_dir)
        assert os.path.exists(self.output_dir)
        assert os.path.exists(PathConfig.str_log_dir)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
