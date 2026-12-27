"""设计文档一致性回归测试（GDD v1.4 / 实施计划 v1.4）。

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
        self.assertIn("v1.4，FOE 感知/状态机、探索技能与商店经济数值落定", GDD)
        self.assertIn("《01_垂直切片GDD.md》（v1.4）", PLAN)
        self.assertIn("计划版本：v1.4", PLAN)
        self.assertIn("4.8 Stable", PLAN)
        self.assertIn("### 4.4 敌人与 FOE（v1.4 数值锁定）", GDD)
        self.assertIn("### 5.4 GDD v1.4 关键规则验收用例", PLAN)

    def test_stale_contradictions_removed(self) -> None:
        stale = [
            r"总计约 1428",
            r"1428 EXP",
            r"视野发现强制",
            r"游戏不暂停",
            r"全队占位",
            r"不因此自动删除",
            r"转向与开地图也计 tick",
            r"偏离 waypoint 1–2 格",
            r"偏离原路线 1–2 格",
            r"若没有发现玩家",
            r"被引离的 FOE 途中未发现玩家时",
            r"封锁其移动 1 tick",
            r"满足站位并施放阵师",
            r"视野锥发现玩家 → 进入警戒/追击状态",
            r"追击持续最多 4 tick",
            r"只能使用\*\*复活道具\*\*复活",
            r"### 4\.5 恢复、倒地与商店（v1\.3）",
            r"v1\.3 新增规则参数未定",
            r"### 5\.4 GDD v1\.3 关键规则验收用例",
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
        self.assertIn("探索态使用任意道具、探索态施放引敌/破甲阵/引魂香", GDD)
        self.assertIn("探索态使用道具/施放主动技能耗 1 tick 并推进世界", PLAN)

    def test_items_use_ticks(self) -> None:
        self.assertIn("战斗内使用道具消耗使用者的该回合行动；探索态使用道具耗 1 tick 并推进世界", GDD)
        self.assertIn("**所有道具消耗 1 tick**：探索态使用推进世界；战斗内使用消耗该队员当回合行动。", GDD)
        self.assertIn("探索态施放引敌/破甲阵/引魂香、探索态使用任意道具各耗 1 tick 并推进世界", PLAN)
        self.assertIn("战斗内使用道具只消耗该队员当回合行动", PLAN)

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
    def test_perception(self) -> None:
        self.assertIn("视觉：**90° 视锥、视距 3 格**；视线遇墙截断。", GDD)
        self.assertIn("**背身 ≥2 格不触发视觉；贴身 1 格无视朝向必被发现。**", GDD)
        self.assertIn("听觉：玄甲傀将 **2 格**、噬魂灯 **3 格**", GDD)
        self.assertIn("任一感知命中 → FOE 的 PATROL 转入 ALERT", GDD)
        self.assertIn("**两只 FOE 独立结算**各自的状态机、计时与感知", GDD)
        self.assertIn("**不连锁告警**另一只", GDD)
        self.assertIn("玄甲傀将 90° 视锥/视距 3 格/听觉 2 格；噬魂灯 90° 视锥/视距 3 格/听觉 3 格", PLAN)
        self.assertIn("一只进入 ALERT/CHASE 不连锁告警另一只", PLAN)

    def test_state_machine(self) -> None:
        for state in ("PATROL", "ALERT", "CHASE", "RETURN", "LURED", "ARRIVED", "BLOCKED"):
            with self.subTest(state=state):
                self.assertIn(f"| **{state}** |", GDD)
        self.assertIn("| **ALERT** | 停下告警 1 tick | 告警结束 → CHASE |", GDD)
        self.assertIn("| **CHASE** | 以最短路径追击玩家，可穿转角；最多 4 tick | 与玩家同格 → 强制 FOE 战；满 4 tick 仍未接触 → RETURN |", GDD)
        self.assertIn("| **RETURN** | 以最短路径返回**原巡逻路线上最近的 waypoint**，最多 8 tick；途中再次感知玩家 → ALERT | 抵达 waypoint → PATROL，**继续原序列下一个 waypoint，不回头** |", GDD)
        self.assertIn("| **LURED** | 被引敌/引魂香诱导，**忽略视觉/听觉**，沿最短路径前往目标格 | 抵达目标格 → ARRIVED；与玩家同格 → 强制 FOE 战 |", GDD)
        self.assertIn("| **ARRIVED** | 到达目标格后停 1 tick、恢复感知 | 停 1 tick 后 → RETURN 回原路线 |", GDD)
        self.assertIn("| **BLOCKED** | 在 FOE 移动阶段「试图进入阵眼格」的合法性检查中被封锁 1 tick", GDD)
        self.assertIn("PATROL 感知玩家 → ALERT 停 1 tick 告警 → CHASE 最多 4 tick", PLAN)
        self.assertIn("满 4 tick 未接触 → RETURN", PLAN)
        self.assertIn("RETURN 最多 8 tick 回原路线最近 waypoint → PATROL 继续原序列下一 waypoint、不回头", PLAN)

    def test_contact_and_last_seen_marker(self) -> None:
        self.assertIn("玩家与 FOE **不能互相穿过**", GDD)
        self.assertIn("只有双方同格、FOE 踏到玩家格或玩家踏到 FOE 格时，才强制进入战斗（FOE 战不可撤退）；LURED 期间同格仍强制战斗。", GDD)
        self.assertIn("**最后目击格**（空心底色标记）", GDD)
        self.assertIn("只在再次看见 FOE 时刷新", GDD)
        self.assertIn("不实时追踪", GDD)
        self.assertIn("FOE 离开后标记仍在原格", PLAN)
        self.assertIn("玩家与 FOE 尝试对穿时互相阻挡、不发生换位", PLAN)
        self.assertIn("LURED 期间同格仍强制战斗", PLAN)

    def test_lure_and_incense(self) -> None:
        self.assertIn("| **剑修「引敌」（探索态）** | 主动；在**曼哈顿距离 ≤4 格**内选 1 只 FOE；目标点**固定为施放时玩家当前格** | **MP 8 + 1 tick + 冷却 6 tick** | 目标 FOE → LURED |", GDD)
        self.assertIn("| **引魂香** | 在**已自动记录地图**上任选可通行诱饵格：距玩家 **2–6 格**、距目标 FOE **≤3 格**，且非入口厅/存档龛 | **1 个引魂香 + 1 tick** | 目标 FOE → LURED |", GDD)
        self.assertIn("两者均令 FOE 进入 **LURED**：期间**忽略视觉/听觉**", GDD)
        self.assertIn("以最短路径前往目标格；但同格仍强制战斗", GDD)
        self.assertIn("到达后进入 **ARRIVED**：停 1 tick 恢复感知 → **RETURN** 回原路线。", GDD)
        self.assertIn("**目标非法时 UI 置灰，不扣资源与 tick。**", GDD)
        self.assertIn("战斗中的「引敌」仍是挑衅（强制吸引物理攻击），不进入 LURED。", GDD)
        self.assertIn("探索态剑修引敌：曼哈顿 ≤4 格内选 1 只 FOE、目标点固定为施放时玩家当前格，耗 MP 8 + 1 tick、冷却 6 tick", PLAN)
        self.assertIn("引魂香：在已自动记录地图上任选可通行诱饵格（距玩家 2–6 格、距 FOE ≤3 格、非入口厅/存档龛），耗 1 个 + 1 tick", PLAN)
        self.assertIn("LURED 忽略视觉/听觉，沿最短路径前往目标格；到达后 ARRIVED 停 1 tick 恢复感知 → RETURN 回原路线", PLAN)
        self.assertIn("目标非法时 UI 置灰、不扣资源与 tick", PLAN)

    def test_narrow_corridor_and_blockade(self) -> None:
        self.assertIn("**狭窄通道**：指垂直于通行方向的左右两侧均为不可移动地块、宽度仅 1 格的通道", GDD)
        self.assertIn("五人队伍在迷宫中共用玩家所在的一个格，全队站在该格即封住整个通道截面（不要求队员分占五格）", GDD)
        self.assertIn("探索态破甲阵消耗 **MP 10 + 1 tick**，在**玩家前方相邻格**布下阵眼；阵眼持续 **4 tick**，同场最多存在 **1 个**。**站位本身不自动触发**，必须主动施放。", GDD)
        self.assertIn("**施放瞬间 FOE 已站在该格**：改为**直接对该 FOE 施加破甲**。", GDD)
        self.assertIn("封锁 1 tick **精确发生在 FOE 移动阶段「试图进入阵眼格」的合法性检查时**（进入 BLOCKED），**不是** FOE 已在通道内准备移动时触发。", GDD)
        self.assertIn("若（a）玩家队伍位于窄道格，且（b）该 FOE 的可逃邻格数 = 0 → **围堵成功**，我方获得**下场战斗首回合先手 + 破甲入场**；不满足则**仅封锁 1 tick**，不给先手与破甲。", GDD)
        self.assertIn("先手/入场修正：探索态围堵成功 → **下场战斗首回合先手 + 破甲入场**", GDD)
        self.assertIn("探索态主动施放破甲阵耗 MP 10 + 1 tick，在玩家前方相邻格布阵眼（持续 4 tick、同场最多 1 个）", PLAN)
        self.assertIn("施放瞬间 FOE 已站该格则改为直接对该 FOE 施加破甲", PLAN)
        self.assertIn("封锁 1 tick 精确发生在 FOE 移动阶段“试图进入阵眼格”的合法性检查时，不是已在通道内准备移动时", PLAN)
        self.assertIn("封锁时队伍在窄道格且 FOE 可逃邻格数 = 0 → 围堵成功，下场战斗首回合先手 + 破甲入场；不满足则仅封锁 1 tick、不给先手与破甲", PLAN)
        self.assertIn("宽 2 格处不触发围堵", PLAN)


class JobsTest(unittest.TestCase):
    def test_active_and_passive_skills(self) -> None:
        self.assertIn("探路（**被动**：本层视野 +1", GDD)
        self.assertIn("识宝（**被动**：采集/锻造加成）", GDD)
        self.assertIn("引敌（主动：战斗中为挑衅；探索中 MP 8 + 1 tick、冷却 6 tick 诱导 FOE，见 §4.4）", GDD)
        self.assertIn("破甲阵（主动：战斗时敌方全体破甲；探索时 MP 10 + 1 tick 在前方相邻格布阵眼，见 §4.4）", GDD)
        self.assertIn("影卫「探路」为被动", PLAN)
        self.assertIn("阵师「识宝」为被动", PLAN)
        self.assertIn("剑修「引敌」为主动", PLAN)
        self.assertIn("阵师「破甲阵」为主动", PLAN)


class RecoveryShopTest(unittest.TestCase):
    def test_recovery_points(self) -> None:
        self.assertIn("| 回据点 | 存活队员 HP/MP 回满", GDD)
        self.assertIn("商店库存补至上限（九转还魂丹补至 2、引魂香补至 3）", GDD)
        self.assertIn("| 存档点 | 恢复队伍 HP/MP（回满）", GDD)
        self.assertIn("| 战斗胜利 | 不恢复 HP/MP |", GDD)
        self.assertIn("| 升级 | 升级结算后恢复 HP/MP |", GDD)
        self.assertIn("HP 归 0 即倒地", GDD)
        self.assertIn("只能使用**九转还魂丹**复活", GDD)
        self.assertIn("### 4.5 恢复、倒地、道具与商店（v1.4）", GDD)

    def test_shop_item_table(self) -> None:
        rows = [
            "| **回气散** | HP +60 | 30 金 | 未注明（待确认） |",
            "| **清露丸** | MP +30 | 40 金 | 未注明（待确认） |",
            "| **解毒符** | 解毒 | 25 金 | **无限** |",
            "| **九转还魂丹** | 复活倒地队友，并回复其 **50% 最大 HP（下限 40）** | 120 金 | 库存上限 2；回据点补至 2 |",
            "| **引魂香** | 令 1 只 FOE 进入 LURED（见 §4.4） | 80 金 | 库存上限 3；回据点补至 3 |",
        ]
        for row in rows:
            with self.subTest(row=row.split("|")[1].strip()):
                self.assertIn(row, GDD)
        self.assertIn("**锻造素材不出售**；商店商品为上表 5 种道具。", GDD)
        self.assertIn("道具效果、价格、库存与补给上限写入 `data/items.tres`、`data/shop.tres`。", GDD)

    def test_shop_summary_and_plan(self) -> None:
        self.assertIn("**商店（据点）**：出售回气散（30 金）、清露丸（40 金）、解毒符（25 金，无限）、九转还魂丹（120 金，库存上限 2，回据点补至 2）、引魂香（80 金，库存上限 3，回据点补至 3）", GDD)
        self.assertIn("data/items.tres", GDD)
        self.assertIn("data/shop.tres", GDD)
        self.assertIn("回据点 HP/MP 回满并把九转还魂丹补至 2、引魂香补至 3", PLAN)
        self.assertIn("商店购买扣对应金币与库存、5 种道具效果/价格正确、回据点补齐库存", PLAN)
        self.assertIn("消耗品在探索态使用耗 1 tick 并推进世界、战斗内使用耗该队员当回合行动", PLAN)
        self.assertIn("锻造素材不出售", PLAN)

    def test_gold_sources_and_hourly_income(self) -> None:
        self.assertIn("**金币来源**：普通敌 **15–35 金**、FOE **120–180 金**、碎片遗物 **20–40 金（一次性）**。**1 小时切片预期收入 700–1230 金**", GDD)
        self.assertIn("够买消耗品并做 1–2 次锻造", GDD)
        self.assertIn("稀有锻造素材 + 180–240 EXP + **120–180 金**", GDD)
        self.assertIn("金币来源区间（普通敌 15–35、FOE 120–180、碎片遗物 20–40 一次性）与 1 小时切片预期 700–1230 金", PLAN)
        self.assertIn("金币来源普通敌 15–35、FOE 120–180、碎片遗物 20–40（一次性），1 小时切片预期 700–1230 金", PLAN)

    def test_plan_has_recovery_and_item_cases(self) -> None:
        self.assertIn("回据点后存活队员 HP/MP 回满但倒地者仍倒地，商店九转还魂丹补至 2、引魂香补至 3", PLAN)
        self.assertIn("普通战斗胜利后 HP/MP 保持战后值", PLAN)
        self.assertIn("5 人全倒地 = 全灭", PLAN)
        self.assertIn("HP 归 0 倒地不可行动、常规回复无效，仅九转还魂丹可复活并回复其 50% 最大 HP（下限 40）", PLAN)
        self.assertIn("所有道具消耗 1 tick：探索态推进世界、战斗内消耗该队员当回合行动", PLAN)
        self.assertIn("引魂香非法目标置灰不扣道具与 tick", PLAN)


class StatsTest(unittest.TestCase):
    def test_six_base_stats_and_exp(self) -> None:
        self.assertIn("6 项基础属性", GDD)
        self.assertIn("`HP`、`MP` 为派生资源", GDD)
        self.assertIn("Lv1→7 累计 **1378 EXP**", GDD)
        self.assertIn("普通 420–1080、含 FOE 600–1560", PLAN)


if __name__ == "__main__":
    unittest.main()
