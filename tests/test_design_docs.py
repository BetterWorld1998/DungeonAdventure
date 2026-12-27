"""设计文档一致性回归测试（GDD v1.3 / 实施计划 v1.3）。

不依赖 Godot 运行时，可用标准库直接运行：
    python -m unittest discover -s tests -p "test_design_docs.py" -v
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GDD = (ROOT / "docs" / "01_垂直切片GDD.md").read_text(encoding="utf-8")
PLAN = (ROOT / "docs" / "02_切片实施与验证计划.md").read_text(encoding="utf-8")


class DesignDocsVersionTest(unittest.TestCase):
    def test_versions_aligned(self) -> None:
        self.assertIn("v1.3，探索节奏、FOE 交互与恢复/商店规则修订", GDD)
        self.assertIn("《01_垂直切片GDD.md》（v1.3）", PLAN)
        self.assertIn("计划版本：v1.3", PLAN)
        self.assertIn("4.8 Stable", PLAN)

    def test_stale_contradictions_removed(self) -> None:
        stale = [
            r"总计约 1428",
            r"1428 EXP",
            r"视野发现强制",
            r"游戏不暂停",
            r"全队占位",
            r"不因此自动删除",
            r"转向与开地图也计 tick",
        ]
        for pattern in stale:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, GDD))
                self.assertIsNone(re.search(pattern, PLAN))


class ActionEconomyTest(unittest.TestCase):
    def test_free_and_tick_actions(self) -> None:
        self.assertIn("左/右转 90° 不计 tick", GDD)
        self.assertIn("打开/关闭地图不计 tick", GDD)
        self.assertIn("**原地等待**：不移动、不转向，消耗 1 tick", GDD)
        self.assertIn("地图打开期间世界冻结、FOE 不移动", GDD)
        self.assertIn("耗 tick 的玩家动作", PLAN)
        self.assertIn("转向与开关地图不经过 tick 推进", PLAN)

    def test_plan_has_action_economy_case(self) -> None:
        self.assertIn("原地等待后 tick+1、位置与朝向不变", PLAN)
        self.assertIn("地图打开期间不结算任何 tick", PLAN)


class SnapshotLifecycleTest(unittest.TestCase):
    def test_midrun_save_survives_restart(self) -> None:
        self.assertIn("快照跨关闭游戏保留", GDD)
        self.assertIn("中途退出、意外中断或关闭游戏都不会白费本趟进度", GDD)
        self.assertIn("模拟关闭并重启", PLAN)

    def test_snapshot_invalidated_on_settlement(self) -> None:
        self.assertIn("本次远征因**全灭、主动撤退回城或通关**结束时，该远征快照即刻作废", GDD)
        self.assertIn("作废本次远征快照", PLAN)
        self.assertIn("全灭/撤退/通关后旧远征快照作废不可读", PLAN)
        self.assertIn("结算后不得通过旧档规避清空/70% 掉落", PLAN)


class FoeRulesTest(unittest.TestCase):
    def test_sight_alert_pursuit_contact(self) -> None:
        self.assertIn("视野锥发现玩家 → 进入警戒/追击状态", GDD)
        self.assertIn("**可以穿转角**", GDD)
        self.assertIn("只有双方同格、FOE 踏到玩家格或玩家踏到 FOE 格时，才强制进入战斗", GDD)
        self.assertIn("追击持续最多 4 tick", GDD)
        self.assertIn("原巡逻路线上最近的 waypoint", GDD)
        self.assertIn("玩家与 FOE **不能互相穿过**", GDD)

    def test_last_seen_marker(self) -> None:
        self.assertIn("**最后目击格**（空心底色标记）", GDD)
        self.assertIn("只在再次看见 FOE 时刷新", GDD)
        self.assertIn("不实时追踪", GDD)
        self.assertIn("FOE 离开后标记仍在原格", PLAN)

    def test_narrow_corridor_and_blockade(self) -> None:
        self.assertIn("**狭窄通道**指垂直于通行方向的左右两侧均为不可移动地块、宽度仅 1 格的通道", GDD)
        self.assertIn("五人队伍在迷宫中共用玩家所在的一个格", GDD)
        self.assertIn("不要求队员分占五格", GDD)
        self.assertIn("封锁其移动 1 tick", GDD)

    def test_lure_and_incense(self) -> None:
        self.assertIn("「引敌」是主动技能", GDD)
        self.assertIn("探索中诱导 FOE 偏离 waypoint 1–2 格", GDD)
        self.assertIn("「引魂香」（据点商店购买）", GDD)
        self.assertIn("以最短路径前往诱导目标点", GDD)


class JobsTest(unittest.TestCase):
    def test_active_and_passive_skills(self) -> None:
        self.assertIn("探路（**被动**：本层视野 +1", GDD)
        self.assertIn("识宝（**被动**：采集/锻造加成）", GDD)
        self.assertIn("引敌（主动：战斗中为挑衅，探索中诱导 FOE", GDD)
        self.assertIn("影卫「探路」为被动", PLAN)
        self.assertIn("阵师「识宝」为被动", PLAN)
        self.assertIn("剑修「引敌」为主动", PLAN)


class RecoveryShopTest(unittest.TestCase):
    def test_recovery_points(self) -> None:
        self.assertIn("| 回据点 | 存活队员 HP/MP 回满", GDD)
        self.assertIn("| 存档点 | 恢复队伍 HP/MP（回满）", GDD)
        self.assertIn("| 战斗胜利 | 不恢复 HP/MP |", GDD)
        self.assertIn("| 升级 | 升级结算后恢复 HP/MP |", GDD)
        self.assertIn("HP 归 0 即倒地", GDD)
        self.assertIn("只能使用**复活道具**复活", GDD)
        self.assertIn("### 4.5 恢复、倒地与商店（v1.3）", GDD)

    def test_shop_items(self) -> None:
        self.assertIn("**商店（据点）**：出售恢复道具、复活道具与引魂香", GDD)
        self.assertIn("data/items.tres", GDD)
        self.assertIn("data/shop.tres", GDD)
        self.assertIn("据点商店", PLAN)

    def test_plan_has_recovery_case(self) -> None:
        self.assertIn("回据点后存活队员 HP/MP 回满但倒地者仍倒地", PLAN)
        self.assertIn("普通战斗胜利后 HP/MP 保持战后值", PLAN)
        self.assertIn("5 人全倒地 = 全灭", PLAN)


class StatsTest(unittest.TestCase):
    def test_six_base_stats_and_exp(self) -> None:
        self.assertIn("6 项基础属性", GDD)
        self.assertIn("`HP`、`MP` 为派生资源", GDD)
        self.assertIn("Lv1→7 累计 **1378 EXP**", GDD)
        self.assertIn("普通 420–1080、含 FOE 600–1560", PLAN)


if __name__ == "__main__":
    unittest.main()
