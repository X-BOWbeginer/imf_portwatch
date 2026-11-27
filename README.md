# IMF PortWatch 日级 CSV 导出

CSV 的每一行对应一个港口（port）或海运咽喉点（maritime chokepoint）在某个 UTC 日期的观测记录。IMF PortWatch 根据船舶自动识别系统（Automatic Identification System，AIS）的数据统计船舶活动并估算货量。回测（backtesting）时可用 `portid` 和 `date` 对齐记录。[IMF PortWatch 数据与方法](https://portwatch.imf.org/pages/data-and-methodology)

## CSV 字段

### 共有字段

| 字段 | 含义 |
| --- | --- |
| `date` | UTC 观测日期，格式为 `YYYY-MM-DD`。 |
| `year` | 从 `date` 提取的四位年份。 |
| `month` | 从 `date` 提取的月份（1–12）。 |
| `day` | 从 `date` 提取的月内日期（1–31）。 |
| `portid` | PortWatch 地点 ID（location ID），例如 Kingston 港的 `port572` 或苏伊士运河的 `chokepoint1`。 |
| `portname` | 港口或咽喉点的显示名称（display name）。 |

### 港口（ports，29 列）

港口 CSV 还包含 `country` 和 `ISO3`，分别表示港口所在国家或地区的名称和三字母代码（three-letter code）。例如，牙买加的代码为 `JAM`。[Daily Ports Data](https://portwatch.imf.org/datasets/83b1bbc7b3354c5fb1f40673bb8f852e_0/explore) · [字段定义（schema）](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0)

到港次数（port calls）统计当天的船舶到港记录。进口量（import volume）和出口量（export volume）分别估算当天在港口卸下和装上的货量，单位为公吨（metric tons）。[IMF PortWatch 估算方法](https://www.imf.org/en/-/media/files/publications/wp/2025/english/wpiea2025093-print-pdf.pdf)

| 船舶类型（vessel type） | 到港次数（port calls） | 进口量（公吨） | 出口量（公吨） |
| --- | --- | --- | --- |
| 集装箱船（container ships） | `portcalls_container` | `import_container` | `export_container` |
| 干散货船（dry bulk carriers） | `portcalls_dry_bulk` | `import_dry_bulk` | `export_dry_bulk` |
| 杂货船（general cargo ships） | `portcalls_general_cargo` | `import_general_cargo` | `export_general_cargo` |
| 滚装船（roll-on/roll-off ships，Ro-Ro） | `portcalls_roro` | `import_roro` | `export_roro` |
| 油轮（tankers） | `portcalls_tanker` | `import_tanker` | `export_tanker` |
| 货船小计（cargo subtotal，含集装箱船、干散货船、杂货船和滚装船） | `portcalls_cargo` | `import_cargo` | `export_cargo` |
| 总计（total，含全部五类船舶） | `portcalls` | `import` | `export` |

2026 年 11 月 20 日，Kingston 港（`port572`）记录到港 3 次，估计进口 11,618 公吨、出口 1,497 公吨。

### 海运咽喉点（maritime chokepoints，20 列）

过境次数（transit calls）统计当天船舶通过咽喉点的次数。`capacity` 系列字段估算船舶当天通过咽喉点时所载的货量（transit cargo volume），单位为公吨（metric tons）。[Daily Chokepoints Data](https://portwatch.imf.org/datasets/3da2b9ca97684916b75c4013f95d18ab_0/explore) · [字段定义（schema）](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0)

| 船舶类型（vessel type） | 过境次数（transit calls） | 过境货量（公吨） |
| --- | --- | --- |
| 集装箱船（container ships） | `n_container` | `capacity_container` |
| 干散货船（dry bulk carriers） | `n_dry_bulk` | `capacity_dry_bulk` |
| 杂货船（general cargo ships） | `n_general_cargo` | `capacity_general_cargo` |
| 滚装船（roll-on/roll-off ships，Ro-Ro） | `n_roro` | `capacity_roro` |
| 油轮（tankers） | `n_tanker` | `capacity_tanker` |
| 货船小计（cargo subtotal，含集装箱船、干散货船、杂货船和滚装船） | `n_cargo` | `capacity_cargo` |
| 总计（total，含全部五类船舶） | `n_total` | `capacity` |

2026 年 11 月 22 日，苏伊士运河（Suez Canal，`chokepoint1`）记录过境 33 次，估计过境货量为 1,720,069 公吨。

两类 CSV 的小计和总计均来自数据源，货量与各分项相加的结果可能略有差异。某个地点在某天没有对应行，表示该日无记录。空单元格表示缺失值（missing value），`0` 表示数据源报告的值为零。

## 发布频率与数据滞后（data lag）

PortWatch 每周二上午 9 点（美国东部时间，ET）发布更新，每次发布包含日级（daily）观测记录。回测的结束日期以实际下载数据中的最新 `date` 为准。[IMF PortWatch 数据与方法](https://portwatch.imf.org/pages/data-and-methodology)

以 2026 年 11 月 27 日查验的样本为例，Kingston 港最新观测日为 11 月 20 日（滞后 7 天），苏伊士运河为 11 月 22 日（滞后 5 天）。

## `openbb_imf.utils.port_watch_helpers`

本节对应项目锁定的版本 `openbb-imf==3.0.0`。异步（async）函数使用 `await` 调用。表中的方括号表示可选参数，其中 `active_only` 默认是 `False`，其余可选参数默认是 `None`。日期参数使用 `YYYY-MM-DD` 格式的字符串。[OpenBB IMF 3.0.0 发行版](https://pypi.org/project/openbb-imf/#release-files)

### 日级活动数据（daily activity）

| 异步函数 | 参数 | 用途与返回值 |
| --- | --- | --- |
| `get_daily_port_activity_data` | `port_id`, [`start_date`, `end_date`] | 查询单个港口每天的到港次数及进出口货量估计值。 |
| `get_daily_chokepoint_data` | `chokepoint_id`, [`start_date`, `end_date`] | 查询单个咽喉点每天的过境次数及过境货量估计值。 |
| `get_all_daily_port_activity_data` | 无 | 批量下载港口活动 CSV，返回字典列表。每个字典对应一行，日期是 Python `date` 对象。 |
| `get_all_daily_chokepoint_activity_data` | [`start_date`, `end_date`] | 并发查询本版本内置的 24 个咽喉点 ID，返回日级记录。 |

导出脚本使用两个单地点查询函数。它们按地点 ID 查询 ArcGIS，返回按 `date` 排序的字典列表。日期范围包含起止两天。只传开始日期时，结束日期默认为当天。只传结束日期时，开始日期默认为 `2019-01-01`。两者都省略时，查询可用的历史记录。导出脚本同时传入起止日期，并从返回的 `date` 字符串提取 `year`、`month` 和 `day`。[`portwatch.py`](portwatch.py)

### 地点查询（location lookup）

| 函数 | 调用方式 | 参数 | 用途与返回值 |
| --- | --- | --- | --- |
| `list_ports` | 异步（async） | 无 | 返回港口元数据（metadata），包括 ID、名称、国家代码和坐标。 |
| `get_ports` | 同步（sync） | 无 | 在工作线程（worker thread）中运行 `list_ports`，返回港口元数据。 |
| `list_countries` | 同步 | 无 | 每个国家代码对应一个选项，国家名称为 `label`，ISO3 代码为 `value`。 |
| `map_port_country_code` | 同步 | `country_code` | 根据 ISO3 代码返回去掉重音符号的国家名称。代码不受支持时抛出 `ValueError`。 |
| `get_port_ids_by_country` | 同步 | `country_code` | 根据 ISO3 代码返回用逗号分隔的港口 ID 字符串。没有匹配时返回空字符串。 |
| `get_port_id_choices` | 同步 | 无 | 返回港口选项，港口名称为 `label`，港口 ID 为 `value`。 |

### 贸易、集装箱与中断事件

| 异步函数 | 参数 | 用途与返回值 |
| --- | --- | --- |
| `get_country_daily_activity` | `iso3`, [`start_date`, `end_date`] | 返回国家级日度海运活动记录。 |
| `get_monthly_trade` | `iso3`, [`start_date`, `end_date`] | 根据国家或地区代码返回 TradeNow 月度指数（monthly index）。 |
| `get_container_metrics` | [`port_ids`, `metric`, `start_date`, `end_date`] | 返回集装箱指标（container metrics），每条记录包含 `metric`、`portid`、`date` 和 `value`。港口 ID 以元组（tuple）传入。结果跳过缺失值。 |
| `get_disruption_events` | [`iso3`, `eventtype`, `alertlevel`, `active_only`, `start_date`, `end_date`] | 按国家、事件类型、告警等级（alert level）、活跃状态或事件开始日期筛选中断事件（disruption events）。设为 `active_only=True` 时，仅返回没有结束日期或结束日期不早于查询时刻的事件。 |
| `get_disruption_sankey_edges` | `event_id`（整数） | 返回单个中断事件的运力转移连线（capacity spillover links），用于桑基图（Sankey diagram）。 |
| `get_tradenow_region_choices` | 无 | 返回 TradeNow 地区选项，地区名称为 `label`，ISO3 代码为 `value`。 |
| `get_container_port_choices` | 无 | 返回集装箱指标所覆盖的港口选项，港口名称为 `label`，大写港口 ID 为 `value`。 |
| `get_container_port_name_map` | 无 | 返回从大写港口 ID 到显示名称的映射字典。 |
| `get_sankey_event_choices` | 无 | 返回桑基图的中断事件选项。事件名称和已有的开始日期组成 `label`，事件 ID 以字符串形式作为 `value`。 |

## 导出示例

在 `imf_portwatch/` 目录运行以下命令。第一条命令将锁定的依赖安装到项目的虚拟环境（virtual environment）`.venv`。

```powershell
uv sync --locked --python 3.13
uv run --locked portwatch.py ports --location-id port572 --start 2026-11-19 --end 2026-11-27 --output kingston.csv
uv run --locked portwatch.py chokepoints --location-id chokepoint1 --start 2026-11-19 --end 2026-11-27 --output suez.csv
```
