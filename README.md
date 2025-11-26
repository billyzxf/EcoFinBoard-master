以下是针对国内A股市场的**数据API推荐**以及**量化框架搭建指南**。

-----

### 第一部分：国内可用的免费/高性价比股票数据 API

在 Tushare 开启积分制（变相收费）后，开源社区涌现了很多优秀的替代品。以下是目前最好用的几个：

#### 1\. AKShare (目前首选，强烈推荐)

  * **性质**：完全开源、免费。
  * **特点**：
      * 它是目前 Python 量化社区最活跃的开源数据库。
      * **数据源**：它是一个爬虫集合，数据来自新浪财经、东方财富、同花顺等主流财经网站。
      * **覆盖面**：涵盖股票（历史/实时）、期货、期权、基金、宏观经济数据，甚至另类数据（如微博舆情）。
  * **适用场景**：几乎所有场景，特别是需要免费获取广泛数据时。
  * **安装**：`pip install akshare`

#### 2\. BaoStock (证券宝)

  * **性质**：免费，需登录（代码中自动登录）。
  * **特点**：
      * 数据经过清洗，格式比直接爬取的更规范（复权数据处理得不错）。
      * 主要提供历史日线、周线、月线以及5分钟等分钟线数据。
  * **缺点**：数据更新速度不如 AKShare 快，覆盖品种相对较少（主要是股票）。
  * **适用场景**：构建本地历史数据库。

#### 3\. Tushare Pro (老牌)

  * **性质**：免费增值（Freemium），需要积分。
  * **特点**：
      * 数据结构化非常好，API 稳定。
      * **限制**：免费用户只能获取部分基础数据，高频数据或特定因子需要通过捐赠或做任务获取积分。
  * **适用场景**：作为 AKShare 的补充，用于获取一些基础信息（如交易日历、股票列表）。

#### 4\. EFinance

  * **性质**：开源、免费。
  * **特点**：针对个人的简易封装，主要从东方财富抓取数据，接口非常简单直白，适合快速查看实时行情或资金流向。

-----

### 第二部分：如何搭建量化分析与回测框架

一个完整的量化框架通常由四个核心模块组成：**数据层 (Data)**、**策略层 (Strategy)**、**回测引擎 (Backtest Engine)** 和 **分析层 (Analysis)**。

建议的架构如下：

#### 1\. 数据层 (Data Management)

**目标**：获取数据、清洗数据、存储数据。不要每次回测都请求 API，要在本地建立数据库。

  * **获取 (ETL)**：使用 `AKShare` 下载历史行情（开、高、低、收、量）。
  * **存储 (Storage)**：
      * *入门*：CSV 文件（简单，但速度慢，不推荐存大量数据）。
      * *进阶*：**SQLite** 或 **HDF5**（Python 读取极快，适合静态回测）。
      * *高阶*：**ClickHouse** 或 **DolphinDB**（专门的时间序列数据库，查询速度极快）。
  * **处理**：复权处理（前复权/后复权）是必须的，否则分红派息会导致价格跳空，影响策略判断。

#### 2\. 策略层 (Strategy Logic)

**目标**：将交易想法转化为代码逻辑。

  * 这一层应该只关注“信号”：什么时间买？买多少？什么时候卖？
  * **核心逻辑**：
      * 输入：历史数据 (DataFrame)。
      * 计算：技术指标 (MA, MACD, RSI) 或 基本面因子 (PE, PB)。
      * 输出：交易信号 (Signal: 1 买入, -1 卖出, 0 持仓)。
  * **工具库**：`Pandas` (核心数据处理), `TA-Lib` (技术指标库，计算速度比自己写快得多)。

#### 3\. 回测引擎 (Backtest Engine)

**目标**：模拟真实交易环境，验证策略表现。
你有两个选择：**“造轮子”**（自己写）或 **“用轮子”**（用现成框架）。

  * **方案 A：使用现成成熟框架（推荐）**

      * **Backtrader**：Python 界最经典的开源回测框架。文档丰富，社区成熟，支持事件驱动。虽然作者更新变慢，但依然是学习首选。
      * **Vn.py (VeighNa)**：国内最强，偏向于实盘交易和期货，架构稍微复杂，但非常专业。
      * **Zipline**：Quantopian 出品（已停止维护），安装困难，不推荐新手现在入坑。

  * **方案 B：自己写一个简易的向量化回测 (Vectorized Backtesting)**

      * 如果不考虑复杂的滑点和撮合细节，利用 Pandas 直接整列计算收益率。这对于快速验证想法非常有效。

