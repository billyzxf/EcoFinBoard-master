import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

class VisualizationManager:
    def __init__(self):
        pass
    
    def plot_kline_chart(self, df, symbol=None):
        """绘制K线图"""
        fig = go.Figure(data=[go.Candlestick(
            x=df['trade_date'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='K线'
        )])
        
        # 添加移动平均线
        if 'MA5' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'],
                y=df['MA5'],
                mode='lines',
                name='MA5',
                line=dict(color='blue', width=1)
            ))
        if 'MA20' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'],
                y=df['MA20'],
                mode='lines',
                name='MA20',
                line=dict(color='red', width=1)
            ))
        if 'MA60' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'],
                y=df['MA60'],
                mode='lines',
                name='MA60',
                line=dict(color='green', width=1)
            ))
        
        fig.update_layout(
            title=f'{symbol} K线图' if symbol else 'K线图',
            xaxis_title='日期',
            yaxis_title='价格',
            xaxis_rangeslider_visible=False,
            template='plotly_white'
        )
        
        return fig
    
    def plot_trend_chart(self, cumulative_returns, title='市场趋势'):
        """绘制趋势图"""
        fig = go.Figure()
        
        for code, data in cumulative_returns.items():
            fig.add_trace(go.Scatter(
                x=data['trade_date'],
                y=data['cumulative_return'],
                mode='lines',
                name=code
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title='日期',
            yaxis_title='累计收益率',
            template='plotly_white',
            legend_title='指数代码'
        )
        
        return fig
    
    def plot_sector_heatmap(self, sector_cumulative):
        """绘制行业表现热力图"""
        # 转换数据格式
        heatmap_data = sector_cumulative.T
        
        fig = px.imshow(
            heatmap_data,
            labels=dict(x='日期', y='行业', color='累计收益率'),
            x=heatmap_data.columns.strftime('%Y-%m-%d'),
            y=heatmap_data.index,
            color_continuous_scale='RdYlGn',
            aspect='auto'
        )
        
        fig.update_layout(
            title='行业表现热力图',
            template='plotly_white'
        )
        
        return fig
    
    def plot_bar_chart(self, df, x_col, y_col, title='柱状图', x_title=None, y_title=None):
        """绘制柱状图"""
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            title=title,
            template='plotly_white'
        )
        
        if x_title:
            fig.update_xaxes(title=x_title)
        if y_title:
            fig.update_yaxes(title=y_title)
        
        return fig
    
    def plot_line_chart(self, df, x_col, y_col, title='折线图', x_title=None, y_title=None):
        """绘制折线图"""
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            title=title,
            template='plotly_white'
        )
        
        if x_title:
            fig.update_xaxes(title=x_title)
        if y_title:
            fig.update_yaxes(title=y_title)
        
        return fig
    
    def plot_technical_indicators(self, df, symbol=None):
        """绘制技术指标"""
        # 创建子图
        fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                          subplot_titles=('价格与MA', 'MACD', 'RSI'))
        
        # 价格与MA
        fig.add_trace(go.Candlestick(
            x=df['trade_date'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='K线'
        ), row=1, col=1)
        
        if 'MA5' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'], y=df['MA5'], mode='lines', name='MA5', line=dict(color='blue', width=1)
            ), row=1, col=1)
        if 'MA20' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'], y=df['MA20'], mode='lines', name='MA20', line=dict(color='red', width=1)
            ), row=1, col=1)
        
        # MACD
        if 'MACD' in df.columns and 'MACD_signal' in df.columns and 'MACD_hist' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'], y=df['MACD'], mode='lines', name='MACD', line=dict(color='blue')
            ), row=2, col=1)
            fig.add_trace(go.Scatter(
                x=df['trade_date'], y=df['MACD_signal'], mode='lines', name='Signal', line=dict(color='red')
            ), row=2, col=1)
            fig.add_trace(go.Bar(
                x=df['trade_date'], y=df['MACD_hist'], name='Histogram', marker_color='green'
            ), row=2, col=1)
        
        # RSI
        if 'RSI' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['trade_date'], y=df['RSI'], mode='lines', name='RSI', line=dict(color='purple')
            ), row=3, col=1)
            # 添加超买超卖线
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
        
        fig.update_layout(
            title=f'{symbol} 技术指标分析' if symbol else '技术指标分析',
            template='plotly_white',
            showlegend=False
        )
        
        return fig
    
    def plot_market_breadth(self, market_breadth):
        """绘制市场广度"""
        # 创建子图
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                          subplot_titles=('涨跌家数', '涨跌比率'))
        
        # 涨跌家数
        fig.add_trace(go.Bar(
            x=market_breadth['trade_date'], y=market_breadth['advancers'], name='上涨家数', marker_color='green'
        ), row=1, col=1)
        fig.add_trace(go.Bar(
            x=market_breadth['trade_date'], y=market_breadth['decliners'], name='下跌家数', marker_color='red'
        ), row=1, col=1)
        fig.add_trace(go.Bar(
            x=market_breadth['trade_date'], y=market_breadth['unchanged'], name='平盘家数', marker_color='gray'
        ), row=1, col=1)
        
        # 涨跌比率
        fig.add_trace(go.Scatter(
            x=market_breadth['trade_date'], y=market_breadth['adv_dec_ratio'], mode='lines', name='涨跌比率',
            line=dict(color='blue')
        ), row=2, col=1)
        # 添加参考线
        fig.add_hline(y=1, line_dash="dash", line_color="black", row=2, col=1)
        
        fig.update_layout(
            title='市场广度分析',
            template='plotly_white'
        )
        
        return fig
    
    def plot_top_performers(self, top_performers, title='表现最好的股票'):
        """绘制表现最好的股票"""
        fig = px.bar(
            top_performers,
            x='short_name',
            y='return',
            title=title,
            labels={'short_name': '股票名称', 'return': '收益率'},
            color='return',
            color_continuous_scale='RdYlGn',
            template='plotly_white'
        )
        
        fig.update_layout(
            xaxis_tickangle=-45
        )
        
        return fig
    
    def plot_volatility(self, df, symbol=None):
        """绘制波动率"""
        fig = px.line(
            df,
            x='trade_date',
            y='volatility',
            title=f'{symbol} 波动率分析' if symbol else '波动率分析',
            labels={'trade_date': '日期', 'volatility': '年化波动率'},
            template='plotly_white'
        )
        
        return fig
    
    def plot_sector_performance(self, sector_cumulative):
        """绘制行业表现"""
        fig = go.Figure()
        
        for sector in sector_cumulative.columns:
            fig.add_trace(go.Scatter(
                x=sector_cumulative.index,
                y=sector_cumulative[sector],
                mode='lines',
                name=sector
            ))
        
        fig.update_layout(
            title='行业表现对比',
            xaxis_title='日期',
            yaxis_title='累计收益率',
            template='plotly_white',
            legend_title='行业'
        )
        
        return fig
    
    def plot_pie_chart(self, df, values_col, names_col, title='饼图'):
        """绘制饼图"""
        fig = px.pie(
            df,
            values=values_col,
            names=names_col,
            title=title,
            template='plotly_white'
        )
        
        return fig
    
    def plot_scatter_chart(self, df, x_col, y_col, title='散点图', x_title=None, y_title=None, color_col=None):
        """绘制散点图"""
        fig = px.scatter(
            df,
            x=x_col,
            y=y_col,
            color=color_col,
            title=title,
            template='plotly_white'
        )
        
        if x_title:
            fig.update_xaxes(title=x_title)
        if y_title:
            fig.update_yaxes(title=y_title)
        
        return fig

# 导入缺失的模块
from plotly.subplots import make_subplots
