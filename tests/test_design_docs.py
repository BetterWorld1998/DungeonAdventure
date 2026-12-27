"""设计文档一致性回归测试（GDD v1.5.2 / 实施计划 v1.5.2 / 附录 v2.0）。

锁定 GDD、实施计划与从属数值附录的实际口径与互相一致性，并检查文档目录
不被 Godot 扫描与打包；不依赖 Godot 运行时（真实导出验证见 tests/ 下的说明）。
可用标准库直接运行：
    python -m unittest discover -s tests -p "test_design_docs.py" -v
"""

from __future__ import annotations

import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GDD = (ROOT / "docs" / "01_垂直切片GDD.md").read_text(encoding="utf-8")
PLAN = (ROOT / "docs" / "02_切片实施与验证计划.md").read_text(encoding="utf-8")
APPENDIX = (ROOT / "docs" / "04_战斗与职业数值附录.md").read_text(encoding="utf-8")


def table_rows(text: str, header: str) -> list[list[str]]:
    """从 header 所在表头开始取数据行（跳过表头与 |---| 分隔行）。"""
    assert header in text, f"缺少表头: {header}"
    lines = text[text.index(header):].splitlines()
    rows: list[list[str]] = []
    for line in lines[2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def slice_between(text: str, start: str, end: str) -> str:
    i = text.index(start) + len(start)
    j = text.index(end, i)
    return text[i:j]


class DesignDocsVersionTest(unittest.TestCase):
    def test_versions_aligned(self) -> None:
        self.assertIn("> 阶段：立项设计（v1.5.2，v1.5.1 + 冲突收口与实现边界定稿）", GDD)
        self.assertIn("> v1.5.2 变更：确立本 GDD 为唯一现行标准并将《04》附录重写为从属明细表", GDD)
        self.assertIn("> v1.5.1 变更：回气散、清露丸库存上限 5，每次回据点补至上限", GDD)
        self.assertIn("> v1.5 变更：HP/MP 改称「资源」", GDD)
        self.assertIn("**本 GDD 是唯一现行标准**", GDD)
        self.assertIn("《04_战斗与职业数值附录.md》（v2.0）为从属数值明细表", GDD)
        self.assertIn("《01_垂直切片GDD.md》（**v1.5.2，唯一现行标准**）", PLAN)
        self.assertIn("《04_战斗与职业数值附录.md》（**v2.0，从属数值明细表**）", PLAN)
        self.assertIn("计划版本：**v1.5.2（2026-12-27）**", PLAN)
        self.assertIn("> v1.5.2 变更：与 GDD v1.5.2 对齐", PLAN)
        self.assertIn("附录重写为从属明细表", PLAN)
        self.assertIn("4.8 Stable", PLAN)
        self.assertIn("### 2.4 Tick / 遭遇判定表（v1.5）", GDD)
        self.assertIn("### 3.2 模块旋转、端口与落位公式（v1.5）", GDD)
        self.assertIn("### 4.1 基础规则（v1.5）", GDD)
        self.assertIn("### 4.5 恢复、倒地、道具与商店（v1.4；v1.5.1 库存上限与解毒符口径）", GDD)
        self.assertIn("### 5.5 存档双槽位数据模型（v1.5）", GDD)
        self.assertIn("## 10. 界面与操作规范（v1.5）", GDD)
        self.assertIn("## 3. 生成、探索、战斗与结算实现要点（v1.5；v1.5.1、v1.5.2 增补）", PLAN)
        self.assertIn("### 5.4 GDD v1.5.1 / v1.5.2 关键规则验收用例", PLAN)

    def test_stale_contradictions_removed(self) -> None:
        stale = [
            r"总计约 1428", r"1428 EXP", r"视野发现强制", r"游戏不暂停", r"全队占位",
            r"不因此自动删除", r"转向与开地图也计 tick", r"偏离 waypoint 1–2 格",
            r"偏离原路线 1–2 格", r"若没有发现玩家", r"被引离的 FOE 途中未发现玩家时",
            r"封锁其移动 1 tick", r"满足站位并施放阵师", r"视野锥发现玩家 → 进入警戒/追击状态",
            r"追击持续最多 4 tick", r"只能使用\\\*\\\*复活道具\\\*\\\*复活",
            r"### 4\.5 恢复、倒地与商店（v1\.3）", r"v1\.3 新增规则参数未定",
            r"### 5\.4 GDD v1\.3 关键规则验收用例", r"灼烧", r"眩晕", r"沉默",
            r"F5 快存", r"F9 读档", r"Q/E 转向", r"已开启宝箱", r"抢放瞬间",
            r"场景被动/战斗主动分开", r"撞墙/转向/开关地图/菜单翻页/存读档不耗 tick",
            r"四独立随机流及状态入档", r"是否耗 tick、碎片遗物一次性口径、以及 15 技能表中标注",
            r"状态剩余回合/层数", r"探路（Lv5", r"引敌（Lv5 剑修，场景被动",
            r"未注明（待确认）", r"\| 探索态使用任意道具 \|", r"听觉：玄甲傀将 \*\*2 格\*\*",
            r"回据点补至上限（九转还魂丹补至 2、引魂香补至 3）", r"下场战斗首回合先手 \+ 破甲入场",
            r"v1\.5 待策划确认细项", r"所有道具消耗 1 tick\*\*：探索态使用推进世界",
        ]
        for pattern in stale:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, GDD))
                self.assertIsNone(re.search(pattern, PLAN))


class TickEncounterTest(unittest.TestCase):
    def test_tick_table_rows(self) -> None:
        rows = [
            "| 前进 / 后退并**成功进入新格** | 1 tick | 推进 | **掷 1 次**：前区 12% / 中区 18% / 后区 24% / 安全区 0% |",
            "| 前进 / 后退但前方不可通行（**撞墙**） | **1 tick** | 推进 | **不掷** | 位置与朝向不变；**产生碰撞声源**（按 FOE 听觉规则判定），防止零成本摸墙 |",
            "| 原地等待 | 1 tick | 推进 | 不掷（未进入新格） | 位置与朝向不变 |",
            "| 左转 / 右转 90° | **0 tick** | 不推进、FOE 不动 | 不掷 | — |",
            "| 打开 / 关闭地图 `M` | **0 tick** | 地图打开期间冻结 | 不掷 | — |",
            "| 打开菜单 / 菜单翻页 / 关闭菜单 | **0 tick** | 不推进、冻结 | 不掷 | — |",
            "| 存 / 读档（含存档点写入与恢复 HP/MP） | **0 tick** | 不推进 | 不掷 | **存档本身不耗 tick**；战斗中禁用地图与存档 |",
            "| 采集尝试（站采集点**同格**按 `E`） | 1 tick | 推进 | 不掷（未进入新格） | 结算成功率；**失败可原地重试**，每次尝试 1 tick；成功后该点本次下洞不再产出 |",
            "| 探索态使用除解毒符外的任意道具 | 1 tick | 推进 | 不掷（未进入新格） | 目标非法则 UI 置灰、不扣资源与 tick；解毒符探索态恒置灰、不耗 tick |",
            "| 探索态施放引敌 / 破甲阵 / 引魂香（合法） | 1 tick | 推进 | 不掷（未进入新格） | 目标非法则 UI 置灰、不扣资源与 tick；引敌冷却 6 tick |",
            "| 战斗中 | 战斗回合制 | 探索 tick 停止 | 不掷探索遭遇 | **战斗中禁用地图与存档**（`M` 无效、存读档入口不可用） |",
        ]
        for row in rows:
            with self.subTest(row=row[:36]):
                self.assertIn(row, GDD)
        self.assertIn("转向/开关地图/菜单翻页/存读档耗 0 tick", PLAN)
        self.assertIn("撞墙耗 1 tick、**不掷遭遇**", PLAN)
        self.assertIn("解毒符仅战斗中可用，探索态置灰 0 tick", PLAN)

    def test_encounter_rules(self) -> None:
        self.assertIn("**普通遭遇**只在**成功进入新格**的那 1 次移动后掷 1 次：前区 **12%**、中区 **18%**、后区 **24%**、安全区 **0%**", GDD)
        self.assertIn("按本次副本模块图到入口的 BFS 深度三等分前/中/后区", GDD)
        self.assertIn("**脱战 2 tick 保护**：任意战斗结束（胜利或成功撤退）后置 `encounter_grace_ticks = 2`；接下来 2 个 tick 内不掷普通遭遇（每个探索 tick 结束 −1）。FOE 的警戒/追击/同格强制战不受该保护影响。", GDD)
        self.assertIn("**采集**：不再是相邻格交互；必须站在采集点同格按 `E`。成功率见 §4.2，失败不消耗采集点、可原地重试；成功即标记「已采集」并在本次下洞内永久失效（直到副本重生成）。", GDD)
        self.assertIn("FOE 不进入入口厅/存档龛，但位于安全区外邻格的 FOE 仍可对安全区内的玩家警戒/追击；FOE **无远程攻击**，不能隔格触发战斗，只有同格才强制进入战斗", GDD)
        self.assertIn("战斗结束（胜利或成功撤退）置 `encounter_grace_ticks=2`，接下来 2 个 tick 每个探索 tick 结束 −1 且不掷普通遭遇", PLAN)
        self.assertIn("FOE 强制战不掷普通遭遇", PLAN)
        self.assertIn("战斗中禁用地图与存档；存档本身不耗 tick", PLAN)


class StatsAndFormulasTest(unittest.TestCase):
    def test_resource_and_base_stats(self) -> None:
        self.assertIn("**6 项基础属性**：`STR`（物理攻击）、`INT`（法术强度/治疗）、`VIT`（物理防御）、`AGI`（速度/命中/闪避）、`LUK`（掉落/异常）、`RES`（法术防御，公式中的 RES 即法防）。", GDD)
        self.assertIn("**`HP`、`MP` 改为「资源」**，不是基础属性、不计入 6 项", GDD)
        self.assertIn("`HP_max = 职业HP0 + (Lv−1)×HP成长 + 装备HP加成`，`MP_max = 职业MP0 + (Lv−1)×MP成长`", GDD)
        for stat in ("STR", "INT", "VIT", "AGI", "LUK", "RES"):
            self.assertIn(stat, GDD)
        for removed in ("ATK", "DEF 为", "力量属性", "HP 为基础属性"):
            self.assertNotIn(removed, GDD)

    def test_damage_and_hit_formulas(self) -> None:
        rows = [
            "| 物理伤害 | `max(1, (STR × 1.6 + 武器攻 − 目标 VIT × 0.6) × 技能倍率 × rand(0.9,1.1) × 克制系数)` |",
            "| 法术伤害 | `max(1, (INT × 1.8 + 符器魔力 − 目标 RES × 0.5) × 技能倍率 × rand(0.9,1.1) × 克制系数)` |",
            "| 命中率 | `clamp(85 + (AGI差 × 1.5) − 闪避修正, 30, 99)%`，`AGI差 = 攻方AGI − 目标AGI`，闪避修正见下表 |",
            "| 暴击率 / 倍率 | `5 + LUK × 0.4%` ／ `1.5×` |",
            "| 升级经验 | `EXP(n→n+1) = round(40 × n^1.35)` |",
            "| 异常命中率 | `clamp(基础概率 + (施术者 LUK − 目标 LUK) × 1.5, 20, 95)%`；仅对有基础概率的减益（破阵/封印咒/淬毒）掷取；表中显示 100% 的必中效果不掷 |",
            "| 治疗量 | `技能基础回复 + INT × 倍率 + 符器魔力`（回春：INT×2.0 + 符器魔力 + 30；续命：INT×1.5 + 符器魔力 + 40），不超过目标最大 HP，不受克制系数影响 |",
            "| 采集成功率 | `clamp(80 + 识宝加成 + LUK × 0.2, 50, 99)%`；**识宝加成 = +10 个百分点**（即阵师在队时为 `clamp(90 + LUK × 0.2, 50, 99)%`）；失败不扣点但每次尝试耗 1 tick，可原地重试 |",
        ]
        for row in rows:
            with self.subTest(row=row[:20]):
                self.assertIn(row, GDD)
        self.assertIn("`闪避修正 = 适用的 AGI 优势项 + 适用后排掩护项`；例如敌方前排存活时用剑修普攻打敌方后排，物理命中 −15；用法术打同一目标不吃 −15。", GDD)

    def test_dodge_table(self) -> None:
        self.assertIn("**闪避修正表（从命中率中扣除）**", GDD)
        self.assertIn("| 修正项 | 条件 | 闪避修正 |", GDD)
        self.assertIn("| AGI 优势 | 目标AGI − 攻方AGI ≤ 0 / +1~+5 / +6~+10 / +11~+15 / ≥ +16 | 0 / +5 / +10 / +15 / +20 |", GDD)
        self.assertIn("| 后排掩护（仅单体物理） | 目标位于后排且其前排仍有存活单位（双方通用；我方前排=剑修、影卫） | **+15（命中 −15）** |", GDD)
        self.assertIn("| 其他 | 法术、无存活前排的后排目标、全体攻击 | 0 |", GDD)

    def test_3x7_counter_table(self) -> None:
        self.assertIn("**3×7 克制系数表（攻击类型 × 7 种敌人）**", GDD)
        self.assertIn("| 攻击类型 \\ 敌人 | 纸傀 | 山魈 | 怨骨 | 灯笼妖 | 石髓 | 玄甲傀将 | 噬魂灯 |", GDD)
        expected = [
            ["**物理**（普攻/剑修/影卫/破阵）", "1.0", "1.25", "0.75", "1.25", "0.75", "0.75", "1.0"],
            ["**火**（火符）", "1.25", "0.75", "1.25", "0.75", "1.0", "1.0", "1.25"],
            ["**雷**（雷符）", "1.0", "1.25", "1.0", "1.25", "1.25", "1.25", "0.75"],
        ]
        rows = table_rows(GDD, "| 攻击类型 \\ 敌人 | 纸傀 | 山魈 | 怨骨 | 灯笼妖 | 石髓 | 玄甲傀将 | 噬魂灯 |")
        self.assertEqual(len(rows), 3)
        for row, exp in zip(rows, expected):
            self.assertEqual(row, exp)
        for row in rows:
            for cell in row[1:]:
                self.assertIn(float(cell), (0.75, 1.0, 1.25))
        self.assertIn("系数 1.25 = 克制（伤害 ×1.25）、1.0 = 普通、0.75 = 抗性（伤害 ×0.75）", GDD)
        self.assertIn("敌方攻击我方不使用该表（默认系数 1.0）", GDD)

    def test_front_back_and_taunt(self) -> None:
        self.assertIn("我方固定站位——前排：剑修、影卫；后排：方士、医修、阵师", GDD)
        self.assertIn("**敌方前排存活时，对敌方后排的单体物理攻击命中 −15**；法术不受此修正，全体攻击不逐个触发该修正", GDD)
        self.assertIn("**嘲讽与全体攻击交互**：嘲讽只改变**敌方以我方单体为目标的攻击/技能**的目标（含物理与法术单体），强制改为嘲讽施加者；**敌方全体攻击不受嘲讽影响**，仍命中原定全体目标（包含嘲讽者与其他队员）；治疗/增益/随机/自身目标也不受影响。", GDD)
        self.assertIn("同一敌人身上只保留 1 条嘲讽，新施加覆盖旧施加者；施加者倒地时其嘲讽立即解除。倒地时清除该单位全部状态（含自身嘲讽）。", GDD)
        self.assertIn("战斗中的「引敌」是嘲讽：强制敌方以我方单体为目标的攻击改选剑修，**敌方全体攻击不受嘲讽影响**；不进入 LURED", GDD)

    def test_retreat_and_action_order(self) -> None:
        self.assertIn("**撤退成功率 30–90%**：`clamp(round(60 + (我方存活队员平均AGI − 敌方存活单位平均AGI) × 2), 30, 90)%`；FOE 战不可撤退。", GDD)
        self.assertIn("成功 → 立即结束战斗回到探索（触发脱战 2 tick 保护）；**失败 → 耗掉整个回合**（我方本回合不再行动，敌方照常行动），下一回合可再次尝试。", GDD)
        self.assertIn("行动顺序：按 `AGI` 降序排列，同值按队列位次；每回合全员各行动 1 次。", GDD)
        self.assertIn("**战斗中禁用地图与存档**：战斗期间 `M` 与地图按钮无效，存/读档入口不可用（置灰）", GDD)
        for agi_a, agi_b, expected in ((0, 0, 60), (100, 0, 90), (0, 100, 30)):
            rate = max(30, min(90, round(60 + (agi_a - agi_b) * 2)))
            self.assertEqual(rate, expected)

    def test_exp_growth_and_recovery(self) -> None:
        curve = [0]
        for n in range(1, 7):
            curve.append(curve[-1] + round(40 * n ** 1.35))
        self.assertEqual(curve, [0, 40, 142, 318, 578, 929, 1378])
        self.assertIn("**经验自洽核验**：按公式，Lv1→7 累计 **1378 EXP**（Lv2 40 / Lv3 142 / Lv4 318 / Lv5 578 / Lv6 929 / Lv7 1378）。", GDD)
        self.assertIn("**EXP 全队共享（含倒地者）**：战斗结算 EXP 时 5 名队员各获得相同的全额 EXP，不按人数均分、倒地者同样获得；可连续升级。", GDD)
        self.assertIn("**升级**：`EXP(n→n+1) = round(40 × n^1.35)`；达到阈值立即升级，按 §4.3 的**职业固定成长**增加 6 项基础属性与 HP/MP 上限", GDD)
        self.assertIn("**升级后存活队员 HP/MP 回满；倒地队员照常获得等级与属性成长、MP 回满，但 HP 保持 0、不自动复活**", GDD)
        self.assertIn("| 升级 | 升级结算后存活队员 HP/MP 回满；倒地队员只获得等级/属性成长与 MP 回满，HP 保持 0、不自动复活 |", GDD)
        self.assertIn("| 战斗胜利 | 不恢复 HP/MP |", GDD)
        self.assertIn("| 回据点 | 存活队员 HP/MP 回满；倒地队友不自动复活", GDD)
        self.assertIn("切片等级上限 7，满级后不再升级", GDD)