#### 4\. 分析层 (Performance Analysis)

**目标**：评估回测结果。
你需要计算并展示以下核心指标：

  * **总收益率 (Total Return)**
  * **年化收益率 (CAGR)**
  * **最大回撤 (Max Drawdown)**：这是衡量风险最重要的指标。
  * **夏普比率 (Sharpe Ratio)**：衡量性价比。
  * **胜率 (Win Rate)** 和 **盈亏比**。

-----

### 第三部分：推荐的技术栈与起步建议

**技术栈推荐：**

  * **语言**：Python 3.8+
  * **数据源**：AKShare
  * **数据处理**：Pandas, NumPy
  * **回测框架**：Backtrader (最适合入门学习)
  * **可视化**：Matplotlib (基础绘图), Plotly (交互式绘图)

**你的“第一步”行动指南：**

不要试图一开始就写出一个完美的系统。请按照以下步骤操作：

1.  **HelloWorld**: 安装 `akshare`，尝试下载“贵州茅台”过去3年的日线数据，并用 `pandas` 保存为 CSV。
2.  **构建策略**: 写一个简单的“双均线策略”（5日线上穿20日线买入，下穿卖出）。
3.  **引入 Backtrader**: 将数据喂给 Backtrader，运行策略。
4.  **看结果**: 让 Backtrader 画出资金曲线图。

### 代码示例 (AKShare + Backtrader)

这是一个最小可行性产品 (MVP) 的代码，你可以直接复制运行：

```python
import backtrader as bt
import akshare as ak
import pandas as pd
import datetime

# 1. 获取数据 (Data)
def get_data(symbol="600519", start_date="20200101", end_date="20231231"):
    # 利用 AKShare 获取 A 股历史数据（后复权）
    df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="hfq")
    
    # 清洗数据以符合 Backtrader 格式
    df.rename(columns={
        '日期': 'date', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', '成交量': 'volume'
    }, inplace=True)
    df['date'] = pd.to_datetime(df['date'])
    df.set_index('date', inplace=True)
    df = df[['open', 'high', 'low', 'close', 'volume']] # 只保留需要的列
    return df

# 2. 定义策略 (Strategy)
class SmaCross(bt.Strategy):
    params = (('pfast', 5), ('pslow', 20),) # 参数：快线5天，慢线20天

    def __init__(self):
        self.dataclose = self.datas[0].close
        # 定义两个移动平均线指标
        self.sma1 = bt.indicators.SimpleMovingAverage(self.datas[0], period=self.params.pfast)
        self.sma2 = bt.indicators.SimpleMovingAverage(self.datas[0], period=self.params.pslow)

    def next(self):
        if not self.position: # 如果没有持仓
            if self.sma1[0] > self.sma2[0]: # 金叉：快线上穿慢线
                self.buy() # 买入
        else: # 如果有持仓
            if self.sma1[0] < self.sma2[0]: # 死叉：快线下穿慢线
                self.sell() # 卖出

# 3. 执行回测 (Engine)
if __name__ == '__main__':
    cerebro = bt.Cerebro() # 初始化大脑
    
    # 添加数据
    data_df = get_data()
    data = bt.feeds.PandasData(dataname=data_df)
    cerebro.adddata(data)

    # 添加策略
    cerebro.addstrategy(SmaCross)

    # 设置初始资金 10万
    cerebro.broker.setcash(100000.0)
    # 设置佣金万分之三
    cerebro.broker.setcommission(commission=0.0003)

    print(f'初始资金: {cerebro.broker.getvalue():.2f}')
    cerebro.run()
    print(f'最终资金: {cerebro.broker.getvalue():.2f}')
    
    # 画图 (如果在 Notebook 中运行，可能需要配置 matplotlib)
    # cerebro.plot() 
```