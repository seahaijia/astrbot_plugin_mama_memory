"""v1.3.3 配置项瘦身单元测试（纯标准库，无需 AstrBot 运行时）。

运行方式（在插件根目录下）：
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

from astrbot_plugin_mama_memory.core.constants import (  # noqa: E402
    EMBEDDING_DIM,
    EMBEDDING_MODEL,
    LEGACY_CONFIG_DEFAULTS,
    PLUGIN_VERSION,
    SCHEMA_VERSION,
)
from astrbot_plugin_mama_memory.core.settings import Settings  # noqa: E402

REMOVED = [
    "inject_in_group",
    "learn_in_group",
    "free_play_mode",
    "reply_char_limit",
    "embedding_model",
    "embedding_dim",
    "embedding_timeout",
    "keyword_fallback",
    "extraction_max_retries",
    "extraction_timeout",
    "temporary_ttl_hours",
    "observation_ttl_days",
    "backup_keep",
    "auto_unlock_min_score",
    "auto_unlock_per_doc",
    "auto_unlock_max_candidates",
    "auto_unlock_max_per_run",
    "auto_unlock_min_overlap",
    "auto_unlock_include_event_pool",
    "auto_unlock_judge_timeout",
    "setting_chunk_chars",
    "setting_event_char_budget",
    "allow_unknown_persona",
    "prod_platform_ids",
    "persona_owner_ids",
]
EXPECTED_REMOVED_VALUES = {
    "inject_in_group": False,
    "learn_in_group": False,
    "free_play_mode": "off",
    "reply_char_limit": 0,
    "embedding_model": "qwen3-embedding:0.6b",
    "embedding_dim": 1024,
    "embedding_timeout": 8,
    "keyword_fallback": True,
    "extraction_max_retries": 1,
    "extraction_timeout": 60,
    "temporary_ttl_hours": 24,
    "observation_ttl_days": 14,
    "backup_keep": 10,
    "auto_unlock_min_score": 0.42,
    "auto_unlock_per_doc": 4,
    "auto_unlock_max_candidates": 30,
    "auto_unlock_max_per_run": 12,
    "auto_unlock_min_overlap": 0.35,
    "auto_unlock_include_event_pool": False,
    "auto_unlock_judge_timeout": 60,
    "setting_chunk_chars": 480,
    "setting_event_char_budget": 800,
    "allow_unknown_persona": False,
    "prod_platform_ids": "",
    "persona_owner_ids": "",
}
RETAINED = [
    "enabled",
    "owner_ids",
    "scope_mode",
    "persona_filter_enabled",
    "persona_id",
    "max_memories",
    "min_score",
    "memory_char_budget",
    "core_char_budget",
    "setting_char_budget",
    "history_char_budget",
    "dedupe_existing_persona",
    "extraction_enabled",
    "extraction_provider_id",
    "extraction_min_interval",
    "extraction_max_per_hour",
    "extraction_batch_size",
    "embedding_url",
    "format_guard",
    "debug",
    "setting_index_enabled",
    "setting_retrieval_enabled",
    "setting_top_k",
    "setting_min_score",
    "setting_retrieval_char_budget",
    "auto_unlock_enabled",
    "proactive_event_enabled",
    "proactive_cooldown_turns",
    "proactive_random_every",
    "prefix_cache_mode",
    "diary_interval_turns",
]


def load_schema() -> dict:
    return json.loads((ROOT / "_conf_schema.json").read_text(encoding="utf-8"))


class TestSchemaSlimming(unittest.TestCase):
    def test_schema_has_exactly_31_retained_keys(self) -> None:
        schema = load_schema()
        self.assertEqual(len(schema), 31)
        self.assertEqual(list(schema.keys()), RETAINED)
        self.assertEqual(set(schema) & set(REMOVED), set())

    def test_required_retained_keys_still_present(self) -> None:
        schema = load_schema()
        for key in (
            "prefix_cache_mode",
            "extraction_provider_id",
            "proactive_event_enabled",
            "proactive_cooldown_turns",
            "proactive_random_every",
            "diary_interval_turns",
            "format_guard",
            "auto_unlock_enabled",
            "embedding_url",
        ):
            self.assertIn(key, schema)
            self.assertIn("default", schema[key])

    def test_removed_defaults_constants_match_spec(self) -> None:
        self.assertEqual(set(LEGACY_CONFIG_DEFAULTS), set(REMOVED))
        self.assertEqual(LEGACY_CONFIG_DEFAULTS, EXPECTED_REMOVED_VALUES)

    def test_database_schema_version_unchanged(self) -> None:
        self.assertEqual(SCHEMA_VERSION, 4)

    def test_embedding_model_switched_to_qwen3(self) -> None:
        self.assertEqual(EMBEDDING_MODEL, "qwen3-embedding:0.6b")
        self.assertEqual(EMBEDDING_DIM, 1024)
        self.assertEqual(LEGACY_CONFIG_DEFAULTS["embedding_model"], "qwen3-embedding:0.6b")
        self.assertEqual(PLUGIN_VERSION, "1.3.4")


class TestSettingsCompatibility(unittest.TestCase):
    def _legacy_config(self) -> dict:
        cfg = {k: v.get("default") for k, v in load_schema().items()}
        cfg.update(
            {
                # 刻意写入与固定常量相冲突的旧残留值
                "inject_in_group": True,
                "learn_in_group": True,
                "free_play_mode": "default",
                "reply_char_limit": 120,
                "embedding_model": "other-model",
                "embedding_dim": 768,
                "embedding_timeout": 99,
                "keyword_fallback": False,
                "extraction_max_retries": 5,
                "extraction_timeout": 5,
                "temporary_ttl_hours": 1,
                "observation_ttl_days": 1,
                "backup_keep": 1,
                "auto_unlock_min_score": 0.99,
                "auto_unlock_per_doc": 1,
                "auto_unlock_max_candidates": 1,
                "auto_unlock_max_per_run": 1,
                "auto_unlock_min_overlap": 0.99,
                "auto_unlock_include_event_pool": True,
                "auto_unlock_judge_timeout": 1,
                "setting_chunk_chars": 999,
                "setting_event_char_budget": 1,
                "allow_unknown_persona": True,
                # 保留键的旧值仍应生效（行为不变）
                "enabled": False,
                "prefix_cache_mode": False,
                "proactive_cooldown_turns": 4,
                # 既有部署的身份键（必须继续兼容读取，避免 fail-closed）
                "prod_platform_ids": "prod_platform",
                "persona_owner_ids": "1000000001",
            }
        )
        return cfg

    def test_residual_removed_values_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(Path(tmp), self._legacy_config())
            for key, expected in EXPECTED_REMOVED_VALUES.items():
                if key in {"prod_platform_ids", "persona_owner_ids"}:
                    continue
                self.assertEqual(settings.get(key), expected, key)
            # as_dict / defaults 不再暴露被删键
            for key in REMOVED:
                self.assertNotIn(key, settings.as_dict())
                self.assertNotIn(key, settings.defaults)
            # editable_fields 与 schema 完全一致，不含被删键
            field_keys = [f["key"] for f in settings.editable_fields()]
            self.assertEqual(field_keys, RETAINED)
            # 保留键仍按旧配置生效
            self.assertFalse(settings.get("enabled"))
            self.assertFalse(settings.get("prefix_cache_mode"))
            self.assertEqual(settings.get("proactive_cooldown_turns"), 4)

    def test_update_cannot_write_removed_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(Path(tmp), self._legacy_config())
            values = settings.update(
                {"free_play_mode": "default", "embedding_dim": 768, "debug": True}
            )
            self.assertNotIn("free_play_mode", values)
            self.assertNotIn("embedding_dim", values)
            self.assertTrue(values["debug"])
            self.assertEqual(settings.get("free_play_mode"), "off")
            self.assertEqual(settings.get("embedding_dim"), 1024)

    def test_identity_compat_keeps_existing_story_linkage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(Path(tmp), self._legacy_config())
            self.assertEqual(settings.prod_platform_ids, "prod_platform")
            self.assertEqual(settings.persona_owner_ids, "1000000001")
            self.assertEqual(settings.get("prod_platform_ids"), "prod_platform")
            self.assertEqual(settings.get("persona_owner_ids"), "1000000001")
            self.assertTrue(settings.identity_configured)

    def test_identity_values_migrate_to_private_file_and_survive_config_prune(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first = Settings(
                Path(tmp),
                {"enabled": True, "prod_platform_ids": "prod_platform", "persona_owner_ids": "1000000001"},
            )
            self.assertEqual(first.prod_platform_ids, "prod_platform")
            self.assertEqual(first.persona_owner_ids, "1000000001")
            identity_file = Path(tmp) / "identity.json"
            self.assertTrue(identity_file.exists())
            stored = json.loads(identity_file.read_text(encoding="utf-8"))
            self.assertEqual(stored["prod_platform_ids"], "prod_platform")
            self.assertEqual(stored["persona_owner_ids"], "1000000001")
            # 模拟 AstrBot 按新 schema 重写配置、剔除身份键后的下一次启动
            second = Settings(Path(tmp), {"enabled": True, "owner_ids": "1000000001"})
            self.assertEqual(second.prod_platform_ids, "prod_platform")
            self.assertEqual(second.persona_owner_ids, "1000000001")
            self.assertTrue(second.identity_configured)

    def test_identity_defaults_fall_back_to_empty_constants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings(Path(tmp), {"enabled": True, "owner_ids": "1000000001"})
            self.assertEqual(settings.prod_platform_ids, "")
            self.assertEqual(settings.persona_owner_ids, "")
            self.assertEqual(settings.get("prod_platform_ids"), "")
            self.assertEqual(settings.get("persona_owner_ids"), "")
            # 空值仍为 fail-closed，与 v1.3.2 一致
            self.assertFalse(settings.identity_configured)


class TestSourceAndWebPage(unittest.TestCase):
    def test_no_python_source_directly_reads_removed_keys(self) -> None:
        patterns = [
            re.compile(r'(?:self\.)?settings\.get\(\s*["\'](' + "|".join(REMOVED) + r')["\']'),
            re.compile(r'(?:self\.)?settings\[\s*["\'](' + "|".join(REMOVED) + r')["\']\s*\]'),
            re.compile(r'(?:self\.)?config\.get\(\s*["\'](' + "|".join(REMOVED) + r')["\']'),
        ]
        offenders: list[str] = []
        for path in ROOT.rglob("*.py"):
            rel = path.relative_to(ROOT).as_posix()
            if rel.startswith("tests/") or rel == "core/constants.py":
                continue
            text = path.read_text(encoding="utf-8-sig")
            for pat in patterns:
                for m in pat.finditer(text):
                    offenders.append(f"{rel}: {m.group(0)}")
        self.assertEqual(offenders, [])

    def test_page_api_removed_embedding_validators(self) -> None:
        text = (ROOT / "core" / "page_api.py").read_text(encoding="utf-8")
        self.assertNotIn('if "embedding_model" in data', text)
        self.assertNotIn('if "embedding_dim" in data', text)
        self.assertNotIn('self.settings.get("backup_keep")', text)

    def test_appjs_fallback_selectors_match_schema(self) -> None:
        app = (ROOT / "pages" / "memory" / "app.js").read_text(encoding="utf-8")
        start = app.index("const SETTING_DEFS = [")
        end = app.index("];", start)
        block = app[start:end]
        keys = re.findall(r'^\s*\["([a-zA-Z0-9_]+)",', block, flags=re.M)
        self.assertEqual(keys, RETAINED)
        for key in REMOVED:
            self.assertNotIn(f'["{key}"', block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