class DefenseStatusTest(unittest.TestCase):
    def test_defense_row(self) -> None:
        self.assertIn("| **防御** | 选择防御的当刻立即恢复**自身最大 MP 的 10%（至少 1，向下取整：`max(1, floor(MP_max × 0.10))`）**；从当刻起至**该队员下次行动开始前**，其受到的伤害 × 0.5；到其下次行动开始时失效（防御是独立 guard 标记，不参与状态回合递减，不叠加、连续防御只刷新到期时点；与护盾相乘） |", GDD)
        self.assertIn("选择「防御」显示说明「回复自身最大 MP 10%，持续至下次行动前」", GDD)
        self.assertIn("防御 `damage×0.5` + 当刻回复 `max(1,floor(MP_max×0.10))`，持续至该队员下次行动开始前", PLAN)

    def test_seven_statuses(self) -> None:
        start = "**状态效果总表（v1.5）**"
        end = "**状态与嘲讽通则（v1.5）**"
        rows = table_rows(slice_between(GDD, start, end), "| 状态 | 类型 | 效果 | 持续时间（来源见 §4.3） |")
        self.assertEqual([r[0] for r in rows], ["中毒", "封印", "破甲", "护盾", "嘲讽", "剑意", "聚灵阵"])
        expected_duration = {"中毒": "3 回合", "封印": "2 回合", "破甲": "2 回合；围堵破甲入场 1 回合", "护盾": "1 回合", "嘲讽": "2 回合", "剑意": "2 回合", "聚灵阵": "2 回合"}
        for row in rows:
            self.assertEqual(row[3], expected_duration[row[0]])
        self.assertIn("每个回合初受到 `max(1, floor(最大HP × 0.05))` 点伤害", GDD)
        self.assertIn("不能使用需要 MP 的主动技能（普通攻击/防御/道具仍可用）", GDD)
        self.assertIn("有效 VIT × 0.7（物防 −30%）", GDD)
        self.assertIn("受到的伤害 × 0.7（减伤 30%）", GDD)
        self.assertIn("我方物理伤害 +15%", GDD)
        self.assertIn("我方造成的伤害 +20%", GDD)

    def test_status_rules(self) -> None:
        self.assertIn("**同名状态刷新不叠加**：同一单位同一状态名只保留 1 条，再次施加成功即覆盖旧条目——不叠层数、不叠倍率，持续时间刷新为新施加的值；不同名状态可共存。增伤类异名相加（剑意 +15% 与聚灵阵 +20% 同时存在 = 伤害 ×1.35）；减伤类防御与护盾相乘。", GDD)
        self.assertIn("**回合初递减**：每个全局回合开始按「① 结算中毒伤害 → ② 所有带持续回合的状态剩余回合 −1，到 0 立即移除 → ③ 按 AGI 行动」执行；施加当回合立即生效且不在当回合开始递减。", GDD)
        self.assertIn("持续 N 回合 = 施加回合起覆盖到之后第 N−1 个回合结束（例：持续 2 在 R1 施加：R1 生效、R2 开始变 1 仍生效、R3 开始变 0 移除）。防御 guard 不参与此递减。", GDD)
        self.assertIn("破甲对 VIT 的影响只作用于物防公式；破甲、剑意等只影响对应伤害类型，不影响命中/异常判定。", GDD)


class JobsSkillsTest(unittest.TestCase):
    def test_job_initial_stats_and_growth(self) -> None:
        header = "| 职业 | 站位 | 伤害源 | STR | INT | VIT | AGI | LUK | RES | HP0 | 每级 HP | MP0 | 每级 MP |"
        rows = table_rows(GDD, header)
        self.assertEqual(len(rows), 5)
        expected = {
            "剑修": ["剑修", "前排", "物理（武器攻）", "9", "3", "8", "5", "4", "3", "110", "+18", "20", "+3"],
            "方士": ["方士", "后排", "法术（符器魔力）", "3", "10", "4", "6", "5", "6", "75", "+10", "45", "+8"],
            "医修": ["医修", "后排", "治疗（符器魔力）", "4", "8", "6", "5", "4", "6", "85", "+13", "40", "+7"],
            "影卫": ["影卫", "前排", "物理（武器攻）", "7", "3", "5", "10", "8", "4", "90", "+12", "25", "+4"],
            "阵师": ["阵师", "后排", "辅助（符器魔力）", "3", "8", "4", "5", "8", "7", "80", "+11", "45", "+8"],
        }
        for row in rows:
            with self.subTest(job=row[0]):
                self.assertEqual(row, expected[row[0]])
        self.assertIn("**固定成长规则**：每升 1 级，6 项基础属性按上表对应职业的每级值固定增加，HP/MP 上限按「每级 HP / 每级 MP」增加（`上限 = Lv1 初值 + (Lv−1) × 每级`）；成长固定、无随机、无自由分配。", GDD)

    def test_fifteen_active_scenario_rows(self) -> None:
        active = slice_between(GDD, "#### 4.3.2 15 技能全表（主动部分：13 个主动技能，15 个主动场景行）", "**技能口径**：")
        rows = table_rows(active, "| 技能 | 职业 | 解锁等级 | 类型·场景 | MP | 目标 | 范围 | 倍率 / 效果值 | 状态 | 概率 | 持续 | 冷却 |")
        self.assertEqual(len(rows), 15)
        for row in rows:
            self.assertEqual(len(row), 12, row)
            self.assertTrue(all(cell for cell in row), row)
        skills = {r[0]: r for r in rows}
        expected = {
            "剑意": ("剑修", "Lv1", "主动·战斗", "6", "3 回合"),
            "破阵": ("剑修", "Lv3", "主动·战斗", "7", "2 回合"),
            "引敌（战斗）": ("剑修", "Lv5", "主动·战斗", "5", "3 回合"),
            "引敌（探索）": ("剑修", "Lv5", "主动·探索", "8 + 1 tick", "6 tick"),
            "火符": ("方士", "Lv1", "主动·战斗", "5", "0"),
            "雷符": ("方士", "Lv3", "主动·战斗", "9", "2 回合"),
            "封印咒": ("方士", "Lv5", "主动·战斗", "8", "3 回合"),
            "回春": ("医修", "Lv1", "主动·战斗", "6", "0"),
            "清心": ("医修", "Lv3", "主动·战斗", "5", "2 回合"),
            "续命": ("医修", "Lv5", "主动·战斗", "12", "4 回合"),
            "淬毒": ("影卫", "Lv1", "主动·战斗", "6", "0"),
            "连击": ("影卫", "Lv3", "主动·战斗", "8", "2 回合"),
            "聚灵阵": ("阵师", "Lv1", "主动·战斗", "8", "4 回合"),
            "破甲阵（战斗）": ("阵师", "Lv3", "主动·战斗", "10", "4 回合"),
            "破甲阵（探索）": ("阵师", "Lv3", "主动·探索", "10 + 1 tick", "—（同场最多 1 阵眼）"),
        }
        self.assertEqual(set(skills), set(expected))
        for name, (job, lv, scene, mp, cd) in expected.items():
            with self.subTest(skill=name):
                row = skills[name]
                self.assertEqual((row[1], row[2], row[3], row[4], row[11]), (job, lv, scene, mp, cd))
        unique = {re.sub(r"（(?:战斗|探索)）$", "", name) for name in skills}
        self.assertEqual(len(unique), 13)

    def test_skill_effects(self) -> None:
        checks = [
            "| 剑意 | 剑修 | Lv1 | 主动·战斗 | 6 | 己方全体（存活） | 全体 | 我方物理伤害 +15% | 剑意 | 100% | 2 回合 | 3 回合 |",
            "| 破阵 | 剑修 | Lv3 | 主动·战斗 | 7 | 敌方单体 | 任意 | 物理 1.3× | 破甲 | 异常基础 75% | 2 回合 | 2 回合 |",
            "| 引敌（战斗） | 剑修 | Lv5 | 主动·战斗 | 5 | 敌方单体 | 任意 | 强制嘲讽，不造成伤害 | 嘲讽 | 100% | 2 回合 | 3 回合 |",
            "| 引敌（探索） | 剑修 | Lv5 | 主动·探索 | 8 + 1 tick | 曼哈顿距离 ≤4 格的 1 只 FOE | 4 格 | 令目标进入 LURED，目标点固定为施放时玩家所在格 | LURED | 100% | 至抵达（ARRIVED 停 1 tick） | 6 tick |",
            "| 火符 | 方士 | Lv1 | 主动·战斗 | 5 | 敌方单体 | 任意 | 法术 1.4×（火） | — | 按命中率 | — | 0 |",
            "| 雷符 | 方士 | Lv3 | 主动·战斗 | 9 | 敌方全体 | 全体 | 法术 0.8×（雷） | — | 按命中率 | — | 2 回合 |",
            "| 封印咒 | 方士 | Lv5 | 主动·战斗 | 8 | 敌方单体 | 任意 | 不造成伤害 | 封印 | 异常基础 70% | 2 回合 | 3 回合 |",
            "| 回春 | 医修 | Lv1 | 主动·战斗 | 6 | 己方单体（存活） | 任意 | 回复 INT×2.0 + 符器魔力 + 30 HP | — | 100% | — | 0 |",
            "| 清心 | 医修 | Lv3 | 主动·战斗 | 5 | 己方单体（存活） | 任意 | 解除目标全部减益状态（中毒/封印/破甲） | — | 100% | — | 2 回合 |",
            "| 续命 | 医修 | Lv5 | 主动·战斗 | 12 | 己方单体（存活） | 任意 | 回复 INT×1.5 + 符器魔力 + 40 HP；回复前 HP < 30% 最大HP 时额外获得护盾 | 护盾（仅濒死条件） | 100% | 1 回合（护盾） | 4 回合 |",
            "| 淬毒 | 影卫 | Lv1 | 主动·战斗 | 6 | 敌方单体 | 任意 | 物理 1.0× | 中毒 | 异常基础 80% | 3 回合（中毒） | 0 |",
            "| 连击 | 影卫 | Lv3 | 主动·战斗 | 8 | 敌方单体 | 任意 | 物理 0.7× × 2 段（每段独立命中/暴击） | — | 每段按命中率 | — | 2 回合 |",
            "| 聚灵阵 | 阵师 | Lv1 | 主动·战斗 | 8 | 己方全体（存活） | 全体 | 我方造成伤害 +20% | 聚灵阵 | 100% | 2 回合 | 4 回合 |",
            "| 破甲阵（战斗） | 阵师 | Lv3 | 主动·战斗 | 10 | 敌方全体 | 全体 | 不造成伤害；敌方全体破甲 | 破甲 | 100% | 2 回合 | 4 回合 |",
        ]
        for row in checks:
            with self.subTest(skill=row.split("|")[1].strip()):
                self.assertIn(row, GDD)
        self.assertIn("| 破甲阵（探索） | 阵师 | Lv3 | 主动·探索 | 10 + 1 tick | 玩家前方相邻 1 格阵眼（若施放瞬间 FOE 已站该格则改为直击破甲，不生成阵眼）", GDD)
        active = slice_between(GDD, "#### 4.3.2 15 技能全表（主动部分：13 个主动技能，15 个主动场景行）", "**技能口径**：")
        explore_break = next(r for r in table_rows(active, "| 技能 | 职业 | 解锁等级 | 类型·场景 | MP | 目标 | 范围 | 倍率 / 效果值 | 状态 | 概率 | 持续 | 冷却 |") if r[0] == "破甲阵（探索）")
        self.assertEqual(explore_break[4:], [
            "10 + 1 tick",
            "玩家前方相邻 1 格阵眼（若施放瞬间 FOE 已站该格则改为直击破甲，不生成阵眼）",
            "前方 1 格",
            "布阵眼：持续 4 tick、同场最多 1 个（已有阵眼时禁止再施放，不扣 MP/tick）；施放当 tick 即生效并计入 4 tick；FOE 移动阶段试图进入阵眼格时封锁（BLOCKED）1 tick；窄道格且可逃邻格数=0 → 围堵成功 → 仅被围堵 FOE 的下一场 FOE 战首回合我方 5 人先手 + 该 FOE 破甲入场 1 回合；直击破甲同样经 `pending_battle_modifiers` 带入该 FOE 下一场 FOE 战首回合 2 回合，不立即消耗（详见 §4.4）",
            "BLOCKED／破甲（直击时）",
            "100%",
            "阵眼 4 tick；破甲入场 2 回合（直击，仅该 FOE）；破甲入场 1 回合（围堵，仅该 FOE）",
            "—（同场最多 1 阵眼）",
        ])
        self.assertIn("**主动 / 被动**：表内 15 行均为主动施放（探索行耗 1 tick 并推进世界，战斗行消耗该队员当回合行动）", GDD)
        self.assertIn("表中 100% 为必中，不走异常命中率。", GDD)
        self.assertIn("**冷却**：以全局回合计，冷却 N 表示施放后最早可在**之后的第 N 个回合**再次施放（例：R1 施放冷却 3 → R2 余 2、R3 余 1、R4 余 0 可用）；0 = 无冷却。", GDD)
        self.assertIn("**引敌/破甲阵双场景互斥**：同一技能在战斗与探索各有独立消耗、目标与冷却口径，按当前场景取对应行；探索态不可使用战斗行，战斗态不可使用探索行。", GDD)

    def test_scene_passives(self) -> None:
        passive = slice_between(GDD, "#### 4.3.3 场景被动（2 个，独立于主动指令）", "> 共计 **15 个核心技能**")
        rows = table_rows(passive, "| 技能 | 职业 | 解锁等级 | 类型·场景 | 效果 | MP | 冷却 |")
        self.assertEqual(len(rows), 2)
        self.assertEqual([r[0] for r in rows], ["**探路**", "**识宝**"])
        self.assertIn("本层视野 **N → N+1**（默认 3 → 4 格）；首次进入副本即生效，本层常驻", rows[0][4])
        self.assertIn("采集成功率 **+10 个百分点**；锻造成功率 **+8 个百分点**（最终成功率上限 95%）；不占主动指令", rows[1][4])
        self.assertIn("> 共计 **15 个核心技能**：13 个主动技能（双场景分列成 15 个主动场景行）+ 探路、识宝 2 个场景被动；被动技能不列在战斗指令菜单、不被封印禁止。", GDD)
        self.assertIn("影卫「探路」与阵师「识宝」是被动，分别与全自动视野记录、采集/锻造闭环联动；剑修「引敌」与阵师「破甲阵」是主动技能", GDD)
        self.assertIn("探路（**被动**：本层视野 +1，即 N+1）、淬毒（中毒）、连击（2 次轻击）", GDD)
        self.assertIn("识宝（**被动**：采集/锻造加成）", GDD)
        self.assertIn("场景被动探路（影卫 N→N+1）与识宝（采集 +10pp、锻造 +8pp）", PLAN)
        self.assertIn("为场景被动，不占战斗指令与 MP", PLAN)


