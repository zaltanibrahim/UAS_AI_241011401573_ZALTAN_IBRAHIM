from pathlib import Path
from ai_engine import ForwardChainingCFEngine

BASE_DIR = Path(__file__).resolve().parent.parent
engine = ForwardChainingCFEngine(BASE_DIR / "data" / "knowledge_base.json")

scenarios = [
    {
        "id": "SK-01",
        "name": "Layar hitam + beep berulang saat dinyalakan",
        "input": {"G01": 0.8, "G02": 1.0},
        "expected_top": "K01",
        "expected_cf": 0.72,
    },
    {
        "id": "SK-02",
        "name": "Mati mendadak saat beban berat + panas & kipas kencang",
        "input": {"G03": 0.8, "G04": 0.8},
        "expected_top": "K02",
        "expected_cf": 0.72,
    },
    {
        "id": "SK-03",
        "name": "Baterai cepat habis + hanya menyala saat pakai charger",
        "input": {"G05": 1.0, "G06": 0.8},
        "expected_top": "K03",
        "expected_cf": 0.874,
    },
    {
        "id": "SK-04",
        "name": "Wi-Fi terhubung tanpa internet + ping domain gagal",
        "input": {"G07": 0.8, "G08": 1.0},
        "expected_top": "K04",
        "expected_cf": 0.8416,
    },
    {
        "id": "SK-05",
        "name": "Adapter Wi-Fi tidak terdeteksi sistem",
        "input": {"G09": 0.6},
        "expected_top": "K05",
        "expected_cf": 0.51,
    },
    {
        "id": "SK-06",
        "name": "Input kosong / tidak ada gejala dipilih",
        "input": {},
        "expected_top": None,
        "expected_cf": None,
    },
]

for sc in scenarios:
    res = engine.infer(sc["input"])
    actual_top = res["results"][0]["conclusion_id"] if res["results"] else None
    actual_cf = res["results"][0]["cf"] if res["results"] else None
    match = (actual_top == sc["expected_top"]) and (actual_cf == sc["expected_cf"])
    print(
        f"{sc['id']} | match={match} | "
        f"Expected=({sc['expected_top']}, {sc['expected_cf']}) | "
        f"Actual=({actual_top}, {actual_cf})"
    )