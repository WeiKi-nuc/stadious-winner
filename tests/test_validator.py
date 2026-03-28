#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据校验模块单元测试
测试 LogValidator 类的各项功能
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mod_validator import LogValidator


class TestTimestampValidation:
    """时间戳校验测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_validator = LogValidator()
    
    def test_valid_iso8601_with_z(self):
        """测试有效的 ISO8601 格式（带 Z）"""
        str_timestamp = "2024-01-15T10:30:00Z"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_normalized == "2024-01-15T10:30:00"
        assert str_error is None
    
    def test_valid_iso8601_with_timezone(self):
        """测试有效的 ISO8601 格式（带时区）"""
        str_timestamp = "2024-01-15T10:30:00+08:00"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_error is None
    
    def test_valid_iso8601_with_milliseconds(self):
        """测试有效的 ISO8601 格式（带毫秒）"""
        str_timestamp = "2024-01-15T10:30:00.123Z"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_error is None
    
    def test_valid_common_format_1(self):
        """测试常见格式：YYYY-MM-DD HH:MM:SS"""
        str_timestamp = "2024-01-01 12:00:00"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_normalized == "2024-01-01T12:00:00"
        assert str_error is None
    
    def test_valid_common_format_2(self):
        """测试常见格式：YYYY/MM/DD HH:MM:SS"""
        str_timestamp = "2024/01/01 12:00:00"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_error is None
    
    def test_valid_common_format_3(self):
        """测试常见格式：DD/MM/YYYY HH:MM:SS"""
        str_timestamp = "01/01/2024 12:00:00"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is True
        assert str_error is None
    
    def test_invalid_format(self):
        """测试无效格式"""
        str_timestamp = "invalid-timestamp"
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(str_timestamp)
        
        assert bool_valid is False
        assert str_normalized is None
        assert "无法解析时间戳格式" in str_error
    
    def test_empty_timestamp(self):
        """测试空时间戳"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp("")
        
        assert bool_valid is False
        assert str_normalized is None
        assert "时间戳为空" in str_error
    
    def test_none_timestamp(self):
        """测试 None 时间戳"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp(None)
        
        assert bool_valid is False
        assert str_normalized is None
        assert "时间戳为空" in str_error
    
    def test_whitespace_timestamp(self):
        """测试纯空格时间戳"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_timestamp("   ")
        
        assert bool_valid is False
        assert str_normalized is None


