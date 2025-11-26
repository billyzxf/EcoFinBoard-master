import streamlit as st
import pandas as pd
import datetime
from src.data.data_manager import DataManager
from src.analysis.analysis_manager import AnalysisManager
from src.visualization.visualization_manager import VisualizationManager
from src.report.report_generator import ReportGenerator

class EcoFinBoardApp:
    def __init__(self):
        self.data_manager = DataManager()
        self.analysis_manager = AnalysisManager(self.data_manager)
        self.visualization_manager = VisualizationManager()
        self.report_generator = ReportGenerator()
        
        # 设置页面配置
        st.set_page_config(
            page_title="EcoFinBoard - A股金融数据分析平台",
            page_icon="📈",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # 设置应用标题
        st.title("📈 EcoFinBoard - A股金融数据分析平台")
    
    def run(self):
        """运行应用"""
        # 创建侧边栏导航
        with st.sidebar:
            st.header("导航菜单")
            page = st.radio(
                "选择功能模块",
                ["市场概览", "行业分析", "个股分析", "市场广度", "报告生成"]
            )
            
            # 日期范围选择
            st.header("时间设置")
            start_date = st.date_input(
                "开始日期",
                datetime.datetime.now() - datetime.timedelta(days=90)
            )
            end_date = st.date_input(
                "结束日期",
                datetime.datetime.now()
            )
            
            # 转换日期格式
            start_date_str = start_date.strftime("%Y%m%d")
            end_date_str = end_date.strftime("%Y%m%d")
        
        # 根据选择的页面显示不同内容
        if page == "市场概览":
            self.show_market_overview(start_date_str, end_date_str)
        elif page == "行业分析":
            self.show_sector_analysis(start_date_str, end_date_str)
        elif page == "个股分析":
            self.show_stock_analysis(start_date_str, end_date_str)
        elif page == "市场广度":
            self.show_market_breadth(start_date_str, end_date_str)
        elif page == "报告生成":
            self.show_report_generation(start_date_str, end_date_str)
    
    def show_market_overview(self, start_date, end_date):
        """显示市场概览"""
        st.header("市场概览")
        
        # 选择指数
        index_options = {
            "上证指数": "000001",
            "深证成指": "399001",
            "创业板指": "399006"
        }
        selected_indices = st.multiselect(
            "选择指数",
            list(index_options.keys()),
            default=["上证指数", "深证成指"]
        )
        
        index_codes = [index_options[name] for name in selected_indices]
        
        if st.button("分析市场趋势"):
            with st.spinner("正在分析市场趋势..."):
                # 分析市场趋势
                market_data = self.analysis_manager.analyze_market_trend(
                    index_codes=index_codes,
                    start_date=start_date,
                    end_date=end_date
                )
                
                if market_data:
                    merged_data, cumulative_returns = market_data
                    
                    # 绘制趋势图
                    fig = self.visualization_manager.plot_trend_chart(
                        cumulative_returns,
                        title="主要指数趋势对比"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # 显示指数表现数据
                    st.subheader("指数表现数据")
                    for name, code in index_options.items():
                        if code in cumulative_returns:
                            data = cumulative_returns[code]
                            if not data.empty:
                                latest_return = data['cumulative_return'].iloc[-1] * 100
                                st.metric(
                                    label=name,
                                    value=f"{latest_return:.2f}%",
                                    delta=f"{latest_return:.2f}%"
                                )
        
    def show_sector_analysis(self, start_date, end_date):
        """显示行业分析"""
        st.header("行业板块分析")
        
        if st.button("分析行业表现"):
            with st.spinner("正在分析行业表现..."):
                # 分析行业表现
                sector_data = self.analysis_manager.analyze_sector_performance(
                    start_date=start_date,
                    end_date=end_date
                )
                
                if sector_data:
                    sector_perf, sector_cumulative = sector_data
                    
                    # 绘制行业表现对比图
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        fig1 = self.visualization_manager.plot_sector_performance(sector_cumulative)
                        st.plotly_chart(fig1, use_container_width=True)
                    
                    with col2:
                        fig2 = self.visualization_manager.plot_sector_heatmap(sector_cumulative)
                        st.plotly_chart(fig2, use_container_width=True)
                    
                    # 显示行业表现数据
                    st.subheader("行业表现数据")
                    latest_perf = sector_cumulative.iloc[-1].sort_values(ascending=False)
                    st.dataframe(
                        latest_perf.reset_index().rename(columns={0: '累计收益率'})
                    )
    
    def show_stock_analysis(self, start_date, end_date):
        """显示个股分析"""
        st.header("个股分析")
        
        # 获取股票列表
        stock_list = self.data_manager.get_all_stock_codes()
        if not stock_list.empty:
            # 创建股票代码到名称的映射
            stock_dict = dict(zip(stock_list['short_name'], stock_list['stock_code']))
            
            # 股票选择
            selected_stock = st.selectbox(
                "选择股票",
                list(stock_dict.keys())
            )
            
            stock_code = stock_dict[selected_stock]
            
            if st.button("分析个股"):
                with st.spinner(f"正在分析{selected_stock}..."):
                    # 分析个股表现
                    stock_data, performance_metrics = self.analysis_manager.analyze_stock_performance(
                        symbol=stock_code,
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    if stock_data is not None:
                        # 绘制K线图
                        st.subheader(f"{selected_stock} K线图")
                        fig1 = self.visualization_manager.plot_kline_chart(
                            stock_data,
                            symbol=stock_code
                        )
                        st.plotly_chart(fig1, use_container_width=True)
                        
                        # 绘制技术指标
                        st.subheader(f"{selected_stock} 技术指标")
                        fig2 = self.visualization_manager.plot_technical_indicators(
                            stock_data,
                            symbol=stock_code
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                        
                        # 显示绩效指标
                        st.subheader(f"{selected_stock} 绩效指标")
                        col1, col2 = st.columns(2)
                        for i, (key, value) in enumerate(performance_metrics.items()):
                            if i % 2 == 0:
                                with col1:
                                    st.metric(
                                        label=key,
                                        value=f"{value:.4f}"
                                    )
                            else:
                                with col2:
                                    st.metric(
                                        label=key,
                                        value=f"{value:.4f}"
                                    )
        
    def show_market_breadth(self, start_date, end_date):
        """显示市场广度"""
        st.header("市场广度分析")
        
        if st.button("分析市场广度"):
            with st.spinner("正在分析市场广度..."):
                # 分析市场广度
                market_breadth = self.analysis_manager.analyze_market_breadth(
                    start_date=start_date,
                    end_date=end_date
                )
                
                if market_breadth is not None:
                    # 绘制市场广度图
                    fig = self.visualization_manager.plot_market_breadth(market_breadth)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # 显示市场广度数据
                    st.subheader("市场广度数据")
                    st.dataframe(market_breadth)
                    
                    # 显示涨跌家数统计
                    st.subheader("涨跌家数统计")
                    avg_advancers = market_breadth['advancers'].mean()
                    avg_decliners = market_breadth['decliners'].mean()
                    avg_ratio = market_breadth['adv_dec_ratio'].mean()
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("平均上涨家数", f"{avg_advancers:.0f}")
                    col2.metric("平均下跌家数", f"{avg_decliners:.0f}")
                    col3.metric("平均涨跌比率", f"{avg_ratio:.2f}")
    
    def show_report_generation(self, start_date, end_date):
        """显示报告生成"""
        st.header("报告生成")
        
        report_type = st.radio(
            "选择报告类型",
            ["市场洞察报告", "个股分析报告"]
        )
        
        if report_type == "市场洞察报告":
            if st.button("生成市场洞察报告"):
                with st.spinner("正在生成市场洞察报告..."):
                    # 获取市场数据
                    market_data = self.analysis_manager.analyze_market_trend(
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    # 获取行业数据
                    sector_data = self.analysis_manager.analyze_sector_performance(
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    # 获取表现最好的股票
                    top_performers = self.analysis_manager.analyze_top_performers(
                        n=10,
                        period='1M',
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    # 生成报告
                    report_path = self.report_generator.generate_market_report(
                        market_data=market_data,
                        sector_data=sector_data,
                        top_performers=top_performers
                    )
                    
                    st.success(f"市场洞察报告已生成：{report_path}")
                    
                    # 提供下载链接
                    with open(report_path, "rb") as f:
                        st.download_button(
                            label="下载报告",
                            data=f,
                            file_name=report_path.split("/")[-1],
                            mime="application/pdf"
                        )
        
        elif report_type == "个股分析报告":
            # 获取股票列表
            stock_list = self.data_manager.get_all_stock_codes()
            if not stock_list.empty:
                stock_dict = dict(zip(stock_list['short_name'], stock_list['stock_code']))
                
                selected_stock = st.selectbox(
                    "选择股票",
                    list(stock_dict.keys())
                )
                
                stock_code = stock_dict[selected_stock]
                
                if st.button("生成个股分析报告"):
                    with st.spinner(f"正在生成{selected_stock}分析报告..."):
                        # 获取个股数据
                        stock_data, performance_metrics = self.analysis_manager.analyze_stock_performance(
                            symbol=stock_code,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        if stock_data is not None:
                            # 生成报告
                            report_path = self.report_generator.generate_stock_report(
                                stock_data=stock_data,
                                performance_metrics=performance_metrics,
                                symbol=stock_code
                            )
                            
                            st.success(f"个股分析报告已生成：{report_path}")
                            
                            # 提供下载链接
                            with open(report_path, "rb") as f:
                                st.download_button(
                                    label="下载报告",
                                    data=f,
                                    file_name=report_path.split("/")[-1],
                                    mime="application/pdf"
                                )

# 运行应用
if __name__ == "__main__":
    app = EcoFinBoardApp()
    app.run()