class EconomyAndSaveTest(unittest.TestCase):
    def test_loss_formula_and_ledger(self) -> None:
        self.assertIn("**`loss_i = max(1, floor(0.7 × q_i))`**，实际带回 `q_i − loss_i`。示例：`q = 1/2/3/4/10 → loss = 1/1/2/2/7`。`q_i = 0` 时 loss=0。", GDD)
        self.assertIn("**全灭逐类扣素材公式**：对 `expedition_pack.materials` 中每一种数量 `q_i > 0` 的素材独立计算", GDD)
        self.assertEqual([max(1, math.floor(0.7 * q)) for q in (1, 2, 3, 4, 10)], [1, 1, 2, 2, 7])
        self.assertEqual(max(1, math.floor(0.7 * 0)), 1)  # 公式仅对 q_i > 0 应用
        self.assertIn("`stash`（永久档）：仓库金币、素材、消耗品、未装备装备；**远征期间 stash 只读**，采集/掉落/金币/消耗都不直接改它。", GDD)
        self.assertIn("`expedition_pack`（远征档工作账本）：本次远征携带的消耗品 + 新获得的素材、金币、消耗品、装备；**远征期间唯一可变账本**。", GDD)
        self.assertIn("**结算合账**：仅在结算时将 `expedition_pack` 最终值合入 `stash`", GDD)
        self.assertIn("**主动撤退**：不扣任何素材，pack 全部合账（主动止损）。", GDD)
        self.assertIn("全灭逐类 `loss_i=max(1,floor(0.7×q_i))`", PLAN)
        self.assertIn("q=1/2/3/4/10→扣 1/1/2/2/7，q=0 不产生条目", PLAN)

    def test_initial_resources_and_gold(self) -> None:
        self.assertIn("| 金币 `stash.gold` | **300 金** |", GDD)
        self.assertIn("| `stash.materials` | 灵草×2、玄铁×2、星砂×1、傀将玄核×0、魂灯芯×0 |", GDD)
        self.assertIn("| `stash.consumables` | 回气散×2、清露丸×2、解毒符×1、九转还魂丹×1、引魂香×1 |", GDD)
        self.assertIn("| 初始装备 | 5 职业初始武器 + 初始防具各 1 件，均已装备（§5.2） |", GDD)
        self.assertIn("**金币来源与 1 小时经济**：普通敌 **15–35 金**、FOE **120–180 金**、碎片遗物 **20–40 金（每个 `relic_id` 首次一次性，重复只读不给金）**；**1 小时切片预期收入 700–1230 金**", GDD)
        self.assertIn("**锻造素材不出售、商店也不收购素材**", GDD)
        self.assertIn("金币来源普通敌 15–35、FOE 120–180、碎片遗物每 relic_id 首次 20–40（仅经 loot 流，重复只读不给金），1 小时切片预期 700–1230 金", PLAN)

    def test_gathering_table(self) -> None:
        header = "| 采集点类型 | 每层数量 | 单次成功产量 | 全清理论总产 |"
        rows = table_rows(GDD, header)
        self.assertEqual(rows, [
            ["灵草簇", "4", "**灵草 ×2**", "灵草 ×8"],
            ["玄铁矿脉", "4", "**玄铁 ×1**", "玄铁 ×4"],
            ["星砂泉眼", "3", "**星砂 ×1**", "星砂 ×3"],
        ])
        self.assertIn("全层固定 11 个采集点（在 8–12 范围内）。", GDD)
        self.assertIn("成功后产出直接进入 `expedition_pack.materials`，该点自动标「已采集」，本次下洞内不再产出", GDD)
        self.assertIn("11 点（灵草簇 4/玄铁矿脉 4/星砂泉眼 3）固定顺序投放与产量入 `expedition_pack.materials`", PLAN)

    def test_foe_rareness_and_equipment(self) -> None:
        header = "| FOE | EXP | 金币（loot 流抽取） | 必掉素材 | 稀有掉落 |"
        rows = table_rows(GDD, header)
        self.assertEqual(rows, [
            ["玄甲傀将", "240", "120–180 金", "玄铁 ×2", "**傀将玄核 ×2**（100%，保底）"],
            ["噬魂灯", "180", "120–180 金", "星砂 ×1", "**魂灯芯 ×2**（100%，保底）"],
        ])
        self.assertIn("两种稀有素材为 FOE 专属，不参与采集；每个 FOE 每次下洞首杀各掉落 1 次（2 个），不会因读档重掷概率。", GDD)
        gear = "| 职业 | 初始武器（加成） | 初始防具（加成） |"
        self.assertEqual(table_rows(GDD, gear), [
            ["剑修", "青冥铁剑：武器攻 +8", "粗布劲装：VIT +1、最大 HP +10"],
            ["方士", "桃木符笔：符器魔力 +8", "素纹法袍：RES +1、最大 HP +5"],
            ["医修", "银针盒：符器魔力 +7", "青布医袍：RES +1、最大 HP +10"],
            ["影卫", "薄刃短匕：武器攻 +6、AGI +1", "夜行短打：VIT +1、AGI +1"],
            ["阵师", "青铜罗盘：符器魔力 +8", "星纹阵袍：RES +2"],
        ])

    def test_eight_recipes(self) -> None:
        header = "| # | 配方 → 产出 | 产出属性 | 解锁条件 | 材料 | 费用 | 基础成功率 | 失败扣罚 |"
        rows = table_rows(GDD, header)
        self.assertEqual(len(rows), 8)
        self.assertEqual([r[0] for r in rows], [str(i) for i in range(1, 9)])
        self.assertEqual([r[5] for r in rows], ["80 金", "90 金", "80 金", "90 金", "100 金", "160 金", "150 金", "180 金"])
        self.assertEqual([r[6] for r in rows], ["90%", "88%", "90%", "88%", "85%", "80%", "82%", "78%"])
        self.assertTrue(all(r[7] == "扣材料 50%" for r in rows))
        for row in rows:
            self.assertEqual(len(row), 8, row)
        self.assertIn("**锻造（据点，共 8 条配方）**", GDD)
        self.assertIn("**失败只扣投入材料的 50%**（每种材料数量均为偶数，损失恰为一半），不扣金币（费用）与已有装备。", GDD)
        self.assertIn("**锻造成功率**：`最终成功率 = clamp(基础成功率 + 识宝加成 8, 0, 95)%`", GDD)
        self.assertIn("8 条配方（解锁/材料/费用/成功率/失败扣 50% 材料/上限 95%）", PLAN)

    def test_save_slots_and_envelope(self) -> None:
        for text in (
            "- `save_permanent.json`：永久进度（跨远征、跨全灭/撤退保留）。只在据点/结算等安全时点写入。",
            "- `save_expedition.json`：当前远征快照（只由层内固定存档点写入；全灭、撤退、通关后作废）。两者各自拥有 `*.tmp` 与 `*.bak`。",
            "**两个槽位、两个文件**（位于 `user://saves/`）：",
        ):
            self.assertIn(text, GDD)
        env = table_rows(GDD, "| 顶层字段 | 类型 | 说明 |")
        self.assertEqual([r[0] for r in env], ["`version`", "`kind`", "`saved_at_unix`", "`payload`", "`sha256`"])
        self.assertIn("`canonical_json({version, kind, payload})`", GDD)
        self.assertIn("`CURRENT_SAVE_VERSION = 1`", GDD)
        self.assertIn("**`version` 迁移链**：`CURRENT_SAVE_VERSION = 1`，当前迁移链为空。", GDD)
        self.assertIn("`sha256` | string | 小写十六进制", GDD)
        self.assertIn("存在且仅存在 `save_permanent.json` 与 `save_expedition.json` 两槽", PLAN)

    def test_permanent_and_expedition_payload_fields(self) -> None:
        permanent = slice_between(GDD, "**`save_permanent.json` 的 `payload` 字段**：", "**`save_expedition.json` 的 `payload` 字段（只在非战斗的存档点写入）**：")
        pfields = [r[0] for r in table_rows(permanent, "| 字段 | 类型 | 说明 |")]
        for field in ("`profile.created_at` / `profile.play_time_sec`", "`progress.cleared_once`", "`progress.clear_count`", "`progress.last_settled_expedition_id`", "`roster[]`", "`stash.gold`", "`stash.materials`", "`stash.consumables`", "`stash.equipment`", "`shop_stock`", "`recipes_unlocked`", "`codex.gathered[]` / `codex.foes[]` / `codex.relics[]`", "`stats`", "`rng_forge`"):
            with self.subTest(field=field):
                self.assertIn(field, pfields)

        expedition = slice_between(GDD, "**`save_expedition.json` 的 `payload` 字段（只在非战斗的存档点写入）**：", "**原子写入（两槽位相同）**：")
        efields = [r[0] for r in table_rows(expedition, "| 字段 | 类型 | 说明 |")]
        for field in ("`expedition_id`", "`generator_version`", "`seed_text` / `seed_root_hex`", "`layout`", "`player`", "`party[]`", "`map`", "`foes[]`", "`formation_eye`", "`cooldowns`", "`pre_battle_player`", "`pending_battle_modifiers`", "`encounter_grace_ticks`", "`expedition_pack`", "`rng_streams`", "`checkpoint`"):
            with self.subTest(field=field):
                self.assertIn(field, efields)
        self.assertIn("`rng_streams` | object | 独立随机流状态：`encounter`、`loot`、`combat`，各含 `{seed_hex, state_hex, draw_count}`（SplitMix64 状态与已抽次数）", GDD)
        self.assertIn("`layout` | object | 展开后的完整布局：`width`、`height`、`cells[]`、`wall_segments[]`、`modules[{module_id,type,rotation,x,y}]`、`ports[]`、`entrance`、`stairs`、`save_points[]`、`gather_points[]`、`relic_points[{relic_id,pos}]`（固定 2 处）、`zones[]`", GDD)
        self.assertIn("`map` | object | 自动记录层：`revealed_cells[]`、`revealed_wall_segments[]`、`markers{stairs,doors[],save_points[],gather_points[],relic_points[],foe_last_seen{foe_id:tile}}`、`gather_states{node_id:bool}`、`relic_states{relic_id:\"read\"\\|\"unread\"}`（无任何手动标记字段）", GDD)
        self.assertIn("当前阵眼：`tile{x,y}`、`remaining_ticks`（无则 null）", GDD)
        self.assertIn("`{by_foe: {foe_id: {initiative: bool, armor_break_entry_rounds: int}}}`（v1.5.2 字段合并）：围堵成功记 `initiative=true` 且 `armor_break_entry_rounds=max(旧值,1)`；探索破甲阵直击记 `armor_break_entry_rounds=max(旧值,2)` 且 `initiative` 不变", GDD)
        self.assertIn("只在该 FOE 下一场 FOE 战兑现后清除，普通遭遇或其他 FOE 战不消耗不转移；该 FOE 被击杀或远征结算作废", GDD)
        self.assertIn("进入战斗瞬间记录的 `{pos{x,y}, facing}`（v1.5.2）；撤退成功时据此恢复遭遇前格与朝向，非战斗状态为 null", GDD)
        self.assertIn("`rng_forge` | object | 独立 `forge` 流状态 `{seed_hex, state_hex, draw_count}`", GDD)
        self.assertIn("`shop_stock` | object | 5 种道具商店剩余库存；`-1` 表示无限（解毒符）；回气散/清露丸上限 5、九转还魂丹/引魂香上限 2/3，每次回据点补至各自上限；开界面/购买 0 tick", GDD)
        self.assertIn("`codex.gathered[]` / `codex.foes[]` / `codex.relics[]` | array(string) | 采集图鉴、FOE 击杀图鉴、永久已读碎片遗物 id（结算时并入远征中 `relic_states=read` 的 id；首次拾取给金后加入，重复只读不再给金）", GDD)
        self.assertIn("无任何手动标记字段", GDD)

    def test_atomic_write_rollback_and_migration(self) -> None:
        self.assertIn("1. 将完整新内容写入同目录 `save_<kind>.json.tmp`，flush 后对 `.tmp` 执行 **`fsync`**。", GDD)
        self.assertIn("2. 若正式文件存在，将当前有效的正式文件复制/替换为 **`save_<kind>.json.bak`** 并 `fsync` 备份（保留上一份有效版本）。", GDD)
        self.assertIn("3. **原子 `rename`**：`*.tmp` → 正式文件；随后 `fsync` 所在目录并重新读取回验 `sha256` 与 schema。", GDD)
        self.assertIn("4. `*.bak` 只存上一版有效文件，不是第三进度槽；读取永远先读主档。", GDD)
        self.assertIn("读取：校验信封 `sha256`、`version`、`kind` 与 schema。主档缺失、JSON 损坏或 SHA-256 不匹配 → **回退读取 `.bak`**（同样校验）；`.bak` 有效则按原子写入流程用它修复主档。", GDD)
        self.assertIn("主档与 `.bak` 都失败：不静默覆盖，原损坏文件改名保留为 `*.corrupt-<unix>`", GDD)
        self.assertIn("`version` 迁移链**：`CURRENT_SAVE_VERSION = 1`，当前迁移链为空。未来读取 `version < CURRENT` 时，先按声明版本校验 SHA-256，再按 `v1→v2→…` 逐级调用注册的纯函数迁移器", GDD)
        self.assertIn("`version > CURRENT`（来自更新版本）拒绝载入并回退 `.bak`，不降级猜测。", GDD)
        self.assertIn("加载校验失败回退 `.bak`", PLAN)
        self.assertIn("`.tmp→fsync→rename`", PLAN)

    def test_load_replaces_expedition_never_merges(self) -> None:
        self.assertIn("**读档 = 快照原子替换当前远征**：校验通过后，用快照 `payload` **整体替换**内存中的远征状态", GDD)
        self.assertIn("替换前丢弃当前任何未保存的远征内存态，不做字段级合并。", GDD)
        self.assertIn("`save_permanent.json` 的 `roster`、`stash`、`progress` 等**不参与快照合并**；快照内的 `expedition_pack` 不会在读取时加入 `stash`，快照 party 不与永久 roster 逐项相加/取大。", GDD)
        self.assertIn("读取时若 `snapshot.expedition_id == permanent.progress.last_settled_expedition_id`，直接判为失效并删除，防止旧备份复活。", GDD)
        self.assertIn("所有存/读档均 **0 tick**、不推进世界；战斗中禁用。", GDD)
        self.assertIn("读档只原子替换当前远征，绝不与永久进度合并", PLAN)

    def test_independent_rng_streams(self) -> None:
        self.assertIn("### 5.5.1 独立随机流与逐抽顺序（v1.5.2 写死）", GDD)
        for needle in (
            "**五流状态互不共享**，PRNG 统一为自实现 SplitMix64，绝不用 Godot 全局 RNG，也不得在快照外私自 reseed 或跳过抽取。",
            "`forge` 流固定由 `SEED_SALT + \"|forge|\" + generator_version` 派生、状态写入永久档 `rng_forge`",
            "① 遭遇判定 1 抽（前区 12% / 中区 18% / 后区 24%）→ 命中则 ② 按所在区域从敌群权重表抽群模板 1 次（见附录 §6.3）→ ③ 按模板固定槽位顺序展开敌人及前后排（**不额外抽 RNG**）",
            "按行动队列顺次对每个单位：① 命中 1 抽 → ② 暴击 1 抽 → ③ 伤害浮动 `rand(0.9,1.1)` 1 抽 → ④ 若技能带基础概率减益（破阵 75% / 封印咒 70% / 淬毒 80%），异常命中 1 抽；连击每段独立重复该序列；全体攻击对每个目标独立重复；治疗与必中状态不抽；撤退全队指令掷 1 次",
            "① 战斗胜利金币 1 抽（按区域或 FOE 区间）→ ② 按敌群槽位顺序逐只抽素材掉落（概率 1 抽，命中产出固定数量、不抽数量）→ ③ 普通敌装备掉落概率 1 抽，命中再从区域装备表抽索引 1 次 → ④ 采集尝试成功率 1 抽（成功后产量固定，不抽数量）→ ⑤ 碎片遗物首次拾取金币 1 抽（20–40 金；重复/已收录只读不抽）",
            "成功率 1 抽（§5.2）；失败扣 50% 材料为确定性计算、不抽数",
            "读档恢复快照内 `encounter`/`loot`/`combat` 三流的 `state_hex` 与 `draw_count`（永久档恢复 `rng_forge`）；相同行动序列下，下一次普通遭遇及其编成、下一次战利品/采集/锻造结果必然复现。",
        ):
            with self.subTest(gdd=needle[:28]):
                self.assertIn(needle, GDD)
        for needle in (
            "`layout/encounter/loot/combat` 四流由 `root_hex` 派生、`forge` 由固定盐派生（共五流），其中 `rng_streams` 保存 encounter/loot/combat 三流状态、永久档 `rng_forge` 保存锻造流状态",
            "据点锻造只消耗 `rng_forge`、不推进远征三流",
            "写死 `encounter`/`combat`/`loot`/`forge` 逐抽顺序与永久档 `rng_forge`",
        ):
            with self.subTest(plan=needle[:28]):
                self.assertIn(needle, PLAN)
        self.assertEqual(GDD.count("| `encounter` |"), 1)  # 逐抽表中恰好一条
        self.assertIn("五流状态互不共享", GDD)
        self.assertEqual([r[0] for r in table_rows(GDD, "| 流 | 触发时点 | 固定逐抽顺序（不得调换、不得按 Dictionary/Set 遍历序抽取） |")],
                         ["`encounter`", "`combat`", "`loot`", "`forge`"])

    def test_cleared_once_free_explore(self) -> None:
        self.assertIn("**通关后可再次进入自由探索**：通关不锁档、不清空永久进度。", GDD)
        self.assertIn("**`cleared_once` 一经置真永久保留，不因后续全灭或主动撤退清除**；`clear_count` 只增不减。", GDD)
        self.assertIn("`cleared_once` 等永久状态只读", GDD)
        self.assertIn("通关后仍可自由探索且 `cleared_once` 永久保持", PLAN)


