#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI 测试接口服务
提供日志数据处理相关的测试接口
"""

import os
import json
import tempfile
from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse

from mod_validator import LogValidator
from mod_analyzer import DataAnalyzer
from mod_processor import DataProcessor, ReportGenerator
from mod_config import PathConfig, OutputConfig
from mod_utils import FileUtils


app = FastAPI(
    title="日志数据处理测试 API",
    description="提供日志数据校验、分析、处理等功能的测试接口",
    version="1.0.0"
)


# ============ 数据模型定义 ============

class LogRecord(BaseModel):
    """单条日志记录模型"""
    timestamp: str = Field(..., description="时间戳")
    level: str = Field(..., description="日志级别")
    content: str = Field(..., description="日志内容")


class ValidateRecordRequest(BaseModel):
    """校验单条记录请求"""
    timestamp: str = Field(..., description="时间戳")
    level: str = Field(..., description="日志级别")
    content: str = Field(..., description="日志内容")


class ValidateRecordResponse(BaseModel):
    """校验单条记录响应"""
    valid: bool = Field(..., description="是否有效")
    cleaned_data: Optional[Dict[str, Any]] = Field(None, description="清洗后的数据")
    errors: Optional[List[str]] = Field(None, description="错误信息列表")


class ValidateFileResponse(BaseModel):
    """校验文件响应"""
    valid_count: int = Field(..., description="有效记录数")
    invalid_count: int = Field(..., description="无效记录数")
    total_count: int = Field(..., description="总记录数")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="错误详情")


class AnalyzeRequest(BaseModel):
    """分析请求"""
    records: List[LogRecord] = Field(..., description="日志记录列表")


class AnalyzeResponse(BaseModel):
    """分析响应"""
    total_records: int = Field(..., description="总记录数")
    level_stats: Dict[str, int] = Field(..., description="级别统计")
    hourly_stats: Dict[str, int] = Field(..., description="小时统计")
    top_keywords: List[Dict[str, Any]] = Field(..., description="高频关键词")


class ProcessResponse(BaseModel):
    """处理响应"""
    success: bool = Field(..., description="是否成功")
    report_path: Optional[str] = Field(None, description="报告文件路径")
    stats_path: Optional[str] = Field(None, description="统计数据路径")
    message: str = Field(..., description="处理结果消息")


class StatsResponse(BaseModel):
    """统计数据响应"""
    stats: Dict[str, Any] = Field(..., description="统计结果")


# ============ API 端点 ============

@app.get("/")
async def root():
    """根路径 - API 信息"""
    return {
        "message": "日志数据处理测试 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.post("/api/validate/record", response_model=ValidateRecordResponse)
async def validate_record(request: ValidateRecordRequest):
    """
    校验单条日志记录
    
    - 校验时间戳格式
    - 校验日志级别
    - 校验并清洗日志内容
    """
    validator = LogValidator()
    
    record = {
        "timestamp": request.timestamp,
        "level": request.level,
        "content": request.content
    }
    
    is_valid, cleaned_data, errors = validator.validate_record(record)
    
    return ValidateRecordResponse(
        valid=is_valid,
        cleaned_data=cleaned_data if is_valid else None,
        errors=errors if errors else None
    )


@app.post("/api/validate/file", response_model=ValidateFileResponse)
async def validate_file(file: UploadFile = File(...)):
    """
    校验上传的日志文件
    
    支持 CSV 和 JSON 格式文件
    """
    # 检查文件格式
    filename = file.filename.lower()
    if not (filename.endswith('.csv') or filename.endswith('.json')):
        raise HTTPException(
            status_code=400,
            detail="仅支持 CSV 或 JSON 格式的文件"
        )
    
    # 保存上传的文件到临时目录
    suffix = '.csv' if filename.endswith('.csv') else '.json'
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, mode='wb') as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        validator = LogValidator()
        valid_records, invalid_records = validator.validate_file(tmp_path)
        
        errors = []
        for invalid in invalid_records:
            errors.append({
                "line": invalid.get("line"),
                "original": invalid.get("original"),
                "errors": invalid.get("errors", [])
            })
        
        return ValidateFileResponse(
            valid_count=len(valid_records),
            invalid_count=len(invalid_records),
            total_count=len(valid_records) + len(invalid_records),
            errors=errors
        )
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_logs(request: AnalyzeRequest):
    """
    分析日志数据
    
    - 按日志级别统计数量
    - 按小时统计日志产生频次
    - 提取高频关键词
    """
    analyzer = DataAnalyzer()
    
    # 转换请求数据为字典列表
    records = [
        {
            "timestamp": r.timestamp,
            "level": r.level,
            "content": r.content
        }
        for r in request.records
    ]
    
    result = analyzer.analyze_all(records)
    
    return AnalyzeResponse(
        total_records=result["total_records"],
        level_stats=result["level_stats"],
        hourly_stats=result["hourly_stats"],
        top_keywords=result["top_keywords"]
    )


@app.post("/api/process", response_model=ProcessResponse)
async def process_logs():
    """
    执行完整处理流程
    
    触发数据处理流程，生成报告和统计数据
    """
    processor = DataProcessor()
    success = processor.process_files()
    
    if success:
        report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
        stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
        
        return ProcessResponse(
            success=True,
            report_path=report_path,
            stats_path=stats_path,
            message="数据处理完成，报告已生成"
        )
    else:
        return ProcessResponse(
            success=False,
            message="数据处理失败，请检查输入目录和日志文件"
        )


@app.get("/api/report", response_class=PlainTextResponse)
async def get_report():
    """
    获取分析报告
    
    返回 Markdown 格式的分析报告
    """
    report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
    
    if not os.path.exists(report_path):
        raise HTTPException(
            status_code=404,
            detail="报告文件不存在，请先执行处理流程"
        )
    
    with open(report_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return content


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """
    获取统计数据
    
    返回 JSON 格式的统计结果
    """
    stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
    
    if not os.path.exists(stats_path):
        raise HTTPException(
            status_code=404,
            detail="统计文件不存在，请先执行处理流程"
        )
    
    with open(stats_path, 'r', encoding='utf-8') as f:
        stats = json.load(f)
    
    return StatsResponse(stats=stats)


# ============ 健康检查 ============

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "validator": "ok",
            "analyzer": "ok",
            "processor": "ok"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
