# 全球金融市场数据采集系统 📈

这是一个强大、易于扩展的金融数据系统，用于自动收集、存储和可视化各种资产类别（加密货币、美股、A股、港股、日股、欧股、外汇和指数）的历史价格走势。

该系统利用 `yfinance` 和 `ccxt` 自动抓取历史的 OHLCV（开盘、最高、最低、收盘、交易量）数据，并使用 `SQLAlchemy` 将其安全地存储在为海量时间序列数据设计的 **PostgreSQL (TimescaleDB)** 高性能数据库中。它内置了一个基于 **Streamlit 的数据看板与后台管理平台**，无需修改代码即可灵活管理数据源和可视化已收集的数据。

[English README](README.md)

---

## 🎯 核心功能

- **多资产支持**: 支持获取加密货币、全球股票（美国、香港、A股、日本、欧洲）、外汇和指数的数据。
- **细粒度时间维度**: 支持从分钟级到月级的多种时间间隔：`1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo`。
- **后台管理平台**: 轻松添加、编辑或删除要追踪的交易品种。随时开启或关闭抓取任务，完全无需修改代码。
- **CSV 批量上传**: 通过 Web 界面瞬间导入成千上万个股票代码。
- **数据看板**: 交互式 Plotly K线图（蜡烛图），直接从数据库中读取并可视化您的数据。
- **数据完整性**: 采用 PostgreSQL 与唯一约束处理数据更新（`ON CONFLICT DO NOTHING`），确保不会保存重复的数据，并能够以极高吞吐量吸纳海量数据。

---

## 🏗️ 项目架构与模块说明

- **`models.py`**: 使用 SQLAlchemy 定义数据库表结构。
  - `SymbolConfig`: 存储每个交易品种的配置（代码、市场类型、是否激活、抓取的时间间隔）。
  - `MarketData`: 存储实际的 OHLCV 历史数据。
- **`database.py`**: 处理数据库连接和会话管理。连接至 PostgreSQL 数据库 (支持 TimescaleDB 时序扩展)。
- **`fetchers.py`**: 包含从外部 API（`yfinance`, `ccxt`）获取数据并进行清洗标准化的逻辑。
- **`main.py`**: 核心执行脚本。它从数据库中读取所有已激活 (`is_active=True`) 的配置，并协调市场数据的抓取和保存。
- **`init_symbols.py`**: 初始化脚本，用于预先填充数据库。它会通过 CoinGecko API 获取市值前 200 的加密货币，并录入一些全球股票样本。
- **`app.py`**: 基于 Streamlit 的 Web 应用程序，提供可视化数据看板和后台管理平台。
- **`query_example.py`**: 一个简单的示例脚本，演示了如何使用 Pandas 从数据库中查询和输出收集到的数据。

---

## 🚀 快速开始

### 1. 环境安装

请确保您已安装 Python 3.8 或更高版本。

```bash
# 进入项目目录
cd market_data_collector

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows 环境使用: venv\Scripts\activate

# 安装所需的依赖包
pip install yfinance ccxt pandas sqlalchemy streamlit plotly requests psycopg2-binary
```

### 2. 数据库启动

使用 Docker Compose 启动 PostgreSQL (TimescaleDB) 数据库。这将确保您的数据库已为 TB 级别的时间序列数据进行了优化。

```bash
docker-compose up -d
```

### 3. 数据库初始化

运行初始化脚本。这将创建必需的数据库表，并预先录入市值前 200 的加密货币（默认未激活）以及全球各市场的股票样本。

```bash
python init_symbols.py
```

### 4. 启动 Web 看板与后台管理平台

启动 Streamlit 应用程序来管理您的交易品种并查看数据。

```bash
streamlit run app.py
```

这将在您的浏览器中打开 `http://localhost:8501`。

**在后台管理平台 (Tab 2) 中：**
1. 搜索您想要追踪的品种（例如：`BTC-USD`, `AAPL`）。
2. 勾选 **`Active?`** 复选框以启用该品种的数据抓取。
3. 如果您需要特定的时间维度（如：`1d,1wk` 或 `1m,5m,1h`），请编辑 **`Intervals`** 列。
4. 点击 **"Save Changes"** (保存更改)。
5. *(可选)* 使用“批量上传 CSV”功能上传您自己的全球股票列表。

### 5. 运行数据抓取程序

在后台管理平台中激活所需的品种后，运行主数据收集脚本：

```bash
python main.py
```

*提示：为了实现持续的自动化数据收集，您可以设置一个 Cron 定时任务（Linux/macOS）或任务计划程序（Windows），按照您期望的频率（例如每天一次）运行 `python main.py`。*

### 6. 查看您的数据

- **方法 A**: 回到 Streamlit 应用 (`http://localhost:8501`)，切换到 **Dashboard (Tab 1)**，选择您的品种和时间间隔，即可查看交互式 K线图。
- **方法 B**: 在终端运行示例查询脚本，它将输出一个 Pandas DataFrame 格式的表格：
  ```bash
  python query_example.py
  ```

---

## ⚙️ 高级配置

### 数据库连接字符串
系统默认连接本地的 Docker 数据库容器。如果您想连接到外部服务器或云端托管的 PostgreSQL 数据库，只需在运行任何脚本之前设置 `DB_URL` 环境变量：

```bash
export DB_URL="postgresql://user:password@remote-host:5432/market_data"
```

### 支持的时间间隔与 API 限制
在后台管理平台设置抓取时间间隔时，请注意底层 API（特别是 `yfinance`）的限制：
- `1m` (1分钟): 最多获取过去 7 天的历史数据。
- `5m, 15m, 30m` (5-30分钟): 最多获取过去 60 天的历史数据。
- `1h` (1小时): 最多获取过去 730 天的历史数据。
- `1d, 1wk, 1mo` (日、周、月): 可获取全部可用历史数据。

---

## 📝 许可证

MIT License. 欢迎在此基础上修改并构建您自己的量化交易或数据分析系统！