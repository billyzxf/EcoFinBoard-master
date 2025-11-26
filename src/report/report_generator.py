from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
import pandas as pd
import datetime
import os

class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        # 添加自定义样式
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#003366'),
            spaceAfter=20
        ))
        self.styles.add(ParagraphStyle(
            name='Subtitle',
            parent=self.styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#006699'),
            spaceAfter=15
        ))
        self.styles.add(ParagraphStyle(
            name='Content',
            parent=self.styles['BodyText'],
            fontSize=12,
            leading=18,
            spaceAfter=10
        ))
    
    def generate_market_report(self, market_data, sector_data, top_performers, report_path='reports/market_insight_report.pdf'):
        """生成市场洞察报告"""
        # 创建报告目录
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        # 创建PDF文档
        doc = SimpleDocTemplate(report_path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
        
        # 报告内容列表
        content = []
        
        # 报告标题
        title = Paragraph("A股市场洞察报告", self.styles['Title'])
        content.append(title)
        
        # 报告日期
        today = datetime.datetime.now().strftime("%Y年%m月%d日")
        report_date = Paragraph(f"报告日期：{today}", self.styles['Content'])
        content.append(report_date)
        content.append(Spacer(1, 20))
        
        # 1. 市场概览
        content.append(Paragraph("一、市场概览", self.styles['Subtitle']))
        
        if market_data:
            merged_data, cumulative_returns = market_data
            # 计算主要指数表现
            index_summary = []
            for code, data in cumulative_returns.items():
                if not data.empty:
                    latest_return = data['cumulative_return'].iloc[-1] * 100
                    index_summary.append([code, f"{latest_return:.2f}%"])
            
            if index_summary:
                # 创建指数表现表格
                index_table = Table([['指数代码', '累计收益率']] + index_summary, colWidths=[6*cm, 6*cm])
                index_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f8ff')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                content.append(index_table)
                content.append(Spacer(1, 15))
        
        # 2. 行业板块表现
        content.append(Paragraph("二、行业板块表现", self.styles['Subtitle']))
        
        if sector_data:
            sector_perf, sector_cumulative = sector_data
            # 计算各行业最新表现
            latest_sector_perf = sector_cumulative.iloc[-1].sort_values(ascending=False)
            sector_table_data = [['行业', '累计收益率']]
            for sector, return_val in latest_sector_perf.items():
                sector_table_data.append([sector, f"{return_val*100:.2f}%"])
            
            # 创建行业表现表格
            sector_table = Table(sector_table_data, colWidths=[6*cm, 6*cm])
            sector_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f8ff')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            content.append(sector_table)
            content.append(Spacer(1, 15))
        
        # 3. 表现最好的股票
        content.append(Paragraph("三、表现最好的股票", self.styles['Subtitle']))
        
        if top_performers is not None and not top_performers.empty:
            # 创建表现最好的股票表格
            stock_table_data = [['股票代码', '股票名称', '收益率']]
            for _, row in top_performers.iterrows():
                stock_table_data.append([row['stock_code'], row['short_name'], f"{row['return']*100:.2f}%"])
            
            stock_table = Table(stock_table_data, colWidths=[4*cm, 6*cm, 4*cm])
            stock_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f8ff')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            content.append(stock_table)
            content.append(Spacer(1, 15))
        
        # 4. 市场趋势分析
        content.append(Paragraph("四、市场趋势分析", self.styles['Subtitle']))
        trend_analysis = Paragraph(
            "根据近期市场数据，A股市场呈现[此处可根据实际数据填写趋势描述]。"\
            "主要指数[此处可填写指数表现]，行业板块中[此处可填写表现突出的行业]表现较为活跃。"\
            "从市场广度来看，[此处可填写市场广度分析]，表明市场[此处可填写市场情绪]。",
            self.styles['Content']
        )
        content.append(trend_analysis)
        content.append(Spacer(1, 15))
        
        # 5. 投资建议
        content.append(Paragraph("五、投资建议", self.styles['Subtitle']))
        investment_advice = Paragraph(
            "基于当前市场分析，我们提出以下投资建议：<br/>"\
            "1. [建议1]<br/>"\
            "2. [建议2]<br/>"\
            "3. [建议3]<br/>"\
            "4. [建议4]",
            self.styles['Content']
        )
        content.append(investment_advice)
        content.append(Spacer(1, 15))
        
        # 6. 风险提示
        content.append(Paragraph("六、风险提示", self.styles['Subtitle']))
        risk_warning = Paragraph(
            "本报告仅供参考，不构成投资建议。投资有风险，入市需谨慎。"\
            "市场行情波动较大，投资者应根据自身风险承受能力制定合理的投资策略。",
            self.styles['Content']
        )
        content.append(risk_warning)
        
        # 生成PDF
        doc.build(content)
        print(f"报告已生成：{report_path}")
        return report_path
    
    def generate_stock_report(self, stock_data, performance_metrics, symbol, report_path=None):
        """生成个股分析报告"""
        if not report_path:
            report_path = f'reports/stock_analysis_{symbol}.pdf'
        
        # 创建报告目录
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        # 创建PDF文档
        doc = SimpleDocTemplate(report_path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
        
        # 报告内容列表
        content = []
        
        # 报告标题
        title = Paragraph(f"{symbol} 个股分析报告", self.styles['Title'])
        content.append(title)
        
        # 报告日期
        today = datetime.datetime.now().strftime("%Y年%m月%d日")
        report_date = Paragraph(f"报告日期：{today}", self.styles['Content'])
        content.append(report_date)
        content.append(Spacer(1, 20))
        
        # 1. 股票基本信息
        content.append(Paragraph("一、股票基本信息", self.styles['Subtitle']))
        basic_info = Paragraph(
            f"股票代码：{symbol}<br/>"\
            f"报告日期：{today}",
            self.styles['Content']
        )
        content.append(basic_info)
        content.append(Spacer(1, 15))
        
        # 2. 绩效指标
        content.append(Paragraph("二、绩效指标", self.styles['Subtitle']))
        
        if performance_metrics:
            metrics_table_data = [['指标名称', '数值']]
            for key, value in performance_metrics.items():
                if isinstance(value, float):
                    metrics_table_data.append([key, f"{value:.4f}"])
                else:
                    metrics_table_data.append([key, str(value)])
            
            metrics_table = Table(metrics_table_data, colWidths=[6*cm, 6*cm])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f8ff')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            content.append(metrics_table)
            content.append(Spacer(1, 15))
        
        # 3. 技术指标分析
        content.append(Paragraph("三、技术指标分析", self.styles['Subtitle']))
        tech_analysis = Paragraph(
            "根据技术指标分析，该股票[此处可根据实际数据填写技术分析结论]。"\
            "移动平均线显示[此处可填写均线分析]，MACD指标[此处可填写MACD分析]，"\
            "RSI指标[此处可填写RSI分析]，KDJ指标[此处可填写KDJ分析]。",
            self.styles['Content']
        )
        content.append(tech_analysis)
        content.append(Spacer(1, 15))
        
        # 4. 投资建议
        content.append(Paragraph("四、投资建议", self.styles['Subtitle']))
        stock_advice = Paragraph(
            "基于当前分析，我们对该股票的投资建议为[此处可填写投资建议]。"\
            "投资者应根据自身风险承受能力制定合理的投资策略。",
            self.styles['Content']
        )
        content.append(stock_advice)
        content.append(Spacer(1, 15))
        
        # 5. 风险提示
        content.append(Paragraph("五、风险提示", self.styles['Subtitle']))
        stock_risk = Paragraph(
            "本报告仅供参考，不构成投资建议。投资有风险，入市需谨慎。"\
            "股票价格波动较大，投资者应充分了解相关风险。",
            self.styles['Content']
        )
        content.append(stock_risk)
        
        # 生成PDF
        doc.build(content)
        print(f"个股报告已生成：{report_path}")
        return report_path
