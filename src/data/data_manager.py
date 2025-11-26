import akshare as ak
import pandas as pd
import sqlite3
import datetime
import os

class DataManager:
    def __init__(self, db_path='data/stock_data.db'):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建股票基本信息表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_info (
            stock_code TEXT PRIMARY KEY,
            short_name TEXT,
            exchange TEXT,
            list_date TEXT
        )
        ''')
        
        # 创建股票日线数据表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_daily (
            stock_code TEXT,
            trade_date TEXT,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume INTEGER,
            amount REAL,
            change_pct REAL,
            change REAL,
            turnover_ratio REAL,
            pre_close REAL,
            PRIMARY KEY (stock_code, trade_date)
        )
        ''')
        
        # 创建指数数据表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS index_daily (
            index_code TEXT,
            trade_date TEXT,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume INTEGER,
            amount REAL,
            change_pct REAL,
            change REAL,
            PRIMARY KEY (index_code, trade_date)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_all_stock_codes(self):
        """获取所有A股代码列表"""
        try:
            stock_info_df = ak.stock_zh_a_spot_em()
            return stock_info_df[['代码', '名称']].rename(columns={'代码': 'stock_code', '名称': 'short_name'})
        except Exception as e:
            print(f"获取股票列表失败: {e}")
            return pd.DataFrame()
    
    def get_stock_hist_data(self, symbol, start_date, end_date, adjust='hfq'):
        """获取股票历史数据"""
        try:
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust=adjust)
            df.rename(columns={
                '日期': 'trade_date', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', 
                '成交量': 'volume', '成交额': 'amount', '涨跌幅': 'change_pct', '涨跌额': 'change', 
                '换手率': 'turnover_ratio', '前收': 'pre_close'
            }, inplace=True)
            df['stock_code'] = symbol
            return df
        except Exception as e:
            print(f"获取股票{symbol}历史数据失败: {e}")
            return pd.DataFrame()
    
    def get_index_hist_data(self, index_code, start_date, end_date):
        """获取指数历史数据"""
        try:
            df = ak.stock_zh_index_daily_em(symbol=index_code, start_date=start_date, end_date=end_date)
            df.rename(columns={
                '日期': 'trade_date', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', 
                '成交量': 'volume', '成交额': 'amount', '涨跌幅': 'change_pct', '涨跌额': 'change'
            }, inplace=True)
            df['index_code'] = index_code
            return df
        except Exception as e:
            print(f"获取指数{index_code}历史数据失败: {e}")
            return pd.DataFrame()
    
    def save_data_to_db(self, df, table_name):
        """保存数据到数据库"""
        conn = sqlite3.connect(self.db_path)
        df.to_sql(table_name, conn, if_exists='append', index=False)
        conn.close()
    
    def get_data_from_db(self, table_name, stock_code=None, start_date=None, end_date=None):
        """从数据库获取数据"""
        conn = sqlite3.connect(self.db_path)
        query = f"SELECT * FROM {table_name}"
        conditions = []
        
        if stock_code:
            conditions.append(f"stock_code = '{stock_code}'")
        if start_date:
            conditions.append(f"trade_date >= '{start_date}'")
        if end_date:
            conditions.append(f"trade_date <= '{end_date}'")
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    
    def update_stock_data(self, symbol, start_date=None, end_date=None):
        """更新股票数据"""
        if not end_date:
            end_date = datetime.datetime.now().strftime("%Y%m%d")
        if not start_date:
            # 默认获取最近一年的数据
            start_date = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime("%Y%m%d")
        
        df = self.get_stock_hist_data(symbol, start_date, end_date)
        if not df.empty:
            self.save_data_to_db(df, 'stock_daily')
            return True
        return False
    
    def batch_update_stock_data(self, symbols, start_date=None, end_date=None):
        """批量更新股票数据"""
        success_count = 0
        for symbol in symbols:
            if self.update_stock_data(symbol, start_date, end_date):
                success_count += 1
                print(f"成功更新股票: {symbol}")
            else:
                print(f"更新股票失败: {symbol}")
        return success_count