class GridGenerationTest(unittest.TestCase):
    def test_rotation_ports_and_placement(self) -> None:
        self.assertIn("- **允许 90° 旋转**：每个模块可在 `0° / 90° / 180° / 270°` 中按 `data/` 的允许列表旋转；90°/270° 交换宽高 `w↔h`，端口标签与本地格阵一起旋转。", GDD)
        self.assertIn("**端口固定在边正中格**：旋转后的模块本地尺寸为 `w×h`（列 `x=0..w−1`、行 `y=0..h−1`），端口本地格为：北 `N=(floor(w/2), 0)`、南 `S=(floor(w/2), h−1)`、西 `W=(0, floor(h/2))`、东 `E=(w−1, floor(h/2))`。", GDD)
        self.assertIn("**`by = ay + floor(hA/2) − floor(hB/2)`**", GDD)
        self.assertIn("其他方向由旋转对称得到（等价于令两侧端口全局坐标对齐）。", GDD)
        self.assertIn("模块允许 0°/90°/180°/270° 旋转并正确交换宽高与 open_cells", PLAN)
        self.assertIn("端口固定在边正中格 `floor(L/2)`", PLAN)
        self.assertIn("A 从 E 接 B 的 W 时 `by = ay + floor(hA/2) − floor(hB/2)`", PLAN)
        for rot in (0, 90, 180, 270):
            self.assertIn(str(rot), " ".join(str(r) for r in (0, 90, 180, 270)))

    def test_triple_validation(self) -> None:
        self.assertIn("### 3.4 三重强校验（v1.5）", GDD)
        self.assertIn("1. **开放墙段集合 == 端口图连边**：展开到格阵后，所有模块交界处开放墙段（两侧同时开口）的集合，必须与端口图每条边的端口格对接一一对应；不得有多余开口、缺失开口或错位端口。", GDD)
        self.assertIn("2. **模块图 BFS**：从入口模块出发沿端口图连边遍历，必须覆盖全部已放置模块；无孤岛、无越界/重叠、端口度数一致。", GDD)
        self.assertIn("3. **网格 BFS**：从入口出生格出发沿可通行格遍历，必须可达楼梯、全部采集点（11 个）、全部碎片遗物点（固定 2 处）、全部存档点，以及两只 FOE 各自 waypoint 路线的每一个格。", GDD)
        self.assertIn("三重强校验任一失败即按 §3.3 的确定性重试流程处理；环路 best-effort 失败不在此列（仅放弃环路后可继续校验）。", GDD)
        self.assertIn("三重强校验（交界开放墙段集合 == 端口图连边、模块图 BFS 覆盖全部已放置模块、网格 BFS 覆盖楼梯/全部采集点（11 个）/全部碎片遗物点（固定 2 处）/全部存档点/两 FOE 全部 waypoint）", PLAN)

    def test_loop_best_effort_and_foe_routes(self) -> None:
        self.assertIn("**环路是 best-effort，不作失败条件**：无法在保持三重强校验的前提下加环时直接放弃该环，种子仍算成功。", GDD)
        self.assertIn("**FOE 巡逻路线**：两只 FOE（玄甲傀将、噬魂灯）各生成一条长度 **≥ 8 格**的 waypoint 循环，只在合法环廊/主干道；禁止穿越入口厅与存档龛。**两路线允许部分重叠，但两只 FOE 不可互穿**", GDD)
        self.assertIn("**两 FOE 路线允许部分重叠，但两只 FOE 不可互穿**：同一 tick 中两只 FOE 不得进入对方当前占据的格或互相交换位置；按固定结算顺序（玄甲傀将→噬魂灯），后结算者若目标格被另一只占据则原地等待 1 tick、不推进 waypoint（不视为 BLOCKED、不重置状态计时）。", GDD)
        self.assertIn("两 FOE 路线各 ≥8 格、可重叠但不可互穿、固定结算顺序玄甲傀将→噬魂灯、后手目标格被占则原地等待 1 tick 不推进 waypoint", PLAN)

    def test_deterministic_seed(self) -> None:
        self.assertIn('`SEED_SALT = "GUISHU-QINGMING-SEED-v1"`', GDD)
        self.assertIn('`generator_version = "1.0.0"` 写入生成配置与快照', GDD)
        self.assertIn('`root_hex = SHA-256( UTF8(SEED_SALT + "|" + seed_text + "|" + generator_version) )`', GDD)
        self.assertIn('`subseed(name) = SHA-256( UTF8(root_hex + "|" + name + "|" + generator_version) )`，取前 8 字节按大端解释为 `uint64` 种子；`name ∈ {layout, encounter, loot, combat}`', GDD)
        self.assertIn("PRNG 固定为自实现的 **SplitMix64**（不依赖 Godot `RandomNumberGenerator` 或版本相关哈希顺序）。", GDD)
        self.assertIn("**写死 RNG 消耗顺序（layout 流）**", GDD)
        self.assertIn("`layout|retry|k`", GDD)
        self.assertIn("演示与回归固定使用 **`QINGMING-01` ~ `QINGMING-05`**", GDD)
        self.assertIn("相同 `seed_text` + 相同 `generator_version` 必须跨运行、跨进程得到同一 canonical layout（布局哈希写入测试金标）。", GDD)
        self.assertIn("任何改变 RNG 消耗顺序或数值映射的改动都必须提升 `generator_version` 并重录金标哈希。", GDD)
        self.assertIn("`QINGMING-01`~`05` 为金标种子，同 `seed_text`+`generator_version` 必须跨运行跨进程得到同一 canonical layout 与哈希。", PLAN)


