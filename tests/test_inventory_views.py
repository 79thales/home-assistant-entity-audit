"""Exercise the manager's actual inventory methods without an HA installation."""

import ast
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as Obj
import unittest


class InventoryViewsTest(unittest.TestCase):
    def test_retained_incidents_and_marketplace(self):
        """A missing cutoff or stale update must not break the entire panel."""
        path = Path(__file__).parents[1] / "custom_components/entity_audit/manager.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        methods = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
                   and node.name in ("get_entities", "get_hacs_repositories")]
        for method in methods:
            method.decorator_list = []
        now = datetime.now(timezone.utc)
        registry = Obj(entities={})
        helper = Obj(async_get=lambda hass: registry)
        scope = dict(er=helper, ar=helper, dr=helper, Any=object, timedelta=timedelta,
                     dt_util=Obj(utcnow=lambda: now), PROBLEM_STATES={"unavailable"},
                     STATE_UNAVAILABLE="unavailable", STATE_ON="on", STATE_OFF="off",
                     find_ip_address=lambda *args: None, find_mac_address=lambda *args: None,
                     _BACKUP_ATTRIBUTE_KEYS=[])
        exec(compile(ast.Module(body=methods, type_ignores=[]), str(path), "exec"), scope)
        state = Obj(state="on", attributes={"friendly_name": "Example", "installed_version": "1"}, last_changed=now)
        hass = Obj(states=Obj(async_entity_ids=lambda: ["sensor.example"], get=lambda key: state),
                   config=Obj(components={"marketplace"}))
        manager = Obj(hass=hass, _enabled=set(), _history={"sensor.example": [
            {"type": "problem", "timestamp": (now - timedelta(hours=h)).isoformat()}
            for h in (25, 12, 1)
        ]})
        self.assertEqual(scope["get_entities"](manager)[0]["recent_failures"], 2)
        registry.entities["update.example"] = Obj(entity_id="update.example", platform="marketplace")
        self.assertTrue(scope["get_hacs_repositories"](manager)["repositories"][0]["update_available"])
