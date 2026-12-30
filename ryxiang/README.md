# ryxiang 自维护部分

这个目录是 ryxiang 个人 fork 用到的自动化脚本，不属于上游内容，同步上游时不会被覆盖。

## 文件说明

| 文件 | 作用 |
| :--- | :--- |
| `build_templates.py` | 用上游基础模板生成 `cfg/ryxiang_Clash.ini` 和 `cfg/ryxiang_Clash_Fallback.ini`（末尾自动调用 `build_verge_script.py`） |
| `build_verge_script.py` | 从 `cfg/ryxiang_Clash.ini` 自动生成 Clash Verge 全局扩展脚本 `verge_global_script.js`（INI 变更后 JS 同步重建） |
| `verge_global_script.js` | Clash Verge 全局脚本（自动生成，勿手改）：规则/策略组对齐 ryxiang 模板，含住宅链式、RX_ALL_NODES 展开、空组兑底、AI 两组住宅置顶；粘贴到 Verge → 全局扩展脚本使用 |
| `build_yaml_template.py` | 从 `cfg/ryxiang_Clash.ini` 自动生成 mihomo 原生 YAML 手机模板 `ryxiang_mobile.yaml`（INI 变更后同步重建） |
| `ryxiang_mobile.yaml` | 手机端（ClashBox / CMFA 等）直接导入的配置模板（自动生成，勿手改）：组用 mihomo 原生 filter/include-all，订阅走 proxy-providers（导入后编辑填机场订阅 URL），不依赖客户端内置转换器 |
| `substore-rename.js` | Sub-Store 节点处理脚本（合并版，勿手改）：基于上游 `script/sub-store/sub-store-node-name-normalizer.js`（ISO 3166 + CLDR 识别引擎）扩展：内置无用节点清理（默认开启，clean=false 关）、机场前缀 `name`、字段保留 `blkey`（支持 kw>替换词，幂等）；家宽输出「日本家宽 01」统一编号；未识别节点保持原名。上游更新 normalizer 时需手动合并 |
| `sync_upstream.py` | 把上游快照同步进本仓库（除 ryxiang 自维护部分外，全部按上游覆盖） |
| `../.github/workflows/sync-upstream-ryxiang.yml` | GitHub Actions 工作流：定时 / 手动触发「同步上游 → 重建模板与 Verge 脚本 → 提交」 |

## 自动流程

`Sync upstream & rebuild ryxiang templates` 每天北京时间 03:40 跑一次（也能在 Actions 页面手动 Run workflow）：

1. 下载上游 `Aethersailor/Custom_OpenClash_Rules` 的 main 快照；
2. `sync_upstream.py`：除 `cfg/ryxiang_*.ini`、`ryxiang/`、本工作流外，全部文件按上游覆盖 / 新增 / 删除（子模块不动）；
3. `build_templates.py`：以 `cfg/Custom_Clash.ini`、`cfg/Custom_Clash_Fallback.ini` 为底，生成两份 ryxiang 模板并自检；
4. 有变化就提交并推送（提交信息带上游 commit 短哈希）。

## 生成规则（相对上游基础模板的改动）

1. **⏬ PT站点**
   - 规则：在「🛒 国外电商」规则后插入 `ruleset=⏬ PT站点,[]GEOSITE,category-pt`；
   - 策略组：放在「🎮 Steam」后；类型随模板（普通版 `select`、Fallback 版 `fallback`），
     成员照抄 Full 模板，剔除本模板没有的组，并把 `🎯 全球直连` 放在第一个。
2. **新增两个地区组**
   - `🌐 其他地区`（url-test）：排除六大地区组（港 / 美 / 日 / 新 / 台 / 韩）和家宽节点，正则由地区组正则 + 家宽关键词自动拼出来；
   - `🏠 家宽节点`（url-test）：`(?i)(?:家宽|家庭宽带|住宅|Residential)`。
   - 两者放在 `🎯 全球直连` 组之前。
3. **业务组补成员**：凡引用了 `🇰🇷 韩国节点` 的组，在它后面补 `🌐 其他地区`、`🏠 家宽节点`。
4. **去掉兜底 `.*`**：除 `🚀 手动选择` 外，所有业务组末尾的 `.*` 去掉；Fallback 模板里的“排除六大地区”长正则一并去掉（由 `🌐 其他地区` 组代替）。
5. **台湾组改名**：`🇼🇸 台湾节点` → `🇹🇼 台湾节点`（地区正则里仍保留 `🇼🇸`，兼容旧节点命名）。
6. **地区顺序自定义**（`build_templates.py` 里的 `REGION_ORDER`）：
   - `🤖 ChatGPT`、`🤖 AI服务`：美国 → 新加坡 → 日本 → 香港 → 台湾 → 韩国
   - `📹 YouTube`：香港第一（香港 → 美国 → 日本 → 新加坡 → 台湾 → 韩国）
   - 其余业务组沿用上游顺序。
7. **流媒体组香港第二**（`STREAM_HK_SECOND`）：`Netflix / HBO / DisneyPlus / AppleTV+ / PrimeVideo / Spotify / Emby`
   七个组，`🇭🇰 香港节点` 固定第二位，其余成员相对顺序不变。
8. **漏网之鱼直连第一**（`DIRECT_FIRST_GROUPS`）：`🐟 漏网之鱼` 的 `🎯 全球直连` 固定第一位
   （与 Full 模板同思路，漏网流量默认直连）。

## 本地手动运行

```bash
# 在仓库根目录
python3 ryxiang/build_templates.py                       # 只用现有模板重建两份 ini
python3 ryxiang/sync_upstream.py /path/to/upstream-repo   # 先同步上游快照，再跑上面的命令
```

`build_templates.py` 只依赖 Python 标准库；生成后会自检（引用都能找到、必需组都在、PT 组第一个是直连）。
上游模板万一改结构导致生成失败，工作流会直接报错、不提交，届时看日志改这个脚本即可。