class FoeAndExploreSkillTest(unittest.TestCase):
    def test_perception(self) -> None:
        self.assertIn("视觉：**90° 视锥、视距 3 格**；视线遇墙截断。", GDD)
        self.assertIn("**背身 ≥2 格不触发视觉；贴身 1 格无视朝向必被发现。**", GDD)
        self.assertIn("- 听觉（v1.5.1）：以声源格到 FOE 当前格在**可通行格**上的**四邻 BFS 最短步数**判定（只走上下左右，起点与终点均计入步数；墙与不可通行格不可通过，**隔墙不传声**，不按曼哈顿直线/对角距离）。玄甲傀将 **≤2 步**、噬魂灯 **≤3 步**；安全区格仍算可通行地形（仅 FOE 不可进入），单位占据不阻断声传播。任一感知命中 → FOE 的 PATROL 转入 ALERT。", GDD)
        self.assertIn("**两只 FOE 独立结算**各自的状态机、计时与感知，一只进入 ALERT/CHASE **不连锁告警**另一只。", GDD)
        self.assertIn("玄甲傀将 90° 视锥/视距 3 格/听觉为可通行格四邻 BFS ≤2 步（隔墙不传声）", PLAN)
        self.assertIn("噬魂灯 90° 视锥/视距 3 格/听觉为可通行格四邻 BFS ≤3 步（隔墙不传声）", PLAN)
        self.assertIn("听觉起点/终点计入、不可用直线曼哈顿距离、对角不替代、单位占据不阻断声传播、安全区算可通行地形", PLAN)
        self.assertIn("一只进入 ALERT/CHASE 不连锁告警另一只", PLAN)

    def test_seven_state_machine(self) -> None:
        start = "**FOE 状态机（v1.4；v1.5 补充双 FOE 不可互穿）**："
        end = "**接触与不可穿越**："
        rows = table_rows(slice_between(GDD, start, end), "| 状态 | 行为 | 转换 |")
        self.assertEqual([r[0] for r in rows], ["**PATROL**", "**ALERT**", "**CHASE**", "**RETURN**", "**LURED**", "**ARRIVED**", "**BLOCKED**"])
        for row in rows:
            self.assertEqual(len(row), 3, row)
        self.assertIn("| **ALERT** | 停下告警 1 tick | 告警结束 → CHASE |", GDD)
        self.assertIn("| **CHASE** | 以最短路径追击玩家，可穿转角；最多 4 tick | 与玩家同格 → 强制 FOE 战；满 4 tick 仍未接触 → RETURN |", GDD)
        self.assertIn("| **RETURN** | 以最短路径返回**原巡逻路线上最近的 waypoint**；途中再次感知玩家 → ALERT。**8 tick 为超时软阈值而非硬上限**（见下「RETURN 超时与 BLOCKED 计时」） | 抵达 waypoint → PATROL，**继续原序列下一个 waypoint，不回头** |", GDD)
        self.assertIn("| **LURED** | 被引敌/引魂香诱导，**忽略视觉/听觉**，沿最短路径前往目标格 | 抵达目标格 → ARRIVED；与玩家同格 → 强制 FOE 战 |", GDD)
        self.assertIn("| **ARRIVED** | 到达目标格后停 1 tick、恢复感知 | 停 1 tick 后 → RETURN 回原路线 |", GDD)
        self.assertIn("| **BLOCKED** | 在 FOE 移动阶段「试图进入阵眼格」的合法性检查中被封锁 1 tick；围堵成功判定在此刻进行；**当 tick 跳过感知与状态转换，原状态与 `state_timer` 暂停不递减** | 封锁 1 tick 后结束，恢复进入 BLOCKED 前的原状态与计时，继续其行程（见下「RETURN 超时与 BLOCKED 计时」） |", GDD)
        self.assertIn("PATROL→ALERT（停 1 tick 告警）→CHASE ≤4 tick→RETURN（8 tick 为超时软阈值，未达仍继续寻路）回原路线最近 waypoint→PATROL 续下一 waypoint 不回头", PLAN)

    def test_contact_and_last_seen(self) -> None:
        self.assertIn("玩家与 FOE **不能互相穿过**；FOE 不能穿过玩家格，玩家也不能穿过 FOE 格。", GDD)
        self.assertIn("只有双方同格、FOE 踏到玩家格或玩家踏到 FOE 格时，才强制进入战斗（FOE 战不可撤退）；LURED 期间同格仍强制战斗。", GDD)
        self.assertIn("**观察**：玩家看见 FOE 时只把其位置记为**最后目击格**（空心底色标记），不进入战斗、不打断探索；标记只在再次看见 FOE 时刷新，不实时追踪。", GDD)
        self.assertIn("FOE 离开仍留原格，再进入视野才刷新，不实时跟随", PLAN)
        self.assertIn("玩家与 FOE 尝试对穿互相阻挡不换位", PLAN)
        self.assertIn("LURED 期间同格仍强制战斗", PLAN)

    def test_lure_and_incense(self) -> None:
        self.assertIn("| **剑修「引敌」（探索态）** | 主动；在**曼哈顿距离 ≤4 格**内选 1 只 FOE；目标点**固定为施放时玩家当前格** | **MP 8 + 1 tick + 冷却 6 tick** | 目标 FOE → LURED |", GDD)
        self.assertIn("| **引魂香** | 在**已自动记录地图**上任选可通行诱饵格：距玩家 **2–6 步**、距目标 FOE **≤3 步**（四邻 BFS 步数，见下） | **1 个引魂香 + 1 tick** | 目标 FOE → LURED |", GDD)
        self.assertIn("两者均令 FOE 进入 **LURED**：期间**忽略视觉/听觉**（否则诱导会被半路打断而不可用），以最短路径前往目标格；但同格仍强制战斗。", GDD)
        self.assertIn("到达后进入 **ARRIVED**：停 1 tick 恢复感知 → **RETURN** 回原路线。", GDD)
        self.assertIn("**目标非法时 UI 置灰，不扣资源与 tick。**", GDD)
        self.assertIn("探索态剑修引敌：曼哈顿 ≤4 格选 1 FOE、目标=施放时玩家格、MP 8 + 1 tick、冷却 6 tick→LURED", PLAN)
        self.assertIn("耗 1 个+1 tick→LURED，忽略感知、到达 ARRIVED 停 1 tick 恢复感知→RETURN", PLAN)
        for needle in (
            "- **距离度量（v1.5.2）**：引敌仍用**曼哈顿距离 ≤4 格**；引魂香的「距玩家 2–6 步」与「距目标 FOE ≤3 步」统一采用**可通行格上的四邻 BFS 最短步数**",
            "诱饵格须同时满足：① 已在自动记录地图上且地形可通行；② 非入口厅、存档龛、楼梯格；③ 非玩家当前格、非任一 FOE 当前格、非阵眼格；④ 距玩家 2–6 步、距所选目标 FOE ≤3 步。",
            "引魂香：已记录地图任选可通行诱饵格（距玩家 2–6 步、距 FOE ≤3 步，均为可通行格四邻 BFS 步数；非入口厅/存档龛/楼梯/玩家格/FOE 格/阵眼格）",
            "引魂香与阵眼落点合法性 | 引魂香仅高亮「距玩家 2–6 步、距目标 FOE ≤3 步」的四邻 BFS 步数合法格（隔墙路径不算、不可达非法）",
        ):
            with self.subTest(bfs=needle[:26]):
                self.assertTrue(needle in GDD or needle in PLAN)

    def test_narrow_corridor_and_blockade(self) -> None:
        self.assertIn("**狭窄通道**：指垂直于通行方向的左右两侧均为不可移动地块、宽度仅 1 格的通道；五人队伍在迷宫中共用玩家所在的一个格，全队站在该格即封住整个通道截面（不要求队员分占五格）。", GDD)
        gdd_rules = [
            "**主动施放与落点合法性（v1.5.2）**：探索态破甲阵消耗 **MP 10 + 1 tick**，在**玩家面朝方向正前方相邻 1 格**布下阵眼；合法落点须满足：① 网格内且地形可通行（墙或关闭的门为非法）；② **非安全区**（入口厅、存档龛）；③ 该格站有 FOE 时**合法但转入「直击破甲」分支**、不生成阵眼；④ **场上已有阵眼时禁止再施放**（按钮置灰，不扣 MP、不扣 tick、不推进世界，不覆盖也不刷新旧阵眼；阵眼到期移除后才可再布，直击分支同受此限）；楼梯格与采集点格允许布阵眼。",
            "**4 tick 计时（施放当 tick 计入）**：成功施放即生成阵眼并令 `remaining_ticks = 4`",
            "共覆盖**施放当 tick + 之后 3 个 tick** 的 FOE 移动判定，即 **4 次 FOE 移动阶段**。",
            "**施放瞬间 FOE 已站在该格（v1.5.2 定死保存与兑现）**：不在探索态立即消耗破甲，也不在 `foes[]` 中存「探索破甲回合数」，而是写入远征快照的 `pending_battle_modifiers.by_foe[foe_id]`：`initiative` 不变（直击不给先手），`armor_break_entry_rounds = max(旧值, 2)`；不生成阵眼。",
            "该修正**仅在该 FOE 的下一场 FOE 战**首回合开始时兑现为「该 FOE 获得 2 回合破甲」",
            "普通遭遇与其他 FOE 战不消耗、不转移；与围堵奖励同时存在时按 §4.1 取 max 合并。该 FOE 被击杀或本次远征结束时未兑现的标记作废。",
            "**封锁时机**：封锁 1 tick **精确发生在 FOE 移动阶段「试图进入阵眼格」的合法性检查时**（进入 BLOCKED）",
            "**可逃邻格（v1.5.1）**：封锁判定时，从**该 FOE 当前格**的**上、下、左、右四个相邻格**中，统计同时满足以下条件的格数：① 地形可通行；② 未被玩家队伍占据；③ 不是阵眼格；④ 未被另一只 FOE 占据。",
            "仅对被围堵的**该 FOE** 记录 `pending_battle_modifiers.by_foe[foe_id] = {initiative: true, armor_break_entry_rounds: max(旧值, 1)}`（同一 FOE 重复围堵不叠加、不延长、不刷新次数）",
            "该奖励**只在其下一场 FOE 战兑现**：普通遭遇不消耗奖励、先遇到另一只 FOE 不消耗也不转移；兑现后清除该 FOE 的标记。",
            "兑现定义：该战**首回合我方 5 人全部先于敌方行动**（仅当 `initiative=true` 时，队内仍按 AGI 降序，之后回合恢复正常 AGI 混排）",
            "该战**首回合开始时仅该 FOE 获得 `armor_break_entry_rounds` 回合破甲**（1 回合来自围堵、2 回合来自直击，只作用于该 FOE 且不带给其他敌人或后续战斗",
            "不满足则**仅封锁 1 tick**，不给先手与破甲。",
        ]
        for needle in gdd_rules:
            with self.subTest(rule=needle[:26]):
                self.assertIn(needle, GDD)
        plan_rules = [
            "围堵仅在窄道（垂直于通行方向左右不可移动、宽 1 格）且队伍站该格封截面、FOE 可逃邻格=该 FOE 当前格四邻中可通行/非队伍占据/非阵眼/非另一 FOE 占据的格数为 0 时成功（不算对角/自身/不沿 waypoint），宽 2 格不触发",
            "探索破甲阵 MP 10+1 tick、前方相邻格、持续 4 tick（施放当 tick 立即生效并计入 remaining=4→当 tick 末 3→…→0 移除，覆盖 4 次 FOE 移动判定）、同场最多 1 个、已有阵眼时禁止再施放（置灰、不扣 MP/tick、不推进世界、不覆盖不刷新）",
            "仅 FOE 移动阶段试图进入阵眼格时封锁 1 tick",
            "围堵成功仅对被围堵 FOE 记 pending_battle_modifiers.by_foe[foe_id]={initiative:true, armor_break_entry_rounds:max(旧值,1)}（重复不叠加不延长）",
            "仅在其下一场 FOE 战兑现：首回合我方 5 人全部先于敌方（队内 AGI 降序，之后恢复混排）+ 首回合开始仅该 FOE 破甲 1 回合；普通遭遇不消耗、先遇另一只 FOE 战不消耗不转移、兑现后清除、该 FOE 被击杀或远征结束作废",
            "施放瞬间 FOE 已站该格转为直击：写入同一 `pending_battle_modifiers.by_foe[foe_id]` 的 `armor_break_entry_rounds=max(旧值,2)`（`initiative` 不变、不生成阵眼），仅在该 FOE 下一场 FOE 战首回合兑现 2 回合破甲，与围堵奖励共存取 max",
        ]
        for needle in plan_rules:
            with self.subTest(rule=needle[:26]):
                self.assertIn(needle, PLAN)


class ShopAndItemTest(unittest.TestCase):
    def test_item_table(self) -> None:
        rows = table_rows(GDD, "| 道具 | 效果 | 价格 | 库存 / 补给 |")
        self.assertEqual(rows, [
            ["**回气散**", "HP +60", "30 金", "**库存上限 5**；每次回据点补至 5"],
            ["**清露丸**", "MP +30", "40 金", "**库存上限 5**；每次回据点补至 5"],
            ["**解毒符**", "**仅战斗中使用**：解除单个存活队员的**中毒**（不清除封印、破甲等其他状态；不能对倒地队员使用；消耗该队员当回合行动）；探索态不可用", "25 金", "**无限**"],
            ["**九转还魂丹**", "复活倒地队友，并回复其 **50% 最大 HP（下限 40）**", "120 金", "库存上限 2；回据点补至 2"],
            ["**引魂香**", "令 1 只 FOE 进入 LURED（见 §4.4）", "80 金", "库存上限 3；回据点补至 3"],
        ])
        self.assertIn("### 4.5 恢复、倒地、道具与商店（v1.4；v1.5.1 库存上限与解毒符口径）", GDD)
        self.assertIn("**所有道具消耗 1 tick（探索态）/该队员当回合行动（战斗内）**", GDD)
        self.assertIn("**解毒符仅可在战斗中使用**（探索态快捷栏置灰不可用）；其余 4 种道具按各自适用场景使用。", GDD)
        self.assertIn("**商店与购买不耗 tick**：据点内打开/关闭商店、翻页、调节数量、确认购买均为 0 探索 tick，不推进世界或 FOE。每次「回据点」（新档初始化、远征结算返回据点）把 5 种商品补至上限：回气散 **5**、清露丸 **5**、解毒符无限、九转还魂丹 2、引魂香 3；已在据点停留期间库存不自动回补；任何补货不得超过上限。", GDD)
        self.assertIn("道具效果、价格、库存与补给上限写入 `data/items.tres`、`data/shop.tres`。", GDD)
        self.assertIn("商店只出售 §4.5 的 5 种道具（回气散 30 金库存上限 5 回据点补至 5、清露丸 40 金库存上限 5 回据点补至 5、解毒符 25 金无限且仅战斗中使用、九转还魂丹 120 金库存上限 2 回据点补至 2、引魂香 80 金库存上限 3 回据点补至 3）", GDD)

    def test_recovery_rows(self) -> None:
        self.assertIn("| 回据点 | 存活队员 HP/MP 回满；倒地队友不自动复活；商店库存补至上限（回气散补至 5、清露丸补至 5、九转还魂丹补至 2、引魂香补至 3；解毒符保持无限） |", GDD)
        self.assertIn("| 存档点 | 按 `E`（0 tick）恢复队伍 HP/MP（回满），并允许进行层内手动存档（存档本身不耗 tick） |", GDD)
        self.assertIn("| 倒地与复活 | HP 归 0 即倒地、无法行动；倒地队友只能使用**九转还魂丹**复活；五人全部倒地 = 全灭 |", GDD)
        self.assertIn("回据点仅存活者回满 HP/MP、倒地者仍倒地，每次回据点商店库存回气散补至 5、清露丸补至 5、九转还魂丹补至 2、引魂香补至 3（解毒符无限）；据点内开合/停留不自动回补", PLAN)
        self.assertIn("战斗胜利不回满", PLAN)
        self.assertIn("五人倒地=全灭", PLAN)
        self.assertIn("倒地不可行动、常规回复无效、仅九转还魂丹复活", PLAN)
        self.assertIn("探索态除解毒符外道具耗 1 tick（推进世界）；战斗内任意道具耗该队员当回合行动", PLAN)


