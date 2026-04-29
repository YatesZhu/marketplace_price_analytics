# Methodology / 方法说明

This project follows a batch-based public marketplace listing analytics workflow. It collects public listing records for computer-accessory keywords, normalizes price and shipping fields, builds analysis-ready mart tables, and generates portfolio-ready reports and charts.

**中文说明：本项目采用批次级公开电商 listing 分析流程，围绕电脑配件关键词采集公开商品记录，完成价格与运费字段标准化、分析表构建、报告与图表输出。**

## Data Acquisition / 数据采集

The pipeline supports two acquisition paths. The standard path is designed for lightweight page retrieval when direct access is available. The Live Brave path connects to a locally opened Brave browser through Playwright CDP and extracts fields from rendered public listing pages when direct retrieval is unstable.

**中文说明：系统保留标准轻量采集路径，并提供 Live Brave 浏览器辅助路径，用于公开页面直连不稳定时读取渲染后的页面字段。**

## Data Processing / 数据处理

Raw listing records are transformed into cleaned records through field parsing, numeric price conversion, shipping-cost normalization, condition/category standardization, URL normalization, duplicate handling, and data quality checks.

**中文说明：处理过程包括字段解析、价格数值化、运费标准化、成色与类目归一、链接标准化、去重和数据质量检查。**

## Analysis / 分析内容

The analysis focuses on market snapshot and competitor pricing structure:

- total-cost distribution
- category-level comparison
- condition-level comparison
- keyword-level summary
- shipping-inclusive pricing analysis
- low-price/high-shipping pattern detection
- IQR-based outlier review

Repeated-listing comparison can be enabled when multiple crawl batches contain overlapping listing IDs.

**中文说明：主分析目标是批次级市场快照与竞品价格结构分析；如果多个批次存在相同 listing，也可以进行重复 listing 的价格对比。**
