# Public Marketplace Listing Price Analytics & Competitor Analysis Data Product

**中文简介：公开电商商品价格分析与竞品分析数据产品。**

This project builds a reusable public marketplace listing analytics product for computer-accessory pricing analysis. It covers configurable listing collection, browser-assisted extraction for rendered public pages, structured cleaning, shipping-inclusive price normalization, mart-style summary generation, and business-facing reporting outputs.

**中文说明：本项目围绕公开电商商品搜索结果页，完成电脑配件类商品的数据采集、清洗、含运费价格标准化、汇总分析、报告输出与可视化展示。**

## 1. Project Highlights / 项目亮点

- Collected and processed **15,000+ public listing records** across **50 computer-accessory keywords**.
- Built a reusable workflow covering **collection, cleaning, normalization, analysis, and reporting**.
- Standardized item price, shipping cost, condition, category, item URL, item ID, crawl batch, and total-cost fields.
- Added **shipping-inclusive total cost** analysis to avoid misleading comparisons based only on item price.
- Generated keyword-level, category-level, condition-level, shipping, price-bucket, and outlier summaries.
- Supports a standard retrieval path and a **browser-assisted Live Brave path** for rendered public pages.

## 2. Quick Portfolio Snapshot / 快速成果预览

**Project positioning**
- Data collection + data cleaning + analytics reporting portfolio project
- Focused on public marketplace listing monitoring and competitor pricing analysis

**Key outcomes**
- 15,000+ listing rows processed
- 50 configured keywords analyzed
- Reusable reporting workflow with sample raw and cleaned outputs included

**Business value**
- Helps compare competitor pricing using **total cost**, not headline price alone
- Makes category and condition-level pricing structure easier to review
- Supports market-snapshot style monitoring for public product listings

## Visual Preview / 可视化预览

![Category Boxplot](assets/images/category_boxplot.png)

## 3. Tech Stack / 技术栈

- Python 3.11+
- Scrapy-style project structure
- Playwright CDP connection for Live Brave extraction
- pandas
- Plotly
- PyYAML
- Excel-compatible reporting workflow

## 4. Repository Structure / 项目结构

```text
marketplace_price_analytics/
├─ configs/                 # Crawl, cleaning, field, and analysis configuration
├─ data/
│  └─ sample/               # Public sample files for portfolio review
├─ reports/                 # Methodology, field dictionary, summary, and business notes
├─ src/                     # Main pipeline source code
├─ requirements.txt
├─ scrapy.cfg
└─ README.md
```

**Portfolio note:** this public version keeps code, configs, reports, and sample files, while excluding large runtime artifacts and local debug outputs.

## 5. Pipeline Flow / 流程说明

### 5.1 Data Acquisition / 数据采集

`src/run_crawl.py` reads `configs/crawl_targets.yaml`, creates a `crawl_batch_id`, and writes raw JSONL files for each target keyword.

- **Standard path**: lightweight retrieval when direct access works.
- **Live Brave path**: browser-assisted extraction from a rendered public page when direct retrieval is unstable.

### 5.2 Data Processing / 数据处理

`src/run_pipeline.py` reads raw listing data and generates cleaned tables, normalized fields, and quality summaries.

### 5.3 Analysis & Reporting / 分析与报告

`src/run_analysis.py` generates:
- overview summary
- category summary
- condition summary
- keyword summary
- shipping summary
- price bucket summary
- outlier review table
- markdown summary and business notes

## 6. How To Run / 运行方式

Run commands from the project root:

```powershell
Set-Location "E:\Desktop\Portfolio\marketplace_price_analytics"
```

### 6.1 Install dependencies / 安装依赖

```powershell
pip install -r requirements.txt
playwright install chromium
```

### 6.2 Recommended route: Live Brave / 推荐路径：Live Brave

Start Brave with a remote debugging port, then run:

```powershell
python -m src.run_all --live-brave
```

Or run each stage separately:

```powershell
python -m src.run_crawl --live-brave
python -m src.run_pipeline
python -m src.run_analysis
```

### 6.3 Standard route / 标准路径

```powershell
python -m src.run_all
```

## 7. Main Public Outputs / 公开版主要输出

- `data/sample/raw_sample.jsonl` — raw sample data
- `data/sample/cleaned_sample.csv` — cleaned sample data
- `reports/summary_report_*.md` — summary report
- `reports/business_notes_*.md` — business-facing notes
- `reports/methodology.md` — methodology explanation
- `reports/field_dictionary.md` — field definition reference

## 8. Portfolio Positioning / 作品集定位

Recommended repository name:

> **marketplace_price_analytics**

Suggested resume line:

> Built a browser-assisted public marketplace listing price analytics and competitor analysis data product for computer accessories, covering 15,000+ listing records, structured cleaning, shipping-inclusive total-cost normalization, category/condition analysis, outlier detection, and business-facing report generation.

中文简历表述：

> 构建公开电商商品价格分析与竞品分析数据产品，围绕电脑配件关键词采集并处理 15,000+ 条 listing 数据，完成字段标准化、含运费总成本分析、类目/成色/运费/异常价格分析，并输出报告与可视化结果。

## 9. Notes / 注意事项

- This project targets **public listing pages only**.
- The Live Brave route is included because rendered marketplace pages may be unstable for direct retrieval.
- Large raw files, runtime caches, and local logs are intentionally excluded from the public portfolio version.
- This repository is positioned as a **portfolio-ready analytics project**, not as a long-running production monitoring system.
