import json
from pathlib import Path
from typing import Any


class ForwardChainingCFEngine:
    """Mesin inferensi Forward Chaining dengan Certainty Factor (CF)."""

    def __init__(self, knowledge_base_path: str | Path) -> None:
        self.kb_path = Path(knowledge_base_path)
        with self.kb_path.open("r", encoding="utf-8") as f:
            self.kb: dict[str, Any] = json.load(f)

        self.facts: dict[str, str] = self.kb["facts"]
        self.conclusions: dict[str, dict[str, str]] = self.kb["conclusions"]
        self.rules: list[dict[str, Any]] = self.kb["rules"]
        self.cf_scale: dict[str, float] = self.kb.get("cf_scale", {})

    @staticmethod
    def combine_cf(cf1: float, cf2: float) -> float:
        """Menggabungkan dua nilai CF positif: CF1 + CF2 * (1 - CF1)."""
        combined = cf1 + cf2 * (1.0 - cf1)
        return round(min(max(combined, 0.0), 1.0), 4)

    def infer(self, user_facts_cf: dict[str, float]) -> dict[str, Any]:
        """
        Menjalankan forward chaining berdasarkan fakta & nilai CF dari pengguna.
        user_facts_cf: mapping {kode_gejala: cf_user}, contoh {"G01": 0.8, "G02": 1.0}
        """
        valid_facts: dict[str, float] = {
            fact_id: float(cf_val)
            for fact_id, cf_val in user_facts_cf.items()
            if fact_id in self.facts and float(cf_val) > 0.0
        }

        working_memory: dict[str, float] = dict(valid_facts)
        conclusion_cf: dict[str, float] = {}
        active_rules: list[dict[str, Any]] = []
        inference_steps: list[dict[str, Any]] = []
        fired_rule_ids: set[str] = set()

        step_counter = 1
        progressed = True

        while progressed:
            progressed = False
            for rule in self.rules:
                rule_id = rule["id"]
                if rule_id in fired_rule_ids:
                    continue

                premises: list[str] = rule["if"]
                if all(p in working_memory for p in premises):
                    fired_rule_ids.add(rule_id)
                    progressed = True

                    premise_cfs = {p: working_memory[p] for p in premises}
                    min_premise_cf = min(premise_cfs.values())
                    cf_expert = float(rule["cf_expert"])
                    cf_rule_result = round(min_premise_cf * cf_expert, 4)

                    target_id = rule["then"]
                    prev_cf = conclusion_cf.get(target_id, 0.0)
                    new_cf = (
                        cf_rule_result
                        if target_id not in conclusion_cf
                        else self.combine_cf(prev_cf, cf_rule_result)
                    )
                    conclusion_cf[target_id] = new_cf
                    working_memory[target_id] = new_cf

                    rule_record = {
                        "step": step_counter,
                        "rule_id": rule_id,
                        "premises": premises,
                        "premise_cfs": premise_cfs,
                        "min_premise_cf": min_premise_cf,
                        "cf_expert": cf_expert,
                        "cf_rule_result": cf_rule_result,
                        "conclusion_id": target_id,
                        "conclusion_name": self.conclusions[target_id]["name"],
                        "previous_conclusion_cf": prev_cf,
                        "updated_conclusion_cf": new_cf,
                        "explanation": rule["explanation"],
                    }
                    active_rules.append(rule_record)
                    inference_steps.append(rule_record)
                    step_counter += 1

        ranked_results = []
        for cid, final_cf in sorted(
            conclusion_cf.items(), key=lambda item: item[1], reverse=True
        ):
            info = self.conclusions[cid]
            ranked_results.append(
                {
                    "conclusion_id": cid,
                    "name": info["name"],
                    "cf": final_cf,
                    "percentage": round(final_cf * 100, 2),
                    "description": info["description"],
                    "solution": info["solution"],
                }
            )

        return {
            "input_facts": valid_facts,
            "results": ranked_results,
            "active_rules": active_rules,
            "inference_steps": inference_steps,
        }