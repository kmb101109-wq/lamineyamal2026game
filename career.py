"""Persistent player career data for FOOTBALL LEGACY."""
from __future__ import annotations
import json
import random
from pathlib import Path

SAVE_PATH = Path(__file__).with_name("football_legacy_save.json")
POSITIONS = ["ST", "CF", "LW", "RW", "CAM", "CM", "CDM", "CB", "LB", "RB", "GK"]
NATIONS = ["대한민국", "스페인", "브라질", "프랑스", "잉글랜드", "일본", "아르헨티나"]
TEAMS = ["서울 유나이티드", "부산 웨이브", "인천 블루윙", "수원 레드", "대전 시티"]

class Career:
    def __init__(self, data=None):
        self.data = data or self.fresh()

    @staticmethod
    def fresh():
        return {"created": False, "name": "유망주", "nationality": "대한민국", "age": 16,
                "height": 178, "weight": 70, "position": "ST", "foot": "오른발",
                "kit_color": [45, 145, 230], "skin_color": [220, 177, 143],
                "team": TEAMS[0], "season": 1, "day": 1, "actions": 0, "energy": 90,
                "fatigue": 10, "condition": 90, "trust": 45, "level": 1, "xp": 0,
                "money": 300, "contract": 2, "retired": False,
                "stats": {"속도": 68, "슈팅": 64, "패스": 58, "드리블": 66, "수비": 38, "피지컬": 62},
                "matches": 0, "goals": 0, "assists": 0, "rating_sum": 0.0,
                "season_log": [], "random_uses": 0}

    @classmethod
    def load(cls):
        try:
            return cls(json.loads(SAVE_PATH.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError):
            return cls()

    def save(self):
        SAVE_PATH.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    @property
    def overall(self):
        vals = self.data["stats"].values()
        return round(sum(vals) / len(vals))

    def randomize(self):
        if self.data["random_uses"] >= 8:
            return False
        self.data["random_uses"] += 1
        d = self.data
        d["name"] = random.choice(["민준", "지우", "도윤", "하준", "서준", "이든"])
        d["nationality"] = random.choice(NATIONS)
        d["age"] = random.randint(15, 18)
        d["height"] = random.randint(165, 195)
        d["weight"] = random.randint(55, 90)
        d["position"] = random.choice(POSITIONS)
        d["foot"] = random.choice(["오른발", "왼발", "양발"])
        d["kit_color"] = random.choice([[45,145,230],[205,52,58],[40,165,120],[235,180,45],[130,90,190]])
        d["skin_color"] = random.choice([[220,177,143],[185,130,95],[125,82,60],[238,204,171]])
        for key in d["stats"]: d["stats"][key] = random.randint(45, 75)
        return True

    def action(self, kind):
        d = self.data
        if d["actions"] >= 5: return "오늘 행동을 모두 사용했습니다."
        d["actions"] += 1
        if kind == "휴식":
            d["energy"] = min(100, d["energy"] + 24); d["fatigue"] = max(0, d["fatigue"] - 20)
            d["condition"] = min(100, d["condition"] + 12)
        else:
            stat = {"슈팅 훈련":"슈팅", "패스 훈련":"패스", "드리블 훈련":"드리블", "피지컬 훈련":"피지컬", "팀 훈련":"속도"}[kind]
            d["energy"] = max(5, d["energy"] - 12); d["fatigue"] = min(100, d["fatigue"] + 9)
            d["stats"][stat] = min(99, d["stats"][stat] + 1)
            d["xp"] += 25
            if d["xp"] >= d["level"] * 100:
                d["xp"] -= d["level"] * 100; d["level"] += 1
            d["trust"] = min(100, d["trust"] + 1)
        if d["actions"] == 5:
            d["day"] += 1; d["actions"] = 0; d["energy"] = min(100, d["energy"] + 8)
            return "하루가 끝났습니다. 다음 날로 넘어갑니다."
        return f"{kind} 완료"

    def record_match(self, result):
        d = self.data
        rating = result["rating"]
        d["matches"] += 1; d["goals"] += result["goals"]; d["assists"] += result["assists"]
        d["rating_sum"] += rating; d["trust"] = max(0, min(100, d["trust"] + (3 if rating >= 7 else -2 if rating < 5.5 else 1)))
        d["energy"] = max(0, d["energy"] - 30); d["fatigue"] = min(100, d["fatigue"] + 28)
        d["season_log"].append({"season":d["season"], "opponent":result["opponent"], "score":result["score"], "rating":rating})
        d["day"] += 1
        if d["matches"] % 10 == 0:
            d["season"] += 1
            d["age"] += 1
            d["contract"] = max(0, d["contract"] - 1)
            d["money"] += max(0, 500 + d["trust"] * 12)
            d["contract"] = max(1, d["contract"])
        self.save()
