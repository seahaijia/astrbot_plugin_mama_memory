# 妈妈专属记忆 v1.3.3 修改清单（配置项瘦身）

## 版本与标识
- `metadata.yaml`：版本 `1.3.2` → `1.3.3`，更新 desc。
- `core/constants.py`：`PLUGIN_VERSION` `1.3.1` → `1.3.3`。
- `__init__.py`：`__version__` `1.3.1` → `1.3.3`。
- `README.md`：当前版本改 v1.3.3，新增 v1.3.3 更新说明；重写「4. 配置」章节为 31 项新 schema + 固定常量说明。

## 一、彻底禁用 / 固定（4 项，从 schema 与设置页移除）
- `inject_in_group = False`（代码常量 `INJECT_IN_GROUP`）
- `learn_in_group = False`（代码常量 `LEARN_IN_GROUP`）
- `free_play_mode = "off"`（代码常量 `FREE_PLAY_MODE`，已由 Story 的 `improv_outline_enabled` 替代）
- `reply_char_limit = 0`（代码常量 `REPLY_CHAR_LIMIT`，交给 Story 动态控制字数）

## 二、改为代码内置常量并从 schema / 设置页隐藏（21 项）
- Embedding / 检索：`embedding_model="bge-m3"`、`embedding_dim=1024`、`embedding_timeout=8`、`keyword_fallback=True`
- 提取：`extraction_max_retries=1`、`extraction_timeout=60`
- 生命周期 / 备份：`temporary_ttl_hours=24`、`observation_ttl_days=14`、`backup_keep=10`
- 自动解锁：`auto_unlock_min_score=0.42`、`auto_unlock_per_doc=4`、`auto_unlock_max_candidates=30`、`auto_unlock_max_per_run=12`、`auto_unlock_min_overlap=0.35`、`auto_unlock_include_event_pool=False`、`auto_unlock_judge_timeout=60`
- 设定索引：`setting_chunk_chars=480`、`setting_event_char_budget=800`
- 人格 / 身份：`allow_unknown_persona=False`、`prod_platform_ids=""`、`persona_owner_ids=""`

> 合计移除 25 个键（第一组 4 项 + 第二组逐项实为 21 键）。`_conf_schema.json` 从 56 项变为 31 项。

## 三、代码改动
- `core/constants.py`：新增 25 个命名默认值常量、`LEGACY_CONFIG_DEFAULTS`（旧键 → 常量映射）与 `LEGACY_IDENTITY_CONFIG_KEYS`。
- `core/settings.py`：
  - `DEFAULTS`、`_INT_KEYS`、`_FLOAT_KEYS`、`_BOOL_KEYS`、`_STR_KEYS` 移除全部被删键；
  - `Settings.get()` 对被删键直接返回 `LEGACY_CONFIG_DEFAULTS` 常量，不再被旧配置残留值覆盖；
  - `Settings.update()` / `as_dict()` / `defaults` / `editable_fields()` 不含被删键；
  - 身份键兼容：`prod_platform_ids` / `persona_owner_ids` 属性仍通过 `config_value()` 读取旧插件配置中已部署的值，缺省回退常量空串；`Settings.get()` 两键返回对应属性。这样既有已部署的身份配置不会因空值触发 fail-closed 而中断记忆注入/写入与 Story 成长审批。
- `core/injector.py`：`reply_char_limit` → `REPLY_CHAR_LIMIT`；`setting_event_char_budget` → `SETTING_EVENT_CHAR_BUDGET`（2 处）；`free_play_mode` → `FREE_PLAY_MODE`（固定 `off`，不再注入临场自由空间块）。
- `core/embedding.py`：`embedding_model` / `embedding_dim` / `embedding_timeout`（含超时错误文案）→ 常量。
- `core/retrieval.py`：`keyword_fallback` → `KEYWORD_FALLBACK`。
- `core/extractor.py`：`extraction_max_retries` → `EXTRACTION_MAX_RETRIES`；`extraction_timeout` → `EXTRACTION_TIMEOUT`。
- `core/unlock.py`：7 个 `auto_unlock_*` 固定键 → 对应命名常量。
- `core/setting_index.py`：3 处 `embedding_dim` → `EMBEDDING_DIM`；2 处 `setting_chunk_chars` → `SETTING_CHUNK_CHARS`。
- `core/page_api.py`：`backup_keep` → `BACKUP_KEEP`（2 处）；删除设置保存接口中 `embedding_model` / `embedding_dim` 校验分支。
- `main.py`：`extraction_timeout`（EventConfirmService 超时）→ `EXTRACTION_TIMEOUT`；`embedding_model` 启动日志 → `EMBEDDING_MODEL`；`_should_handle` 群聊分支使用 `LEARN_IN_GROUP` / `INJECT_IN_GROUP`；`allow_unknown_persona` → `ALLOW_UNKNOWN_PERSONA`（固定 `False`）。
- `pages/memory/app.js`：`SETTING_DEFS` 兜底字段按新 `_conf_schema.json` 重建为 31 项，移除 25 个旧键。

## 四、未改动（保持兼容）
- `core/db.py`：数据库 schema（`SCHEMA_VERSION = 4`）、表结构、列、索引、迁移逻辑完全未动。
- 现有数据库文件、`plugin_data` 目录结构、事件状态机、检索/注入/提取/解锁/提案逻辑与 Story 联动接口未动。
- 其余 31 个配置项（`prefix_cache_mode`、`extraction_provider_id`、`proactive_*`、`diary_interval_turns`、`format_guard`、`auto_unlock_enabled`、`embedding_url` 等）全部保留，读取路径与默认不变。

## 五、测试与校验
- 新增 `tests/test_v133_config_slim.py`（11 个 unittest 用例）：schema 键集合、固定常量值、旧配置残留忽略、设置更新、身份兼容、源码无直接读取被删键、页面兜底字段一致性、`SCHEMA_VERSION` 未变。
- 结果见 `TEST_RESULTS_v1.3.3.txt`：`Ran 11 tests ... OK`。
- 包内 `SHA256SUMS.txt`（插件根目录）与发布目录 `SHA256SUMS.txt`（zip / 测试结果）。
