# 妈妈专属记忆 v1.3.4 修改清单（嵌入模型切换 + 数据重置）

## 版本与标识
- `metadata.yaml`：`1.3.3` → `1.3.4`，desc 更新。
- `core/constants.py`：`PLUGIN_VERSION = "1.3.4"`，`EMBEDDING_MODEL = "qwen3-embedding:0.6b"`（原 `"bge-m3"`）；`EMBEDDING_DIM` 仍为 `1024`、`EMBEDDING_TIMEOUT` 仍为 `8`。
- `__init__.py`：`__version__` → `1.3.4`。
- `README.md`：当前版本 v1.3.4，新增 v1.3.4 更新说明，文档中的模型名统一改为 `qwen3-embedding:0.6b`。

## 代码改动
- `core/constants.py`：`EMBEDDING_MODEL` 常量改为 `qwen3-embedding:0.6b`；`LEGACY_CONFIG_DEFAULTS["embedding_model"]` 随之引用新常量。旧 `config` 里 `embedding_model: "bge-m3"` 的残留值不生效（v1.3.3 起该键已不读取配置）。
- `core/embedding.py`：模块文档改为 qwen3-embedding:0.6b；维度不匹配错误文案由固定 “BGE-M3 / bge-m3” 改为动态常量 `EMBEDDING_MODEL`。请求体 `model` 与 `expected_dim` 本就来自常量，自动切换模型。
- `main.py`：Ollama 健康检查日志由写死的 “Ollama BGE-M3” 改为动态 `EMBEDDING_MODEL`。
- `core/retrieval.py`：模块文档改述为 `qwen3-embedding:0.6b` 向量 + 关键词混合检索。
- `pages/memory/app.js` / `pages/memory/index.html`：Embedding 状态文案改为动态模型名 / “Embedding 正常/不可用”；`min_score` 提示不再绑定 bge-m3；测试按钮/提示改为“测试 Embedding / Embedding 连接正常”。
- `_conf_schema.json`：仅更新 `min_score.hint` 文案，不再写死 bge-m3 相似度说明；键数量仍为 31。
- `core/settings.py`：身份两键（`prod_platform_ids` / `persona_owner_ids`）增加插件私有持久化 `plugin_data/astrbot_plugin_mama_memory/identity.json`。原因：v1.3.3 把它们从 `_conf_schema.json` 移除后，AstrBot 保存/重载插件配置时会按 schema 剔除未知键，导致旧配置值丢失、身份校验 fail-closed。现在首次运行可从旧配置自动迁移到 `identity.json`，属性按「旧插件配置 → identity.json → 内置常量空串」读取；本机已验证身份两键可持久化到 `identity.json`。
- `tests/test_v133_config_slim.py`：期望常量更新为 `qwen3-embedding:0.6b`，新增模型切换与身份私有文件迁移用例（共 13 个用例）。

## 数据库与运行数据重置（按用户要求：留人设/设定/剧本，清记忆与对话，不留备份）
- `memory.db`（保留）：`documents` 中除 `diary` 外的 8 份（core_persona / 导入设定 / 事件池）与 `scripts` / `script_versions` / `document_versions`（非日记）/ `schema_meta` / `sqlite_sequence`。
- `memory.db`（清空）：`memories`、`memory_chunks`、`memory_history`、`memory_candidates`、`extraction_jobs`、`extraction_logs`、`retrieval_logs`、`rate_limits`、`knowledge_events`、`setting_knowledge_events`、`setting_unlocks`、`setting_unlock_runs`、`persona_proposals`、`persona_proposal_events`、`idem_ops`、`audit_events`、`session_state`、`event_state`、`setting_chunks`、`setting_index_meta`；删除 `documents` 中 `kind='diary'` 的日记文档及其 `document_versions` 与 `persona/imported/diary_*.md` 文件；`schema_meta.memory_seq` 归零、`setting_cache_generation` 递增。随后 `VACUUM` + WAL checkpoint。
- `mama_story`：删除 `prod/sessions`、`test/sessions` 下所有故事/回合历史/快照，删除 `growth/growth.db*`；`known_umos.json`、`runtime/sessions.json` 重置为空结构。
- `data_v4.db`（AstrBot）：清空 `conversations`、`conversations_v3`、`conversation_events`、`platform_message_history`、`platform_sessions`、`umo_aliases`；`VACUUM` + WAL checkpoint；保留 `personas`、`preferences`、统计等非会话配置。
- 无备份副本：清理 `astrbot_plugin_mama_memory/backups`、`exports`、`logs` 内容，操作过程不生成任何备份文件。

## 验证
- `python -m unittest discover -s tests -v`：12 个用例通过（见 `TEST_RESULTS_v1.3.4.txt`）。
- 待 `qwen3-embedding:0.6b` 可调用后以 `/api/embed` 实测向量维度（应为 1024，如有不同同步调整 `EMBEDDING_DIM`）。