class InterfaceAndMapTest(unittest.TestCase):
    def test_nine_hub_screens(self) -> None:
        hub = slice_between(GDD, "### 10.1 据点 9 项界面", "**据点键鼠映射**：")
        rows = table_rows(hub, "| # | 界面 | 内容与可执行操作 |")
        self.assertEqual(len(rows), 9)
        self.assertEqual([r[1] for r in rows], ["**远征准备（启程）**", "**队伍整备**", "**行囊仓库**", "**锻造**", "**商店**", "**图鉴与统计**", "**存档管理**", "**设置**", "**返回标题 / 退出游戏**"])
        self.assertTrue(all(len(r) == 3 and r[2] for r in rows))
        self.assertIn("据点主界面为 9 项竖向菜单，恰好以下 9 项", GDD)
        self.assertIn("`cleared_once=true` 后仍可再次进入迷宫自由探索", GDD)
        self.assertIn("「继续远征」入口（跳存档管理）", GDD)
        self.assertIn("显示当前 `cleared_once`（未通关/已通关可自由探索）", GDD)
        self.assertIn("整备可换 2 槽装备并校验职业限制", PLAN)
        self.assertIn("据点恰有 9 项界面：远征准备、队伍整备、行囊仓库、锻造、商店、图鉴与统计、存档管理、设置、返回标题/退出", PLAN)
        self.assertIn("图鉴与统计：3 类采集点、11 个采集点位条目" if False else "3 类采集点、11 个采集点位条目", GDD)

    def test_controls_three_contexts(self) -> None:
        exploration = slice_between(GDD, "#### 10.2.1 探索态", "#### 10.2.2 战斗态")
        battle = slice_between(GDD, "#### 10.2.2 战斗态", "#### 10.2.3 通用界面映射")
        for row in (
            "| 前进一格（耗 1 tick，成功进入新格才掷遭遇） | `W` / `↑` | 左键点击 HUD「前进」 |",
            "| 后退一格（耗 1 tick，朝向不变） | `S` / `↓` | 左键点击 HUD「后退」 |",
            "| 左转 90° / 右转 90°（0 tick） | `A`/`D` 或 `←`/`→` | 左键点击 HUD「⟲ 左转」「⟳ 右转」 |",
            "| 原地等待 1 tick | `Space` | 左键点击 HUD「等待」 |",
            "| 同格交互：采集 / 存档点 / 门 / 开关 / 楼梯（耗 tick 见 §2.4） | `E` |",
            "| 打开/关闭只读地图（0 tick） | `M` | 左键点击 HUD「地图」 |",
            "| 打开/关闭远征菜单（0 tick，世界冻结） | `Esc` | 左键点击 HUD「菜单」 |",
            "| 破甲阵（阵师 Lv3；合法时耗 1 tick） | `F` 直接对正前方相邻 1 格施放 | 左键点击技能栏「破甲阵」 |",
        ):
            with self.subTest(row=row[:24]):
                self.assertIn(row, exploration)
        self.assertIn("`Q` 进入选择 → 合法 FOE 间用 `Tab`/`W`/`S` 切换目标 → `Enter` 确认；`Esc` 取消", exploration)
        self.assertIn("| 探索态使用道具（耗 1 tick） | `1` 回气散、`2` 清露丸、`3` 解毒符、`4` 九转还魂丹、`5` 引魂香 |", exploration)
        self.assertIn("| 快捷栏切页 / 查看技能、道具说明 | `Tab` 切换快捷栏页，悬停或选中项显示说明 |", exploration)
        self.assertIn("| 全局设置 | `F10` | 左键点击 HUD 齿轮 |", exploration)
        self.assertIn("**探索态解毒符恒置灰（仅战斗中使用：解除单个存活队员中毒，不清封印/破甲）。**", exploration)
        self.assertNotIn("`F5`", exploration)
        self.assertNotIn("`F9`", exploration)

        self.assertIn("| 选择主指令 | 数字键 `1` 攻击 / `2` 技能 / `3` 防御 / `4` 道具 / `5` 撤退 | 左键点击底部 5 个指令按钮 |", battle)
        self.assertIn("| 打开战斗暂停浮层（含设置） | `Esc` 在指令根层打开；`F10` 直接打开设置 | 左键点击右上角「设置/暂停」按钮 |", battle)
        self.assertIn("**战斗态专属约束**：`M` 地图键与地图按钮无效；存/读档按钮置灰且不响应快捷键；`Esc`/`F10` 打开的暂停浮层只冻结界面，不消耗回合、不改变行动顺序与状态，关闭后回到原指令层。FOE 战中「撤退」按钮置灰并显示「FOE 战不可撤退」。", battle)
        self.assertIn("据点 `1–9` 直达九项、`F10` 设置；战斗 `1–5` 为主指令（攻击/技能/防御/道具/撤退）、`F10` 设置、`M` 地图与存读档禁用", PLAN)
        self.assertNotIn("F5 快存", PLAN)
        self.assertNotIn("F9 读档", PLAN)

    def test_hud(self) -> None:
        hud = slice_between(GDD, "### 10.3 战斗 HUD（v1.5）", "### 10.4 设置（v1.5）")
        rows = table_rows(hud, "| 区域 | 必含信息与交互 |")
        self.assertEqual([r[0] for r in rows], ["**顶部战况条**", "**敌方区**", "**我方区**", "**指令区**", "**当前行动提示**", "**战斗日志与飘字**", "**详情/提示条**", "**结算/暂停浮层**"])
        text = "\n".join(r[1] for r in rows)
        for needle in ("普通遭遇", "FOE 战 · 玄甲傀将/噬魂灯", "R#", "行动顺序条", "脱战保护 ×2", "前后排标签", "5 张队员卡", "HP 当前/最大", "MP 当前/最大", "7 种状态", "防御 guard", "倒地", "攻击、技能、防御、道具、撤退", "回复自身最大 MP 10%，持续至下次行动前", "我方行动：剑修", "结算中…", "最近至少 5 条", "可滚动回看 30 条", "`F10 设置`", "不显示地图、存档、读档入口", "EXP 全队增加（含倒地者）", "不提供任何战斗内存档"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text)
        self.assertNotIn("层数", text)
        self.assertNotIn("宝箱", text)

    def test_settings(self) -> None:
        settings = slice_between(GDD, "### 10.4 设置（v1.5）", "### 10.5 只读地图（自动记录层，v1.5）")
        rows = table_rows(settings, "| 分组 | 项目 |")
        self.assertEqual([r[0] for r in rows], ["**显示**", "**音频**", "**操作**", "**界面与提示**", "**无障碍**", "**数据/关于**"])
        text = "\n".join(r[1] for r in rows)
        for needle in ("帧率上限（30/60[默认]/120/无限制）", "主音量、BGM、音效、环境音 4 条 0–100 滑条", "按键重绑定", "文字速度", "高对比图例", "色弱友好标记", "`generator_version=\"1.0.0\"`", "恢复默认设置", "不提供修改存档/种子/数值的调试入口", "`user://settings.cfg`"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text + settings)
        self.assertIn("设置不含探索 tick 世界冻结" if False else "打开时探索/战斗世界冻结但不耗 tick/回合", settings)

    def test_readonly_map(self) -> None:
        m = GDD[GDD.index("### 10.5 只读地图（自动记录层，v1.5）"):]
        self.assertIn("标题栏中央文字**固定为「自动记录·只读」**（字符串原样输出，不加后缀、不改成「地图编辑」等）。", m)
        self.assertIn("地图打开期间世界冻结、FOE 不移动、0 tick；战斗中打开无效（`M` 不响应、按钮置灰或隐藏）。", m)
        self.assertIn("右上/底部工具条仅允许「图例（展开/折叠）」「放大 `+`」「缩小 `−`」「复位视图」「关闭（M/Esc）」", m)
        rows = table_rows(m, "| 图例项 | 图形语义 | 数据来源 / 说明 |")
        self.assertEqual([r[0] for r in rows], ["已记录地面", "已记录墙体", "未记录区域", "当前位置与朝向", "入口厅（安全区）", "楼梯", "门", "采集点", "碎片遗物点", "存档点", "FOE 最后目击格"])
        self.assertTrue(all(len(r) == 3 and r[2] for r in rows))
        self.assertIn("采集点 | 草叶/矿镐/星点图标，分「未采集（亮）」与「已采集（灰+勾）」两状态", m)
        self.assertIn("碎片遗物点 | 遗简/残碑图标，分「未读（亮）」与「已读（灰+已读印记）」两状态；已读点按 `E` 仅可重读原文、不给金", m)
        self.assertIn("`map.markers.relic_points[]` + `map.relic_states{relic_id}`（每层固定 2 处）", m)
        self.assertIn("**空心轮廓 + 底色标记**（不显示朝向/实时位置/路线）", m)
        self.assertIn("不提供任何手动编辑入口：无涂画、画笔、符号/图章、文字标注、橡皮擦、改色、删格、清空、撤销/重做编辑、编辑模式切换或地图数据导入导出；工具栏与快捷键中均不存在这些功能。", m)
        self.assertIn("允许的操作只有：开关地图、缩放/平移视图、开合图例、悬停/点击已记录格子查看只读提示（地形类型、已知标记、FOE 最后目击时间）；点击空白格/未记录格不产生任何数据写入。", m)
        self.assertIn("引魂香选格模式只是一个临时高亮光标", m)
        self.assertNotIn("宝箱", m)
        self.assertNotIn("普通遭遇区", m)
        self.assertIn("标题固定「自动记录·只读」，无任何编辑/清除/标注入口", PLAN)
        self.assertIn("图例覆盖 §10.5 全部地图元素：已记录地面、已记录墙体、未记录区域、当前位置与朝向、入口厅（安全区）、楼梯、门、采集点（未采集/已采集两态）、存档点、FOE 最后目击格", PLAN)
        self.assertIn("图例含碎片遗物点（未读亮/已读灰+印记，每层固定 2 处），已收录点初始已读、按 E 只读原文不给金", PLAN)

    def test_risk_list_matches_v151(self) -> None:
        self.assertIn("| v1.5.1 已确认口径落地（回气散/清露丸库存上限 5 且每次回据点补至上限、解毒符仅战斗解除单个存活队员中毒、听觉改四邻 BFS、阵眼 4 tick 计入施放 tick 且已有阵眼禁重施、可逃邻格四邻计数、围堵奖励按 FOE 记账只兑现其下一场 FOE 战（方案 A）、战斗结束清全部状态、碎片遗物每层固定 2 处且首次仅 loot 流 20–40 金/永久收录/重复只读）", PLAN)
        self.assertNotIn("v1.5 待策划确认细项", PLAN)
        self.assertNotIn("15 技能表中标注“待补”", PLAN)


class V151RulesTest(unittest.TestCase):
    """v1.5.1 确认口径的细粒度回归：库存、解毒符、清状态、听觉、阵眼、围堵与碎片遗物。"""

    def test_shop_stock_caps_and_restock(self) -> None:
        rows = table_rows(GDD, "| 道具 | 效果 | 价格 | 库存 / 补给 |")
        stock = {r[0]: r[3] for r in rows}
        self.assertEqual(list(stock), ["**回气散**", "**清露丸**", "**解毒符**", "**九转还魂丹**", "**引魂香**"])
        self.assertEqual(stock["**回气散**"], "**库存上限 5**；每次回据点补至 5")
        self.assertEqual(stock["**清露丸**"], "**库存上限 5**；每次回据点补至 5")
        self.assertEqual(stock["**解毒符**"], "**无限**")
        self.assertEqual(stock["**九转还魂丹**"], "库存上限 2；回据点补至 2")
        self.assertEqual(stock["**引魂香**"], "库存上限 3；回据点补至 3")
        self.assertIn("回气散上限 5、回据点补至 5；清露丸上限 5、回据点补至 5；解毒符无限；九转还魂丹上限 2、回据点补至 2；引魂香上限 3、回据点补至 3", GDD)
        self.assertIn("首次进入游戏时按上表「上限」填满 `shop_stock`（回气散 5、清露丸 5、解毒符 `-1`、九转还魂丹 2、引魂香 3）", GDD)
        self.assertIn("「每次回据点」指远征结算返回/新档初始化，在据点内多次开合商店不重复补货", GDD)
        self.assertIn("每次「回据点」（新档初始化、远征结算返回据点）把 5 种商品补至上限：回气散 **5**、清露丸 **5**、解毒符无限、九转还魂丹 2、引魂香 3", GDD)
        self.assertIn("回气散 30 金上限 5、清露丸 40 金上限 5、解毒符 25 金无限且仅战斗中使用、九转还魂丹 120 金上限 2、引魂香 80 金上限 3", PLAN)
        for needle in ("把回气散补至 5", "清露丸补至 5", "九转还魂丹补至 2", "引魂香补至 3", "商店打开/翻页/购买 0 tick"):
            with self.subTest(needle=needle):
                self.assertIn(needle, PLAN)

    def test_antidote_is_combat_only(self) -> None:
        rows = table_rows(GDD, "| 道具 | 效果 | 价格 | 库存 / 补给 |")
        antidote = next(r for r in rows if r[0] == "**解毒符**")
        self.assertEqual(antidote[1], "**仅战斗中使用**：解除单个存活队员的**中毒**（不清除封印、破甲等其他状态；不能对倒地队员使用；消耗该队员当回合行动）；探索态不可用")
        self.assertEqual(antidote[2], "25 金")
        self.assertIn("**解毒符仅可在战斗中使用**（探索态快捷栏置灰不可用）", GDD)
        self.assertIn("**探索态解毒符恒置灰（仅战斗中使用：解除单个存活队员中毒，不清封印/破甲）。**", GDD)
        self.assertIn("解毒符探索态恒置灰、不耗 tick", GDD)
        self.assertIn("解毒符 25 金、无限（仅战斗中可用：解除单个存活队员中毒，不清封印/破甲，不可对倒地者使用，探索态置灰）", PLAN)
        self.assertIn("解毒符探索态置灰不耗 tick，仅战斗中对单个存活队员使用、解除中毒但不清封印/破甲", PLAN)
        self.assertNotIn("探索态使用任意道具", GDD)

    def test_battle_end_clears_every_status_and_guard(self) -> None:
        self.assertIn("**战斗结束清空（v1.5.1）**：战斗以胜利或成功撤退结束时，立即清空双方所有单位的全部战斗状态（中毒、封印、破甲、护盾、嘲讽、剑意、聚灵阵）与防御 guard 标记，不带入探索或下一场战斗；倒地状态不因此解除（仍按九转还魂丹/回据点/升级规则处理）。阵眼与冷却属于探索态，不随战斗结束清空。", GDD)
        self.assertIn("战斗以胜利或成功撤退结束时立即清空双方全部 7 种战斗状态与 guard，不带入探索/下场战斗（倒地不因此解除）", PLAN)
        self.assertIn("战斗以胜利或成功撤退结束时立即清空双方全部 7 种状态与 guard，不带入探索/下场战斗（倒地不清除）", PLAN)
        self.assertIn("战斗胜利或成功撤退立即清空双方全部 7 种状态与 guard", PLAN)

    def test_hearing_is_four_neighbour_bfs_not_euclidean_range(self) -> None:
        rows = table_rows(GDD, "| FOE | 特点与巡逻 | 视锥 / 视距 | 听觉 |")
        hearing = {r[0]: r[3] for r in rows}
        self.assertEqual(hearing["**玄甲傀将**"], "**四邻 BFS ≤2 步**（隔墙不传声）")
        self.assertEqual(hearing["**噬魂灯**"], "**四邻 BFS ≤3 步**（隔墙不传声）")
        self.assertIn("四邻 BFS 最短步数", GDD)
        self.assertIn("只走上下左右，起点与终点均计入步数", GDD)
        for needle in ("墙与不可通行格不可通过", "**隔墙不传声**", "不按曼哈顿直线/对角距离", "玄甲傀将 **≤2 步**、噬魂灯 **≤3 步**", "安全区格仍算可通行地形（仅 FOE 不可进入），单位占据不阻断声传播"):
            with self.subTest(needle=needle):
                self.assertIn(needle, GDD)
        self.assertIn("按上述四邻 BFS 听觉步数判定是否构成听觉刺激", GDD)
        self.assertIn("产生碰撞声源并按 FOE 四邻 BFS 听觉步数判定", PLAN)
        self.assertNotIn("按上述听觉距离", GDD)
        self.assertNotIn("按 FOE 听觉距离判定", PLAN)

    def test_formation_eye_lasts_four_ticks_and_blocks_recast(self) -> None:
        self.assertIn("④ **场上已有阵眼时禁止再施放**（按钮置灰，不扣 MP、不扣 tick、不推进世界，不覆盖也不刷新旧阵眼；阵眼到期移除后才可再布，直击分支同受此限）", GDD)
        self.assertIn("成功施放即生成阵眼并令 `remaining_ticks = 4`", GDD)
        self.assertIn("该 tick 结束时 `4→3`，此后每个耗 tick 的探索动作结束时递减 `3→2→1→0`，到 0 立即移除", GDD)
        self.assertIn("共覆盖**施放当 tick + 之后 3 个 tick** 的 FOE 移动判定，即 **4 次 FOE 移动阶段**", GDD)
        self.assertIn("该格站有 FOE 时**合法但转入「直击破甲」分支**、不生成阵眼", GDD)
        self.assertIn("探索破甲阵 MP 10+1 tick、前方相邻格、持续 4 tick（施放当 tick 立即生效并计入 remaining=4→当 tick 末 3→…→0 移除，覆盖 4 次 FOE 移动判定）、同场最多 1 个、已有阵眼时禁止再施放（置灰、不扣 MP/tick、不推进世界、不覆盖不刷新）", PLAN)

    def test_blockade_reward_is_per_foe_and_escape_cells_are_four_neighbours(self) -> None:
        for needle in (
            "从**该 FOE 当前格**的**上、下、左、右四个相邻格**中，统计同时满足以下条件的格数",
            "① 地形可通行；② 未被玩家队伍占据；③ 不是阵眼格；④ 未被另一只 FOE 占据",
            "**不沿巡逻路线/waypoint 判断、不算对角、不把 FOE 自身当前格计入**",
            "仅当数量为 0 且玩家位于窄道格才围堵成功",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, GDD)
        self.assertIn("仅对被围堵的**该 FOE** 记录 `pending_battle_modifiers.by_foe[foe_id] = {initiative: true, armor_break_entry_rounds: max(旧值, 1)}`", GDD)
        self.assertIn("普通遭遇不消耗奖励、先遇到另一只 FOE 不消耗也不转移", GDD)
        self.assertIn("该 FOE 被击杀或本次远征结束时未兑现的标记作废", GDD)
        self.assertIn("兑现定义：该战**首回合我方 5 人全部先于敌方行动**（仅当 `initiative=true` 时，队内仍按 AGI 降序，之后回合恢复正常 AGI 混排）", GDD)
        self.assertIn("该战**首回合开始时仅该 FOE 获得 `armor_break_entry_rounds` 回合破甲**（1 回合来自围堵、2 回合来自直击", GDD)
        self.assertIn("`pending_battle_modifiers.by_foe[foe_id] = {initiative: true, armor_break_entry_rounds: max(旧值, 1)}`", GDD)
        self.assertIn("围堵奖励按 FOE 记账只兑现其下一场 FOE 战（方案 A）", PLAN)
        self.assertIn("仅在其下一场 FOE 战兑现：首回合我方 5 人全部先于敌方（队内 AGI 降序，之后恢复混排）+ 首回合开始仅该 FOE 破甲 1 回合", PLAN)
        self.assertIn("围堵成功仅对被围堵 FOE 记 pending_battle_modifiers.by_foe[foe_id]={initiative:true, armor_break_entry_rounds:max(旧值,1)}（重复不叠加不延长）", PLAN)

    def test_relic_points_use_layout_and_loot_streams_and_are_once_only(self) -> None:
        table = slice_between(GDD, "| 阶段 | 固定消耗 |", "\n\n")
        relic_row = next(r for r in table.splitlines() if r.strip().startswith("| 碎片遗物 |"))
        self.assertIn("固定 2 处；按 `relic_1 → relic_2` 顺序", relic_row)
        self.assertIn("合法格升序表各抽 1 次索引（抽中移除该格，共 2 次）", relic_row)
        self.assertIn("再从碎片文本 `relic_id` 升序池抽 2 次（第 2 次从余下池抽，不重复，共 2 次）", relic_row)
        self.assertIn("`layout.relic_points[{relic_id, pos}]` 并纳入 §3.4 网格 BFS", GDD)
        self.assertIn("`relic_points[{relic_id,pos}]`（固定 2 处）", GDD)
        self.assertIn("`relic_states{relic_id:\"read\"\\|\"unread\"}`", GDD)
        self.assertIn("站在**同格按 `E`** 属普通交互：**耗 1 tick、推进世界、不掷普通遭遇**（不套用前/中/后区概率，也不走采集成功率）", GDD)
        self.assertIn("从独立 **`loot` 流抽 1 次 20–40 金（含端点整数）**，直接加入 `expedition_pack.gold`", GDD)
        self.assertIn("**结算时并入永久 `codex.relics[]`**（全灭、主动撤退、通关都保留，图鉴不因全灭扣除）", GDD)
        self.assertIn("**不抽 `loot`、不给金币**；布局生成时已收录的遗物点初始即标为已读，按 `E` 只读", GDD)
        self.assertIn("已读点不因读档重置，读档不能重掷遗物金币", GDD)
        self.assertIn("`codex.relics[]` | array(string) | 采集图鉴、FOE 击杀图鉴、永久已读碎片遗物 id（结算时并入远征中 `relic_states=read` 的 id；首次拾取给金后加入，重复只读不再给金）", GDD)
        self.assertIn("layout 流新增碎片遗物 2 处落位 2 次索引 + relic_id 2 次抽取（第 2 次余池、不重复，共 4 次），每层固定 2 处", PLAN)
        self.assertIn("碎片遗物（每层固定 2 处、同格按 E 耗 1 tick、首次仅走 loot 流抽 20–40 金、永久图鉴、重复只读不给金）", PLAN)


