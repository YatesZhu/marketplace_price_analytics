# Field Dictionary / 字段字典

| Field | Description | 中文说明 |
|---|---|---|
| product_title | Listing title extracted from the public marketplace page. | 商品标题。 |
| current_price | Raw displayed item price text. | 页面显示的原始商品价格文本。 |
| shipping_cost | Raw displayed shipping or delivery text. | 页面显示的原始运费/配送文本。 |
| condition | Raw condition text. | 原始成色文本。 |
| category | Configured category or collected category label. | 配置或采集得到的类目。 |
| item_url | Public listing URL. | 公开商品链接。 |
| item_id | Parsed listing identifier. | 解析得到的商品/listing ID。 |
| crawl_time | Timestamp of the collection batch. | 采集时间。 |
| search_keyword | Keyword used for the crawl target. | 采集关键词。 |
| source_site | Generic marketplace source label used in the portfolio version. | 作品集版中的通用平台来源标记。 |
| crawl_batch_id | Batch identifier for one collection run. | 单次采集批次号。 |
| current_price_num | Parsed numeric item price. | 数值化商品价格。 |
| shipping_cost_num | Parsed numeric shipping cost. | 数值化运费。 |
| total_cost | current_price_num + shipping_cost_num. | 含运费总成本。 |
| condition_std | Standardized condition group. | 标准化成色分组。 |
| category_std | Standardized category group. | 标准化类目分组。 |
| shipping_type | Shipping group such as free, paid, or unknown. | 运费类型。 |
| price_bucket | Total-cost price range bucket. | 总成本价格区间。 |
| listing_key | Key for optional repeated-listing comparison. | 可选重复 listing 对比键。 |
| is_price_outlier | IQR-based price outlier flag. | 基于 IQR 的价格异常标记。 |
| is_low_price_high_shipping | Flag for low item price but high shipping pattern. | 低标价高运费模式标记。 |
| data_issue | Data quality issue notes. | 数据质量问题说明。 |
| is_valid_record | Whether the row passed core validation checks. | 是否通过核心校验。 |
