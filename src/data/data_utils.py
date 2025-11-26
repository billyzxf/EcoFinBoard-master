import pandas as pd
import numpy as np

# 尝试导入TA-Lib，如果失败则使用备选方案
try:
    import talib as ta
    TA_LIB_AVAILABLE = True
except ImportError:
    TA_LIB_AVAILABLE = False
    print("警告：TA-Lib未安装，部分技术指标计算将不可用")

class DataUtils:
    @staticmethod
    def calculate_technical_indicators(df):
        """计算常用技术指标"""
        df = df.copy()
        
        if TA_LIB_AVAILABLE:
            # 移动平均线
            df['MA5'] = ta.SMA(df['close'], timeperiod=5)
            df['MA10'] = ta.SMA(df['close'], timeperiod=10)
            df['MA20'] = ta.SMA(df['close'], timeperiod=20)
            df['MA60'] = ta.SMA(df['close'], timeperiod=60)
            
            # MACD
            df['MACD'], df['MACD_signal'], df['MACD_hist'] = ta.MACD(df['close'])
            
            # RSI
            df['RSI'] = ta.RSI(df['close'], timeperiod=14)
            
            # KDJ
            high = df['high'].values
            low = df['low'].values
            close = df['close'].values
            df['K'], df['D'] = ta.STOCH(high, low, close)
            df['J'] = 3 * df['K'] - 2 * df['D']
            
            # 布林带
            df['BB_upper'], df['BB_middle'], df['BB_lower'] = ta.BBANDS(df['close'])
            
            # 成交量指标
            df['VOL_MA5'] = ta.SMA(df['volume'], timeperiod=5)
            df['VOL_MA10'] = ta.SMA(df['volume'], timeperiod=10)
        else:
            # TA-Lib不可用时，使用pandas计算简单指标
            df['MA5'] = df['close'].rolling(window=5).mean()
            df['MA10'] = df['close'].rolling(window=10).mean()
            df['MA20'] = df['close'].rolling(window=20).mean()
            df['MA60'] = df['close'].rolling(window=60).mean()
            
            df['VOL_MA5'] = df['volume'].rolling(window=5).mean()
            df['VOL_MA10'] = df['volume'].rolling(window=10).mean()
        
        return df
    
    @staticmethod
    def calculate_performance_metrics(returns):
        """计算绩效指标"""
        if len(returns) == 0:
            return {}
        
        total_return = (returns + 1).prod() - 1
        annual_return = (returns + 1).prod() ** (252 / len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        sharpe_ratio = annual_return / volatility if volatility != 0 else 0
        
        # 最大回撤
        cumulative_returns = (returns + 1).cumprod()
        peak = cumulative_returns.expanding(min_periods=1).max()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()
        
        # 胜率
        winning_trades = returns[returns > 0]
        win_rate = len(winning_trades) / len(returns) if len(returns) > 0 else 0
        
        return {
            '总收益率': total_return,
            '年化收益率': annual_return,
            '年化波动率': volatility,
            '夏普比率': sharpe_ratio,
            '最大回撤': max_drawdown,
            '胜率': win_rate
        }
    
    @staticmethod
    def preprocess_data(df):
        """数据预处理"""
        df = df.copy()
        # 转换日期格式
        df['trade_date'] = pd.to_datetime(df['trade_date'])
        # 按日期排序
        df = df.sort_values('trade_date')
        # 重置索引
        df = df.reset_index(drop=True)
        return df
    
    @staticmethod
    def calculate_sector_performance(stock_data, sector_info):
        """计算行业板块表现"""
        # 合并股票数据和行业信息
        merged_df = pd.merge(stock_data, sector_info, on='stock_code')
        
        # 计算每个行业的平均涨跌幅
        sector_perf = merged_df.groupby(['sector', 'trade_date'])['change_pct'].mean().reset_index()
        
        # 计算行业累计收益率
        sector_cumulative = sector_perf.pivot(index='trade_date', columns='sector', values='change_pct')
        sector_cumulative = (sector_cumulative / 100 + 1).cumprod() - 1
        
        return sector_perf, sector_cumulative
    
    @staticmethod
    def get_top_performers(stock_data, n=10, period='1M'):
        """获取表现最好的股票"""
        # 根据时间周期筛选数据
        if period == '1M':
            # 最近一个月
            end_date = stock_data['trade_date'].max()
            start_date = end_date - pd.Timedelta(days=30)
            filtered_df = stock_data[stock_data['trade_date'] >= start_date]
        elif period == '3M':
            # 最近三个月
            end_date = stock_data['trade_date'].max()
            start_date = end_date - pd.Timedelta(days=90)
            filtered_df = stock_data[stock_data['trade_date'] >= start_date]
        elif period == '1Y':
            # 最近一年
            end_date = stock_data['trade_date'].max()
            start_date = end_date - pd.Timedelta(days=365)
            filtered_df = stock_data[stock_data['trade_date'] >= start_date]
        else:
            filtered_df = stock_data
        
        # 计算每个股票的累计收益率
        def calc_stock_return(group):
            if len(group) < 2:
                return 0
            first_close = group['close'].iloc[0]
            last_close = group['close'].iloc[-1]
            return (last_close - first_close) / first_close
        
        top_performers = filtered_df.groupby('stock_code').apply(calc_stock_return)
        top_performers = top_performers.sort_values(ascending=False).head(n)
        
        return top_performers
