#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI 测试接口服务
提供日志数据处理的测试接口
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
import json

from mod_validator import LogValidator
from mod_analyzer import DataAnalyzer
from mod_processor import DataProcessor, ReportGenerator
from mod_config import PathConfig, OutputConfig
from mod_utils import FileUtils


app = FastAPI(title="日志数据处理测试API", version="1.0.0")


class LogRecord(BaseModel):
    timestamp: str
    level: str
    content: str


class ValidationResult(BaseModel):
    valid: bool
    cleaned_data: Optional[Dict] = None
    errors: Optional[List[str]] = None


class FileValidationResult(BaseModel):
    valid_count: int
    invalid_count: int
    invalid_details: Optional[List[Dict]] = None


class AnalysisResult(BaseModel):
    total_records: int
    level_stats: Dict[str, int]
    hourly_stats: Dict[str, int]
    top_keywords: List[Dict[str, str | int]]


obj_validator = LogValidator()
obj_analyzer = DataAnalyzer()
obj_processor = DataProcessor()


@app.post("/api/validate/record", response_model=ValidationResult, summary="校验单条日志记录")
async def validate_single_record(record: LogRecord):
    """
    校验单条日志记录
    - **timestamp**: 时间戳
    - **level**: 日志级别
    - **content**: 日志内容
    """
    dict_record = {
        "timestamp": record.timestamp,
        "level": record.level,
        "content": record.content
    }
    
    bool_valid, dict_cleaned, lst_errors = obj_validator.validate_record(dict_record)
    
    return {
        "valid": bool_valid,
        "cleaned_data": dict_cleaned if bool_valid else None,
        "errors": lst_errors if not bool_valid else None
    }


@app.post("/api/validate/file", response_model=FileValidationResult, summary="校验上传的日志文件")
async def validate_log_file(file: UploadFile = File(..., description="CSV或JSON格式的日志文件")):
    """
    校验上传的日志文件（CSV或JSON格式）
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="未选择文件")
    
    str_ext = os.path.splitext(file.filename)[1].lower()
    if str_ext not in ['.csv', '.json']:
        raise HTTPException(status_code=400, detail="不支持的文件格式，仅支持CSV和JSON")
    
    str_temp_path = os.path.join(PathConfig.str_input_dir, f"temp_{file.filename}")
    
    try:
        contents = await file.read()
        with open(str_temp_path, "wb") as f:
            f.write(contents)
        
        lst_valid, lst_invalid = obj_validator.validate_file(str_temp_path)
        
        if os.path.exists(str_temp_path):
            os.remove(str_temp_path)
        
        return {
            "valid_count": len(lst_valid),
            "invalid_count": len(lst_invalid),
            "invalid_details": lst_invalid if lst_invalid else None
        }
    
    except Exception as e:
        if os.path.exists(str_temp_path):
            os.remove(str_temp_path)
        raise HTTPException(status_code=500, detail=f"文件处理失败: {str(e)}")


@app.post("/api/analyze", response_model=AnalysisResult, summary="分析日志数据")
async def analyze_logs(records: List[LogRecord]):
    """
    分析日志数据，返回级别统计、小时统计和高频关键词
    """
    lst_records = [
        {
            "timestamp": record.timestamp,
            "level": record.level,
            "content": record.content
        }
        for record in records
    ]
    
    dict_result = obj_analyzer.analyze_all(lst_records)
    
    return dict_result


@app.post("/api/process", summary="执行完整处理流程")
async def process_logs():
    """
    触发完整的数据处理流程
    读取输入目录中的所有文件，执行校验、分析并生成报告
    """
    try:
        bool_success = obj_processor.process_files()
        
        if bool_success:
            str_report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
            str_stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
            
            return {
                "success": True,
                "message": "处理完成",
                "report_path": str_report_path,
                "stats_path": str_stats_path
            }
        else:
            raise HTTPException(status_code=500, detail="处理失败")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@app.get("/api/report", summary="获取分析报告")
async def get_report():
    """
    获取Markdown格式的分析报告
    """
    str_report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
    
    if not os.path.exists(str_report_path):
        raise HTTPException(status_code=404, detail="报告文件不存在，请先执行处理流程")
    
    str_content = FileUtils.read_legacy_file(str_report_path)
    if str_content is None:
        raise HTTPException(status_code=500, detail="读取报告文件失败")
    
    return {"report": str_content}


@app.get("/api/stats", summary="获取统计数据")
async def get_stats():
    """
    获取JSON格式的统计结果
    """
    str_stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
    
    if not os.path.exists(str_stats_path):
        raise HTTPException(status_code=404, detail="统计文件不存在，请先执行处理流程")
    
    try:
        with open(str_stats_path, 'r', encoding='utf-8') as f:
            dict_stats = json.load(f)
        return dict_stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取统计文件失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
