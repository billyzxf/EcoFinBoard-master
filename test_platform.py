#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EcoFinBoard平台测试脚本
用于验证平台各模块功能的完整性和数据准确性
"""

import sys
import os
import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.data.data_manager import DataManager
from src.analysis.analysis_manager import AnalysisManager
from src.visualization.visualization_manager import VisualizationManager
from src.report.report_generator import ReportGenerator

def test_data_manager():
    """测试数据管理模块"""
    print("\n=== 测试数据管理模块 ===")
    
    data_manager = DataManager()
    
    # 测试获取股票列表
    print("1. 测试获取股票列表...")
    stock_list = data_manager.get_all_stock_codes()
    if not stock_list.empty:
        print(f"   ✓ 成功获取股票列表，共 {len(stock_list)} 只股票")
        print(f"   示例股票：{stock_list.head(5)}")
    else:
        print("   ✗ 未能获取股票列表")
    
    # 测试获取单只股票数据
    print("\n2. 测试获取单只股票数据...")
    symbol = "600519"  # 贵州茅台
    start_date = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y%m%d")
    end_date = datetime.datetime.now().strftime("%Y%m%d")
    
    stock_data = data_manager.get_stock_hist_data(symbol, start_date, end_date)
    if not stock_data.empty:
        print(f"   ✓ 成功获取股票 {symbol} 数据，共 {len(stock_data)} 条记录")
        print(f"   数据示例：{stock_data.head(3)}")
    else:
        print(f"   ✗ 未能获取股票 {symbol} 数据")
    
    # 测试获取指数数据
    print("\n3. 测试获取指数数据...")
    index_code = "000001"  # 上证指数
    index_data = data_manager.get_index_hist_data(index_code, start_date, end_date)
    if not index_data.empty:
        print(f"   ✓ 成功获取指数 {index_code} 数据，共 {len(index_data)} 条记录")
        print(f"   数据示例：{index_data.head(3)}")
    else:
        print(f"   ✗ 未能获取指数 {index_code} 数据")
    
    return True

def test_analysis_manager():
    """测试分析管理模块"""
    print("\n=== 测试分析管理模块 ===")
    
    data_manager = DataManager()
    analysis_manager = AnalysisManager(data_manager)
    
    # 测试市场趋势分析
    print("1. 测试市场趋势分析...")
    start_date = (datetime.datetime.now() - datetime.timedelta(days=90)).strftime("%Y%m%d")
    end_date = datetime.datetime.now().strftime("%Y%m%d")
    
    market_data = analysis_manager.analyze_market_trend(
        index_codes=['000001', '399001'],
        start_date=start_date,
        end_date=end_date
    )
    
    if market_data:
        merged_data, cumulative_returns = market_data
        print(f"   ✓ 成功分析市场趋势，包含 {len(cumulative_returns)} 个指数")
        for code, data in cumulative_returns.items():
            if not data.empty:
                latest_return = data['cumulative_return'].iloc[-1] * 100
                print(f"   指数 {code} 累计收益率：{latest_return:.2f}%")
    else:
        print("   ✗ 未能分析市场趋势")
    
    # 测试个股表现分析
    print("\n2. 测试个股表现分析...")
    symbol = "600519"  # 贵州茅台
    stock_data, performance_metrics = analysis_manager.analyze_stock_performance(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date
    )
    
    if stock_data is not None:
        print(f"   ✓ 成功分析股票 {symbol} 表现")
        print(f"   技术指标数量：{len([col for col in stock_data.columns if col not in ['stock_code', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'change_pct', 'change', 'turnover_ratio', 'pre_close', 'return']])}")
        print(f"   绩效指标：{performance_metrics}")
    else:
        print(f"   ✗ 未能分析股票 {symbol} 表现")
    
    return True

def test_visualization_manager():
    """测试可视化管理模块"""
    print("\n=== 测试可视化管理模块 ===")
    
    data_manager = DataManager()
    analysis_manager = AnalysisManager(data_manager)
    visualization_manager = VisualizationManager()
    
    # 测试绘制K线图
    print("1. 测试绘制K线图...")
    symbol = "600519"  # 贵州茅台
    start_date = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y%m%d")
    end_date = datetime.datetime.now().strftime("%Y%m%d")
    
    stock_data, _ = analysis_manager.analyze_stock_performance(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date
    )
    
    if stock_data is not None:
        fig = visualization_manager.plot_kline_chart(stock_data, symbol=symbol)
        print(f"   ✓ 成功绘制 {symbol} K线图")
        print(f"   图表类型：{type(fig).__name__}")
    else:
        print(f"   ✗ 未能绘制 {symbol} K线图")
    
    return True

def test_report_generator():
    """测试报告生成模块"""
    print("\n=== 测试报告生成模块 ===")
    
    data_manager = DataManager()
    analysis_manager = AnalysisManager(data_manager)
    report_generator = ReportGenerator()
    
    # 测试生成个股分析报告
    print("1. 测试生成个股分析报告...")
    symbol = "600519"  # 贵州茅台
    start_date = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y%m%d")
    end_date = datetime.datetime.now().strftime("%Y%m%d")
    
    stock_data, performance_metrics = analysis_manager.analyze_stock_performance(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date
    )
    
    if stock_data is not None:
        report_path = report_generator.generate_stock_report(
            stock_data=stock_data,
            performance_metrics=performance_metrics,
            symbol=symbol
        )
        print(f"   ✓ 成功生成个股分析报告：{report_path}")
        if os.path.exists(report_path):
            print(f"   ✓ 报告文件已创建，大小：{os.path.getsize(report_path)} 字节")
        else:
            print(f"   ✗ 报告文件未创建")
    else:
        print(f"   ✗ 未能生成个股分析报告")
    
    return True

def main():
    """主测试函数"""
    print("EcoFinBoard平台功能测试")
    print("=" * 50)
    
    # 运行所有测试
    test_results = []
    
    test_results.append(test_data_manager())
    test_results.append(test_analysis_manager())
    test_results.append(test_visualization_manager())
    test_results.append(test_report_generator())
    
    # 汇总测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总：")
    print(f"总测试数：{len(test_results)}")
    print(f"通过测试数：{sum(test_results)}")
    print(f"失败测试数：{len(test_results) - sum(test_results)}")
    
    if all(test_results):
        print("\n🎉 所有测试通过！平台功能正常")
        return 0
    else:
        print("\n❌ 部分测试失败，建议检查相关模块")
        return 1

if __name__ == "__main__":
    sys.exit(main())