class TestLevelValidation:
    """日志级别校验测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_validator = LogValidator()
    
    def test_valid_level_debug(self):
        """测试有效级别：DEBUG"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("DEBUG")
        
        assert bool_valid is True
        assert str_normalized == "DEBUG"
        assert str_error is None
    
    def test_valid_level_info(self):
        """测试有效级别：INFO"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("INFO")
        
        assert bool_valid is True
        assert str_normalized == "INFO"
        assert str_error is None
    
    def test_valid_level_warn(self):
        """测试有效级别：WARN"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("WARN")
        
        assert bool_valid is True
        assert str_normalized == "WARN"
        assert str_error is None
    
    def test_valid_level_error(self):
        """测试有效级别：ERROR"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("ERROR")
        
        assert bool_valid is True
        assert str_normalized == "ERROR"
        assert str_error is None
    
    def test_valid_level_fatal(self):
        """测试有效级别：FATAL"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("FATAL")
        
        assert bool_valid is True
        assert str_normalized == "FATAL"
        assert str_error is None
    
    def test_level_case_insensitive_lower(self):
        """测试小写级别"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("debug")
        
        assert bool_valid is True
        assert str_normalized == "DEBUG"
        assert str_error is None
    
    def test_level_case_insensitive_mixed(self):
        """测试大小写混合"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("InFo")
        
        assert bool_valid is True
        assert str_normalized == "INFO"
        assert str_error is None
    
    def test_level_with_whitespace(self):
        """测试带空格的级别"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("  DEBUG  ")
        
        assert bool_valid is True
        assert str_normalized == "DEBUG"
        assert str_error is None
    
    def test_invalid_level(self):
        """测试无效级别"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("INVALID")
        
        assert bool_valid is False
        assert str_normalized is None
        assert "无效的日志级别" in str_error
    
    def test_empty_level(self):
        """测试空级别"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level("")
        
        assert bool_valid is False
        assert str_normalized is None
        assert "日志级别为空" in str_error
    
    def test_none_level(self):
        """测试 None 级别"""
        bool_valid, str_normalized, str_error = self.obj_validator.validate_level(None)
        
        assert bool_valid is False
        assert str_normalized is None
        assert "日志级别为空" in str_error


class TestContentValidation:
    """内容校验测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_validator = LogValidator()
    
    def test_valid_content(self):
        """测试正常内容"""
        str_content = "这是一条正常的日志内容"
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(str_content)
        
        assert bool_valid is True
        assert str_cleaned == str_content
        assert str_error is None
    
    def test_content_with_special_chars(self):
        """测试包含特殊字符的内容"""
        str_content = "日志内容@#$%包含特殊字符"
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(str_content)
        
        assert bool_valid is True
        assert "@" not in str_cleaned
        assert "#" not in str_cleaned
        assert "$" not in str_cleaned
        assert "%" not in str_cleaned
        assert str_error is None
    
    def test_content_with_english(self):
        """测试英文内容"""
        str_content = "This is an English log message"
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(str_content)
        
        assert bool_valid is True
        assert str_cleaned == str_content
        assert str_error is None
    
    def test_content_with_mixed_language(self):
        """测试中英文混合内容"""
        str_content = "System started 系统启动成功"
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(str_content)
        
        assert bool_valid is True
        assert str_error is None
    
    def test_empty_content(self):
        """测试空内容"""
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content("")
        
        assert bool_valid is False
        assert str_cleaned is None
        assert "日志内容为空" in str_error
    
    def test_whitespace_content(self):
        """测试纯空格内容"""
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content("   ")
        
        assert bool_valid is False
        assert str_cleaned is None
        assert "日志内容为空" in str_error
    
    def test_none_content(self):
        """测试 None 内容"""
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(None)
        
        assert bool_valid is False
        assert str_cleaned is None
        assert "日志内容为空" in str_error
    
    def test_content_with_numbers(self):
        """测试包含数字的内容"""
        str_content = "处理了 12345 条记录"
        bool_valid, str_cleaned, str_error = self.obj_validator.validate_content(str_content)
        
        assert bool_valid is True
        assert "12345" in str_cleaned
        assert str_error is None


class TestRecordValidation:
    """记录校验测试类"""
    
    def setup_method(self):
        """每个测试方法前初始化"""
        self.obj_validator = LogValidator()
    
    def test_valid_record(self):
        """测试有效记录"""
        dict_record = {
            'timestamp': '2024-01-01 12:00:00',
            'level': 'INFO',
            'content': '系统启动成功'
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is True
        assert dict_cleaned['timestamp'] == '2024-01-01T12:00:00'
        assert dict_cleaned['level'] == 'INFO'
        assert dict_cleaned['content'] == '系统启动成功'
        assert lst_errors is None
    
    def test_record_missing_timestamp(self):
        """测试缺少时间戳字段"""
        dict_record = {
            'level': 'INFO',
            'content': '系统启动成功'
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is False
        assert "缺少timestamp字段" in lst_errors
    
    def test_record_missing_level(self):
        """测试缺少级别字段"""
        dict_record = {
            'timestamp': '2024-01-01 12:00:00',
            'content': '系统启动成功'
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is False
        assert "缺少level字段" in lst_errors
    
    def test_record_missing_content(self):
        """测试缺少内容字段"""
        dict_record = {
            'timestamp': '2024-01-01 12:00:00',
            'level': 'INFO'
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is False
        assert "缺少content字段" in lst_errors
    
    def test_record_multiple_errors(self):
        """测试多个错误"""
        dict_record = {
            'timestamp': 'invalid',
            'level': 'INVALID',
            'content': ''
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is False
        assert len(lst_errors) >= 2
    
    def test_record_with_special_chars_in_content(self):
        """测试内容包含特殊字符的记录"""
        dict_record = {
            'timestamp': '2024-01-01 12:00:00',
            'level': 'ERROR',
            'content': '错误信息@#$：连接失败'
        }
        bool_valid, dict_cleaned, lst_errors = self.obj_validator.validate_record(dict_record)
        
        assert bool_valid is True
        assert '@' not in dict_cleaned['content']
        assert '#' not in dict_cleaned['content']
        assert '$' not in dict_cleaned['content']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