class AppendixAlignmentTest(unittest.TestCase):
    """GDD v1.5.2 为唯一现行标准；04 附录 v2.0 只作从属明细，且不得再含旧口径。"""

    def test_appendix_is_subordinate_reference_not_competing_truth_source(self) -> None:
        self.assertIn("> 配套文档：《01_垂直切片GDD.md》（**v1.5.2**）｜版本：**v2.0（2026-12-27）**｜定位：**从属数值明细表 / 实现速查表**", APPENDIX)
        self.assertIn("**真源约定**：《01_垂直切片GDD.md》为**唯一现行标准**。", APPENDIX)
        self.assertIn("**不得反过来修改 GDD 规则**", APPENDIX)
        self.assertIn("两者出现任何不一致，一律以 GDD 为准，并以 GDD 为准修正本附录", APPENDIX)
        self.assertIn("## 0. v2.0 对齐说明（修复与 GDD v1.5.1 的旧版冲突）", APPENDIX)
        self.assertIn("《04_战斗与职业数值附录.md》（**v2.0，从属数值明细表**）", PLAN)
        self.assertIn("| 文档真源一致性 |", PLAN)
        self.assertIn("附录中异常命中 `×1.5` 无 FOE 惩罚、派生上限不含属性项、中毒 `max(1,floor(5%MaxHP))`、护盾/破甲/嘲讽 `1/2/2` 回合、破甲阵 Lv3、撤退存活平均 AGI 且失败耗整回合", PLAN)

    def test_conflict_table_current_column_is_rewritten_to_v152(self) -> None:
        rows = table_rows(APPENDIX, "| 项目 | 旧 04（已废弃） | 现行 GDD / 本附录 v2.0 |")
        current = {r[0]: r[2] for r in rows}
        self.assertEqual(
            list(current),
            ["异常命中", "派生上限", "中毒伤害", "状态持续", "破甲阵解锁", "战斗中撤退", "剑意 / 聚灵阵 / 识宝", "敌人 / 装备 / 配方 / 初始物资"],
        )
        expected = {
            "异常命中": ["`clamp(基础 + (施术者LUK − 目标LUK)×1.5, 20, 95)%`", "**无 FOE 惩罚**"],
            "派生上限": ["**不含属性项**", "`职业HP0 + (Lv−1)×HP成长 + 装备HP加成`", "MP 同理"],
            "中毒伤害": ["`max(1, floor(最大HP × 0.05))`"],
            "状态持续": ["**护盾 1 / 破甲 2 / 嘲讽 2 回合**"],
            "破甲阵解锁": ["**阵师 Lv3**（战斗与探索两行均为 Lv3）"],
            "战斗中撤退": ["**存活平均 AGI**；失败**耗掉整个回合**"],
            "剑意 / 聚灵阵 / 识宝": ["剑意「我方物理伤害 +15%」", "聚灵阵「造成伤害 +20%」", "识宝采集 +10pp、锻造 **+8pp**"],
            "敌人 / 装备 / 配方 / 初始物资": ["全部按 GDD §4.4、§5.1–5.3 重写", "新增普通敌完整数值、行动模式与掉落表"],
        }
        for key, needles in expected.items():
            for needle in needles:
                with self.subTest(row=key, needle=needle):
                    self.assertIn(needle, current[key])

    def test_resources_formulas_and_statuses_match_v152(self) -> None:
        section = slice_between(APPENDIX, "## 1. 属性、资源与职业基础数值", "## 2. 战斗公式与系数表")
        self.assertIn("`HP_max = 职业HP0 + (Lv−1)×每级HP + 装备HP加成`", section)
        self.assertIn("`MP_max = 职业MP0 + (Lv−1)×每级MP + 装备MP加成`", section)
        self.assertIn("不是基础属性、不计入 6 项；上限由职业初值、固定成长与装备决定", section)
        self.assertNotIn("VIT×2", section)
        self.assertNotIn("INT×2", section)

        rows = table_rows(APPENDIX, "| 项目 | 精确公式 / 规则 |")
        rules = {r[0]: r[1] for r in rows}
        self.assertIn("`clamp(基础概率 + (施术者 LUK − 目标 LUK) × 1.5, 20, 95)%`", rules["异常命中率"])
        self.assertIn("100% 必中效果不掷", rules["异常命中率"])
        self.assertIn("`clamp(80 + 识宝加成 + LUK × 0.2, 50, 99)%`", rules["采集成功率"])
        self.assertIn("识宝加成 = **+10 个百分点**", rules["采集成功率"])
        self.assertIn("`clamp(配方基础成功率 + 识宝加成 8, 0, 95)%`；走独立 `forge` 流", rules["锻造成功率"])
        self.assertIn("`max(1, floor(MP_max × 0.10))`", rules["防御"])
        self.assertIn("该队员下次行动开始前", rules["防御"])
        retreat = {r[0]: r[1] for r in table_rows(APPENDIX, "| 项 | 精确规则 |")}
        self.assertIn("`clamp(round(60 + (我方存活平均AGI − 敌方存活平均AGI) × 2), 30, 90)%`", retreat["战斗中「撤退」"])
        self.assertIn("选择后我方本回合余下行动全部取消并掷 1 次", retreat["战斗中「撤退」"])
        self.assertIn("**耗掉整个回合**", retreat["撤退失败"])
        self.assertIn("**玩家恢复到遭遇前格与遭遇前朝向**", retreat["撤退成功"])

        status = {r[0]: r for r in table_rows(APPENDIX, "| 状态 | 类型 | 效果 | 持续时间 |")}
        self.assertIn("`max(1, floor(最大HP × 0.05))`", status["中毒"][2])
        self.assertEqual(status["中毒"][3], "3 回合")
        self.assertEqual(status["封印"][3], "2 回合")
        self.assertEqual(status["破甲"][3], "2 回合；围堵破甲入场 1 回合；探索破甲直击带入 2 回合")
        self.assertEqual(status["护盾"][3], "1 回合")
        self.assertEqual(status["嘲讽"][3], "2 回合")
        self.assertEqual(status["剑意"][3], "2 回合")
        self.assertEqual(status["聚灵阵"][3], "2 回合")
        self.assertIn("全体攻击不受影响", status["嘲讽"][2])
        self.assertIn("同名状态刷新不叠加", APPENDIX)
        self.assertIn("剑意 +15% 与聚灵阵 +20% = ×1.35", APPENDIX)

    def test_enemy_roster_compositions_and_drops_are_complete(self) -> None:
        normal = table_rows(APPENDIX, "| 敌人 | 出现区域 | 站位 | HP | ATK | VIT | MAG | RES | AGI | EXP | 行动模式（每回合 1 次） |")
        self.assertEqual([r[0] for r in normal], ["**纸傀**", "**山魈**", "**怨骨**", "**灯笼妖**", "**石髓**"])
        self.assertTrue(all(len(r) == 11 for r in normal))
        self.assertTrue(all(all(cell for cell in r) for r in normal))
        foes = table_rows(APPENDIX, "| FOE | 站位 | HP | ATK | VIT | MAG | RES | AGI | EXP | 行动模式 |")
        self.assertEqual([r[0] for r in foes], ["**玄甲傀将**", "**噬魂灯**"])
        self.assertTrue(all(len(r) == 10 for r in foes))
        self.assertEqual([foes[0][i] for i in (2, 3, 9)], ["560", "26", "傀刃：物理 1.0×；每第 3 回合「镇岳斩」物理 1.3×"])
        self.assertEqual([foes[1][i] for i in (2, 3, 9)], ["430", "16", "噬魂符：法术 1.0×；每第 3 回合「凝魂焰」法术 1.3×"])
        self.assertIn("**FOE 战不可撤退**", APPENDIX)
        self.assertIn("玄甲傀将 = 120–180 金（`loot` 流 1 抽）+ 玄铁×2 + **傀将玄核×2**", APPENDIX)
        self.assertIn("噬魂灯 = 120–180 金（`loot` 流 1 抽）+ 星砂×1 + **魂灯芯×2**", APPENDIX)

        groups = table_rows(APPENDIX, "| 区域 | 群 ID | 编成（前排 / 后排） | 权重 | 金币区间（每场 1 抽） |")
        self.assertEqual([(r[0], r[1]) for r in groups], [("前区", "F1"), ("前区", "F2"), ("前区", "F3"), ("中区", "M1"), ("中区", "M2"), ("中区", "M3"), ("后区", "B1"), ("后区", "B2"), ("后区", "B3")])
        by_zone: dict[str, int] = {}
        for zone, _, _, weight, _ in groups:
            by_zone[zone] = by_zone.get(zone, 0) + int(weight.rstrip("%"))
        self.assertEqual(by_zone, {"前区": 100, "中区": 100, "后区": 100})
        self.assertEqual({r[4] for r in groups}, {"15–22 金", "20–28 金", "26–35 金"})
        self.assertIn("每场 2–4 只，与 GDD §4.4 一致", APPENDIX)

        drops = {r[0]: r for r in table_rows(APPENDIX, "| 敌人 | 掉落素材 | 判定概率 |")}
        self.assertEqual(len(drops), 5)
        for name, (material, chance) in {"纸傀": ("灵草×1", "30%"), "山魈": ("灵草×1", "40%"), "怨骨": ("玄铁×1", "35%"), "灯笼妖": ("星砂×1", "35%"), "石髓": ("玄铁×2", "45%")}.items():
            with self.subTest(enemy=name):
                self.assertEqual(drops[name][1:], [material, chance])

        zones = table_rows(APPENDIX, "| 区域 | 判定概率 | 掉落装备（等概率抽 1 件） |")
        self.assertEqual([(r[0], r[1]) for r in zones], [("前区", "8%"), ("中区", "10%"), ("后区", "12%")])
        self.assertIn("残纹木盾（见 §7.2）", zones[0][2])
        self.assertIn("符纹布袍（见 §7.2）", zones[1][2])
        self.assertIn("断锋铁刃（见 §7.2）", zones[2][2])
        self.assertIn("FOE 不掉装备", APPENDIX)

    def test_appendix_equipment_and_recipes_align_with_gdd(self) -> None:
        gdd_equipment = [r[:3] for r in table_rows(GDD, "| 装备 | 槽位 / 适用职业 | 加成 | 掉落区域 |")]
        appendix_equipment = table_rows(APPENDIX, "| 装备 | 槽位 / 适用职业 | 加成 |")
        self.assertEqual(appendix_equipment, gdd_equipment)
        self.assertEqual([r[0] for r in appendix_equipment], ["残纹木盾", "符纹布袍", "断锋铁刃"])

        header = "| # | 配方 → 产出 | 产出属性 | 解锁条件 | 材料 | 费用 | 基础成功率 | 失败扣罚 |"
        gdd_recipes = table_rows(GDD, header)
        appendix_recipes = table_rows(APPENDIX, header)
        self.assertEqual(len(gdd_recipes), 8)
        self.assertEqual(len(appendix_recipes), 8)
        for gdd_row, appendix_row in zip(gdd_recipes, appendix_recipes):
            for index in (0, 1, 2, 4, 5, 6, 7):
                with self.subTest(recipe=gdd_row[0], column=index):
                    self.assertEqual(appendix_row[index], gdd_row[index])
        self.assertEqual(appendix_recipes[7][3], "阵师 Lv4 + `cleared_once=true`")
        self.assertIn("解锁条件读取永久进度（全灭/撤退不回退）", APPENDIX)
        self.assertIn("试玩调参改 `.tres` 与 GDD，不改逻辑代码", APPENDIX)


