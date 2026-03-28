#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理模块单元测试
测试 DataProcessor 和 ReportGenerator 类
"""

import os
import json
import tempfile
import pytest
from mod_processor import DataProcessor, ReportGenerator
from mod_config import PathConfig


class TestReportGenerator:
    """ReportGenerator 测试类"""
    
    @pytest.fixture
    def sample_stats(self):
        """示例统计数据"""
        return {
            "total_records": 10,
            "level_stats": {
                "INFO": 5,
                "DEBUG": 2,
                "WARN": 2,
                "ERROR": 1
            },
            "hourly_stats": {
                "08:00-09:00": 3,
                "09:00-10:00": 4,
                "10:00-11:00": 3
            },
            "top_keywords": [
                {"keyword": "系统", "count": 5},
                {"keyword": "用户", "count": 3},
                {"keyword": "数据库", "count": 2}
            ]
        }
    
    @pytest.fixture
    def sample_invalid_records(self):
        """示例无效记录"""
        return [
            {
                "line": 3,
                "original": {"timestamp": "invalid", "level": "INFO", "content": "test"},
                "errors": ["无法解析时间戳格式: invalid"]
            }
        ]
    
    def test_generate_markdown_report(self, sample_stats, sample_invalid_records):
        """测试 Markdown 报告生成"""
        report = ReportGenerator.generate_markdown_report(sample_stats, sample_invalid_records)
        
        assert isinstance(report, str)
        assert "# 日志数据分析报告" in report
        assert "## 1. 数据概览" in report
        assert "## 2. 日志级别统计" in report
        assert "## 3. 按小时统计" in report
        assert "## 4. 高频关键词" in report
        
        # 检查统计数据
        assert "总记录数" in report
        assert "INFO" in report
        assert "系统" in report
    
    def test_generate_markdown_no_invalid(self, sample_stats):
        """测试无无效记录时的报告"""
        report = ReportGenerator.generate_markdown_report(sample_stats, [])
        
        assert "# 日志数据分析报告" in report
        # 无效记录摘要部分不应该出现
        assert "无效记录摘要" not in report
    
    def test_generate_json_stats(self, sample_stats):
        """测试 JSON 统计数据生成"""
        json_str = ReportGenerator.generate_json_stats(sample_stats)
        
        assert isinstance(json_str, str)
        
        # 验证 JSON 可解析
        parsed = json.loads(json_str)
        assert parsed["total_records"] == 10
        assert parsed["level_stats"]["INFO"] == 5
    
    def test_generate_invalid_records_json(self, sample_invalid_records):
        """测试无效记录 JSON 生成"""
        json_str = ReportGenerator.generate_invalid_records_json(sample_invalid_records)
        
        assert isinstance(json_str, str)
        
        parsed = json.loads(json_str)
        assert len(parsed) == 1
        assert parsed[0]["line"] == 3


class TestDataProcessor:
    """DataProcessor 测试类"""
    
    @pytest.fixture
    def processor(self):
        """创建处理器实例"""
        return DataProcessor()
    
    @pytest.fixture
    def temp_input_dir(self):
        """创建临时输入目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_dir = os.path.join(tmpdir, "input")
            os.makedirs(input_dir)
            yield input_dir
    
    @pytest.fixture
    def temp_output_dir(self):
        """创建临时输出目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output")
            os.makedirs(output_dir)
            yield output_dir
    
    def test_processor_initialization(self, processor):
        """测试处理器初始化"""
        assert processor.obj_validator is not None
        assert processor.obj_analyzer is not None
    
    def test_process_empty_directory(self, processor, temp_input_dir, temp_output_dir, monkeypatch):
        """测试处理空目录"""
        # 使用临时目录
        monkeypatch.setattr(PathConfig, "str_input_dir", temp_input_dir)
        monkeypatch.setattr(PathConfig, "str_output_dir", temp_output_dir)
        
        result = processor.process_files()
        assert result is False


class TestIntegration:
    """集成测试"""
    
    def test_full_workflow_with_valid_data(self, tmp_path, monkeypatch):
        """测试完整工作流程 - 有效数据"""
        # 创建临时目录
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        output_dir.mkdir()
        
        # 创建测试 CSV 文件
        csv_content = """timestamp,level,content
2024-03-18T08:00:00,INFO,系统启动成功
2024-03-18T09:00:00,DEBUG,调试信息
2024-03-18T10:00:00,ERROR,错误信息
"""
        csv_file = input_dir / "test.csv"
        csv_file.write_text(csv_content, encoding='utf-8')
        
        # 修改配置路径
        monkeypatch.setattr(PathConfig, "str_input_dir", str(input_dir))
        monkeypatch.setattr(PathConfig, "str_output_dir", str(output_dir))
        
        # 执行处理
        processor = DataProcessor()
        result = processor.process_files()
        
        assert result is True
        
        # 验证输出文件
        assert (output_dir / "analysis_report.md").exists()
        assert (output_dir / "summary_stats.json").exists()
    
    def test_full_workflow_with_invalid_data(self, tmp_path, monkeypatch):
        """测试完整工作流程 - 包含无效数据"""
        # 创建临时目录
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        output_dir.mkdir()
        
        # 创建包含无效数据的 CSV 文件
        csv_content = """timestamp,level,content
2024-03-18T08:00:00,INFO,有效记录
invalid_timestamp,INFO,无效时间戳
2024-03-18T09:00:00,INVALID_LEVEL,无效级别
2024-03-18T10:00:00,ERROR,
"""
        csv_file = input_dir / "test.csv"
        csv_file.write_text(csv_content, encoding='utf-8')
        
        # 修改配置路径
        monkeypatch.setattr(PathConfig, "str_input_dir", str(input_dir))
        monkeypatch.setattr(PathConfig, "str_output_dir", str(output_dir))
        
        # 执行处理
        processor = DataProcessor()
        result = processor.process_files()
        
        assert result is True
        
        # 验证输出文件
        assert (output_dir / "analysis_report.md").exists()
        assert (output_dir / "summary_stats.json").exists()
        assert (output_dir / "invalid_records.json").exists()
        
        # 验证无效记录文件内容
        with open(output_dir / "invalid_records.json", 'r', encoding='utf-8') as f:
            invalid_records = json.load(f)
        assert len(invalid_records) > 0
    
    def test_full_workflow_with_json_file(self, tmp_path, monkeypatch):
        """测试完整工作流程 - JSON 文件"""
        # 创建临时目录
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir()
        output_dir.mkdir()
        
        # 创建测试 JSON 文件
        json_data = {
            "data": [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "记录1"},
                {"timestamp": "2024-03-18T09:00:00", "level": "WARN", "content": "记录2"},
            ]
        }
        json_file = input_dir / "test.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f)
        
        # 修改配置路径
        monkeypatch.setattr(PathConfig, "str_input_dir", str(input_dir))
        monkeypatch.setattr(PathConfig, "str_output_dir", str(output_dir))
        
        # 执行处理
        processor = DataProcessor()
        result = processor.process_files()
        
        assert result is True
        
        # 验证输出文件
        assert (output_dir / "analysis_report.md").exists()
        assert (output_dir / "summary_stats.json").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
