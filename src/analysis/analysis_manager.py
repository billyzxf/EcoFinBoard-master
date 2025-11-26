import pandas as pd
import numpy as np
from src.data.data_utils import DataUtils

class AnalysisManager:
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.data_utils = DataUtils()
    
    def analyze_market_trend(self, index_codes=['000001', '399001', '399006'], start_date=None, end_date=None):
        """分析市场趋势"""
        index_data = []
        for code in index_codes:
            df = self.data_manager.get_index_hist_data(code, start_date, end_date)
            if not df.empty:
                df = self.data_utils.preprocess_data(df)
                index_data.append(df)
        
        if not index_data:
            return None
        
        # 合并指数数据
        merged_data = pd.concat(index_data, ignore_index=True)
        
        # 计算指数累计收益率
        cumulative_returns = {}
        for code in index_codes:
            code_data = merged_data[merged_data['index_code'] == code].copy()
            if len(code_data) > 0:
                code_data['cumulative_return'] = (code_data['change_pct'] / 100 + 1).cumprod() - 1
                cumulative_returns[code] = code_data[['trade_date', 'cumulative_return']]
        
        return merged_data, cumulative_returns
    
    def analyze_sector_performance(self, start_date=None, end_date=None):
        """分析行业板块表现"""
        # 获取所有股票代码
        stock_list = self.data_manager.get_all_stock_codes()
        if stock_list.empty:
            return None
        
        # 批量获取股票数据（这里只取前50只股票作为示例）
        symbols = stock_list['stock_code'].head(50).tolist()
        stock_data_list = []
        
        for symbol in symbols:
            df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
            if not df.empty:
                stock_data_list.append(df)
        
        if not stock_data_list:
            return None
        
        # 合并股票数据
        merged_stock_data = pd.concat(stock_data_list, ignore_index=True)
        merged_stock_data = self.data_utils.preprocess_data(merged_stock_data)
        
        # 这里简化处理，实际应该获取真实的行业分类数据
        # 临时生成行业信息
        sector_info = stock_list.head(50).copy()
        sectors = ['金融', '科技', '医药', '消费', '地产', '能源', '化工', '制造']
        sector_info['sector'] = np.random.choice(sectors, size=len(sector_info))
        
        # 计算行业表现
        sector_perf, sector_cumulative = self.data_utils.calculate_sector_performance(merged_stock_data, sector_info)
        
        return sector_perf, sector_cumulative
    
    def analyze_stock_performance(self, symbol, start_date=None, end_date=None):
        """分析个股表现"""
        # 获取股票历史数据
        df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
        if df.empty:
            return None
        
        # 数据预处理
        df = self.data_utils.preprocess_data(df)
        
        # 计算技术指标
        df = self.data_utils.calculate_technical_indicators(df)
        
        # 计算收益率
        df['return'] = df['close'].pct_change()
        
        # 计算绩效指标
        returns = df['return'].dropna()
        performance_metrics = self.data_utils.calculate_performance_metrics(returns)
        
        return df, performance_metrics
    
    def analyze_market_breadth(self, start_date=None, end_date=None):
        """分析市场广度"""
        # 获取所有股票代码
        stock_list = self.data_manager.get_all_stock_codes()
        if stock_list.empty:
            return None
        
        # 批量获取股票数据（这里只取前100只股票作为示例）
        symbols = stock_list['stock_code'].head(100).tolist()
        stock_data_list = []
        
        for symbol in symbols:
            df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
            if not df.empty:
                stock_data_list.append(df)
        
        if not stock_data_list:
            return None
        
        # 合并股票数据
        merged_stock_data = pd.concat(stock_data_list, ignore_index=True)
        merged_stock_data = self.data_utils.preprocess_data(merged_stock_data)
        
        # 计算每天的涨跌家数
        market_breadth = merged_stock_data.groupby('trade_date').agg(
            advancers=('change_pct', lambda x: (x > 0).sum()),
            decliners=('change_pct', lambda x: (x < 0).sum()),
            unchanged=('change_pct', lambda x: (x == 0).sum())
        ).reset_index()
        
        # 计算涨跌比率
        market_breadth['adv_dec_ratio'] = market_breadth['advancers'] / market_breadth['decliners'].replace(0, 1)
        
        return market_breadth
    
    def analyze_top_performers(self, n=10, period='1M', start_date=None, end_date=None):
        """分析表现最好的股票"""
        # 获取所有股票代码
        stock_list = self.data_manager.get_all_stock_codes()
        if stock_list.empty:
            return None
        
        # 批量获取股票数据（这里只取前100只股票作为示例）
        symbols = stock_list['stock_code'].head(100).tolist()
        stock_data_list = []
        
        for symbol in symbols:
            df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
            if not df.empty:
                stock_data_list.append(df)
        
        if not stock_data_list:
            return None
        
        # 合并股票数据
        merged_stock_data = pd.concat(stock_data_list, ignore_index=True)
        merged_stock_data = self.data_utils.preprocess_data(merged_stock_data)
        
        # 获取表现最好的股票
        top_performers = self.data_utils.get_top_performers(merged_stock_data, n, period)
        
        # 合并股票名称
        top_performers = top_performers.reset_index().rename(columns={0: 'return'})
        top_performers = pd.merge(top_performers, stock_list, on='stock_code', how='left')
        
        return top_performers
    
    def analyze_volatility(self, symbol, start_date=None, end_date=None, window=20):
        """分析股票波动率"""
        # 获取股票历史数据
        df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
        if df.empty:
            return None
        
        # 数据预处理
        df = self.data_utils.preprocess_data(df)
        
        # 计算收益率
        df['return'] = df['close'].pct_change()
        
        # 计算滚动波动率
        df['volatility'] = df['return'].rolling(window=window).std() * np.sqrt(252)
        
        return df[['trade_date', 'volatility']]
    
    def analyze_liquidity(self, symbol, start_date=None, end_date=None):
        """分析股票流动性"""
        # 获取股票历史数据
        df = self.data_manager.get_stock_hist_data(symbol, start_date, end_date)
        if df.empty:
            return None
        
        # 数据预处理
        df = self.data_utils.preprocess_data(df)
        
        # 计算换手率和成交额
        df['liquidity_score'] = df['turnover_ratio'] * df['amount'] / 1000000
        
        return df[['trade_date', 'turnover_ratio', 'amount', 'liquidity_score']]