class V152RulesTest(unittest.TestCase):
    """v1.5.2 定死的实现边界：撤退落点、直击破甲、AI、掉落、六步结算与五流逐抽。"""

    def test_retreat_restores_pre_battle_player(self) -> None:
        for needle in (
            "**战斗撤退后的落点与朝向（v1.5.2 统一）**：进入任意战斗时记录 `pre_battle_player = {pos{x,y}, facing}`（含普通遭遇与 FOE 强制战）",
            "撤退成功后**玩家恢复到遭遇前格与遭遇前朝向**，HP/MP 保留战后值、不回城、不清空地图、不扣素材，本次遭遇的普通敌不保留并保持清除",
            "两只 FOE 的位置与状态维持进入战斗那一刻的 `foes[]`，未兑现的 `pending_battle_modifiers` 保留",
            "| `pre_battle_player` | object/null | 进入战斗瞬间记录的 `{pos{x,y}, facing}`（v1.5.2）；撤退成功时据此恢复遭遇前格与朝向，非战斗状态为 null |",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        self.assertIn("玩家恢复到遭遇前格与遭遇前朝向", APPENDIX)
        self.assertIn("撤退成功（掷 `combat` 流 1 次通过）后玩家精确回到该格与该朝向", PLAN)
        self.assertIn("置 `encounter_grace_ticks=2`", PLAN)

    def test_direct_hit_armor_break_uses_pending_modifier(self) -> None:
        for needle in (
            "该格站有 FOE 时**合法但转入「直击破甲」分支**、不生成阵眼",
            "而是写入远征快照的 `pending_battle_modifiers.by_foe[foe_id]`：`initiative` 不变（直击不给先手），`armor_break_entry_rounds = max(旧值, 2)`；不生成阵眼",
            "该修正**仅在该 FOE 的下一场 FOE 战**首回合开始时兑现为「该 FOE 获得 2 回合破甲」",
            "普通遭遇与其他 FOE 战不消耗、不转移；与围堵奖励同时存在时按 §4.1 取 max 合并",
            "直击记 `armor_break_entry_rounds=max(旧值,2)` 且 `initiative` 不变",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        self.assertIn("`pending_battle_modifiers.by_foe[foe_id] = {initiative: bool, armor_break_entry_rounds: int}`", GDD)
        self.assertIn("**直击破甲 2 回合（经 `pending_battle_modifiers` 带入下一场 FOE 战）**", APPENDIX)
        self.assertIn("探索直击破甲 | 阵师 Lv3 在探索态对正前方相邻格施放破甲阵", PLAN)
        self.assertIn("`pending_battle_modifiers.by_foe[xuanjia].armor_break_entry_rounds` 置 2 且 `initiative` 不变", PLAN)

    def test_enemy_ai_targeting_rules_align_between_gdd_and_appendix(self) -> None:
        gdd_ai = table_rows(GDD, "| 敌方攻击类型 | 目标选择 |")
        appendix_ai = table_rows(APPENDIX, "| 敌方攻击类型 | 目标选择 |")
        self.assertEqual(gdd_ai, appendix_ai)
        rules = {r[0]: r[1] for r in gdd_ai}
        self.assertEqual(list(rules), ["物理单体", "法术单体", "全体攻击"])
        self.assertIn("我方**前排存活者**中「当前 HP / 最大 HP」最低者", rules["物理单体"])
        self.assertIn("同值按队伍位次：剑修→影卫", rules["物理单体"])
        self.assertIn("**若我方存在存活嘲讽施加者，强制改为该施加者，无视前后排与 HP 条件**", rules["物理单体"])
        self.assertIn("我方**全体存活者**中有效 `RES` 最低者", rules["法术单体"])
        self.assertIn("同值按队伍位次：剑修→影卫→方士→医修→阵师", rules["法术单体"])
        self.assertIn("**不受嘲讽影响**", rules["法术单体"])
        self.assertIn("我方全体存活者逐人独立掷命中与伤害，倒地者跳过", rules["全体攻击"])
        self.assertIn("**不受嘲讽影响**", rules["全体攻击"])
        self.assertIn("同一敌人每回合只选 1 次目标并执行 1 次指令", GDD)
        self.assertIn("敌人 AI 选目标与装备掉落 | 我方前排剑修/影卫均存活", PLAN)

    def test_normal_enemy_equipment_drop_tables_match_gdd_and_appendix(self) -> None:
        gdd_equipment = table_rows(GDD, "| 装备 | 槽位 / 适用职业 | 加成 | 掉落区域 |")
        self.assertEqual(
            gdd_equipment,
            [
                ["残纹木盾", "armor / 全职业", "VIT +1、最大 HP +8", "前区"],
                ["符纹布袍", "armor / 方士、医修、阵师", "RES +2、最大 HP +5", "中区"],
                ["断锋铁刃", "weapon / 剑修、影卫", "武器攻 +10、AGI +1", "后区"],
            ],
        )
        for needle in (
            "普通敌按区域编成 2–4 只/场，完整数值、行动模式与敌群权重表见《04_战斗与职业数值附录.md》§6.1–6.3",
            "金币每场按区域从 `loot` 流抽 1 次（前区 15–22、中区 20–28、后区 26–35，均落在 15–35 区间内）",
            "**素材掉落**：战斗胜利后按敌群槽位顺序逐只独立判定",
            "**装备掉落**：**仅普通敌战**，每场胜利按所在区域掷 1 次概率（前区 8% / 中区 10% / 后区 12%）",
            "命中后从该区域表抽 1 次索引选 1 件战利品装备，进入 `expedition_pack.equipment`；**全灭不扣掉落装备**",
            "FOE 不掉装备，其掉落为专属稀有素材",
            "战利品装备共 3 件（残纹木盾、符纹布袍、断锋铁刃，属性见 §5.2），不与 8 条锻造产物重复",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        self.assertIn("普通敌战胜利按区域掷装备掉落（前 8%/中 10%/后 12%）", PLAN)
        self.assertIn("掉落装备进入 `expedition_pack.equipment`，全灭不扣（GDD §5.3）", APPENDIX)

    def test_five_streams_draw_order_is_fully_specified(self) -> None:
        rows = table_rows(GDD, "| 流 | 触发时点 | 固定逐抽顺序（不得调换、不得按 Dictionary/Set 遍历序抽取） |")
        self.assertEqual([r[0] for r in rows], ["`encounter`", "`combat`", "`loot`", "`forge`"])
        order = {r[0]: r[2] for r in rows}
        expected = {
            "`encounter`": ["① 遭遇判定 1 抽（前区 12% / 中区 18% / 后区 24%）", "② 按所在区域从敌群权重表抽群模板 1 次", "③ 按模板固定槽位顺序展开敌人及前后排（**不额外抽 RNG**）"],
            "`combat`": ["① 命中 1 抽 → ② 暴击 1 抽 → ③ 伤害浮动 `rand(0.9,1.1)` 1 抽 → ④ 若技能带基础概率减益", "连击每段独立重复该序列", "全体攻击对每个目标独立重复", "治疗与必中状态不抽", "撤退全队指令掷 1 次"],
            "`loot`": ["① 战斗胜利金币 1 抽", "② 按敌群槽位顺序逐只抽素材掉落", "③ 普通敌装备掉落概率 1 抽，命中再从区域装备表抽索引 1 次", "④ 采集尝试成功率 1 抽", "⑤ 碎片遗物首次拾取金币 1 抽（20–40 金；重复/已收录只读不抽）"],
            "`forge`": ["成功率 1 抽（§5.2）；失败扣 50% 材料为确定性计算、不抽数"],
        }
        for stream, needles in expected.items():
            for needle in needles:
                with self.subTest(stream=stream, needle=needle):
                    self.assertIn(needle, order[stream])
        for needle in (
            "`forge` 流固定由 `SEED_SALT + \"|forge|\" + generator_version` 派生、状态写入永久档 `rng_forge`",
            "**五流状态互不共享**，PRNG 统一为自实现 SplitMix64，绝不用 Godot 全局 RNG",
            "也不得在快照外私自 reseed 或跳过抽取",
            "| `encounter_grace_ticks` | int | 脱战保护剩余 tick（0–2） |",
            "| `rng_streams` | object | 独立随机流状态：`encounter`、`loot`、`combat`",
            "| `rng_forge` | object | 独立 `forge` 流状态 `{seed_hex, state_hex, draw_count}`（SplitMix64）",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        appendix_streams = table_rows(APPENDIX, "| 流 | 触发时点 | 固定抽取顺序 |")
        self.assertEqual([r[0] for r in appendix_streams], ["`layout`", "`encounter`", "`combat`", "`loot`", "`forge`"])
        self.assertIn("读取同一存档 20 次，下一次遭遇编成、战利品、采集、锻造结果完全复现", PLAN)
        self.assertIn("据点锻造只消耗 `rng_forge`、不推进远征三流", PLAN)

    def test_tick_six_steps_return_soft_timeout_and_blocked_pause(self) -> None:
        for needle in (
            "**每 tick 结算顺序（v1.5.2 写死，所有耗 tick 的探索动作统一走此序列）**：",
            "1. **玩家动作执行**：校验合法性（非法不扣资源与 tick）",
            "2. **探索计时与冷却更新**：`pending_battle_modifiers` 不递减",
            "3. **FOE 逐只结算**：固定顺序 `玄甲傀将 → 噬魂灯`",
            "4. **普通遭遇判定**：仅当本 tick 成功进入新格、非安全区、`encounter_grace_ticks = 0` 时",
            "5. **自动视野记录与自动标记**",
            "6. **tick 末计时收尾**：阵眼 `remaining_ticks −1`（到 0 移除）",
            "**RETURN 满 8 tick 仍未抵达原路点**：**不瞬移、不放弃、不重置巡逻**",
            "8 tick 仅作**超时软阈值**",
            "**BLOCKED 期间原状态计时暂停**",
            "`pre_blocked_state` 与 `pre_blocked_state_timer` 恢复结算",
            "存档时若 FOE 处于 BLOCKED，这两项一并写入远征快照",
            "| `pending_battle_modifiers` | object |",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        self.assertIn("FOE 已在第 3 步完成结算，不会因遭遇被冻结", GDD)
        self.assertIn("BLOCKED 当 tick 跳过感知与状态转换、`state_timer` 保持不变", PLAN)
        self.assertIn("RETURN 计时超过 8 tick 仍未到 waypoint 时不瞬移、不放弃、不重置巡逻", PLAN)

    def test_incense_bfs_and_eye_placement_legality(self) -> None:
        for needle in (
            "**距离度量（v1.5.2）**：引敌仍用**曼哈顿距离 ≤4 格**",
            "统一采用**可通行格上的四邻 BFS 最短步数**",
            "诱饵格须同时满足：① 已在自动记录地图上且地形可通行；② 非入口厅、存档龛、楼梯格；③ 非玩家当前格、非任一 FOE 当前格、非阵眼格；④ 距玩家 2–6 步、距所选目标 FOE ≤3 步",
            "UI 仅高亮合法格，非法目标置灰、不扣道具与 tick",
            "**主动施放与落点合法性（v1.5.2）**：探索态破甲阵消耗 **MP 10 + 1 tick**",
            "合法落点须满足：① 网格内且地形可通行（墙或关闭的门为非法）；② **非安全区**（入口厅、存档龛）",
            "③ 该格站有 FOE 时**合法但转入「直击破甲」分支**、不生成阵眼",
            "楼梯格与采集点格允许布阵眼",
            "**站位本身不自动触发**，必须主动施放；不合法时 UI 置灰、不扣资源与 tick",
        ):
            with self.subTest(gdd=needle):
                self.assertIn(needle, GDD)
        self.assertIn("引魂香仅高亮「距玩家 2–6 步、距目标 FOE ≤3 步」的四邻 BFS 步数合法格", PLAN)
        self.assertIn("墙或关闭的门、安全区格、已有阵眼时非法（置灰不扣 MP/tick），站有 FOE 时合法并转直击分支，楼梯/采集点格允许", PLAN)
        self.assertIn("距玩家 **2–6 步**、距目标 FOE **≤3 步**（四邻 BFS 步数，见下）", GDD)


class DocsPackagingTest(unittest.TestCase):
    """docs/ 必须保留在仓库供人阅读，但被 Godot 资源扫描/打包排除。"""

    def test_docs_directory_is_marked_gdignore(self) -> None:
        marker = ROOT / "docs" / ".gdignore"
        self.assertTrue(marker.is_file(), "docs/.gdignore 缺失会让文档进入 Godot 的文件系统扫描/导出")
        self.assertEqual(marker.read_bytes(), b"", ".gdignore 应保持空标记文件，不能写说明文字或 BOM")
        for name in (
            "01_垂直切片GDD.md",
            "02_切片实施与验证计划.md",
            "03_原创合规与软著材料清单.md",
            "04_战斗与职业数值附录.md",
        ):
            with self.subTest(name=name):
                self.assertTrue((ROOT / "docs" / name).is_file())

    def test_future_export_presets_do_not_reinclude_docs(self) -> None:
        presets = ROOT / "export_presets.cfg"
        if not presets.exists():
            return
        text = presets.read_text(encoding="utf-8")
        for match in re.finditer(r'include_filter="([^"]*)"', text):
            with self.subTest(include_filter=match.group(1)):
                self.assertNotIn("docs/", match.group(1))
                self.assertNotIn("docs\\", match.group(1))


if __name__ == "__main__":
    unittest.main()
