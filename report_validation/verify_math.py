#!/usr/bin/env python3
"""
Verification script for:
1. Chapter 2 (Section 2.7) 15-step Recommendation worked example (exact NumPy math).
2. Chapter 4 (Section 4.3.2) Real Hybrid Ranking breakdown on the 5 Laptop candidates
   from deployment_evidence.json using exact UnifiedRankingEngine.java rules.
"""
import json
import math
import os
import numpy as np
import psycopg

OUT_DIR = "/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/report_validation"
os.makedirs(OUT_DIR, exist_ok=True)


def l2_norm(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def verify_worked_example():
    print("=== 1. VERIFYING 15-STEP WORKED EXAMPLE ===")
    # Simplified 4D vectors (NOT actual 384D all-MiniLM-L6-v2 vectors)
    v_p1_raw = np.array([0.80, 0.20, 0.56, 0.07])         # ASUS ROG Strix G16 (35M, Gaming)
    v_hp_noise_raw = np.array([0.10, 0.15, 0.10, 0.98])   # Tai nghe Bluetooth (1.2M)
    v_p1p_raw = np.array([0.78, 0.22, 0.58, 0.09])        # Lenovo Legion 5 (33M, Gaming, 7 days ago)

    v_c1_raw = np.array([0.82, 0.18, 0.54, 0.05])         # Candidate C1: Acer Predator Helios (34M)
    v_c2_raw = np.array([0.20, 0.92, 0.33, 0.08])         # Candidate C2: HP 250 Office (14M)

    v_p1 = l2_norm(v_p1_raw)
    v_hp = l2_norm(v_hp_noise_raw)
    v_p1p = l2_norm(v_p1p_raw)
    v_c1 = l2_norm(v_c1_raw)
    v_c2 = l2_norm(v_c2_raw)

    print("L2-normalized v(P1):", np.round(v_p1, 4))
    print("L2-normalized v(P_headphone):", np.round(v_hp, 4))
    print("L2-normalized v(P'1):", np.round(v_p1p, 4))
    print("L2-normalized v(C1):", np.round(v_c1, 4))
    print("L2-normalized v(C2):", np.round(v_c2, 4))

    # Chronological order (newest first!):
    # k=0: t=0s (today), ADD_TO_CART on P1 (Laptop, 35M)
    # k=1: t=300s ago (5 mins ago), VIEW 2s on Tai nghe (1.2M) -> bounced noise < 3s
    # k=2: t=604800s ago (7 days ago), VIEW 20s on P'1 (Laptop, 33M)
    HALF_LIFE = 7.0 * 86400.0
    events = [
        {"k": 0, "name": "P1 (ADD_TO_CART)", "cat": "Laptop", "price": 35.0, "w_ev": 4.50, "dt": 0.0, "vec": v_p1, "dur": 0, "high": True},
        {"k": 1, "name": "Tai nghe (VIEW 2s)", "cat": "Tai nghe", "price": 1.2, "w_ev": 0.15, "dt": 300.0, "vec": v_hp, "dur": 2, "high": False},
        {"k": 2, "name": "P'1 (VIEW 20s, 7d ago)", "cat": "Laptop", "price": 33.0, "w_ev": 1.80, "dt": HALF_LIFE, "vec": v_p1p, "dur": 20, "high": True},
    ]

    for e in events:
        decay = math.exp(-math.log(2.0) * e["dt"] / HALF_LIFE)
        recency = 0.55 + 0.45 * (0.95 ** e["k"])
        e["decay"] = decay
        e["recency"] = recency
        e["w_final"] = e["w_ev"] * decay * recency
        print(f"k={e['k']} {e['name']}: w_ev={e['w_ev']:.2f}, decay={decay:.6f}, recency={recency:.6f}, w={e['w_final']:.6f}")

    # Category weights & noise filtering
    w_lap_raw = events[0]["w_final"] + events[2]["w_final"]
    w_lap = w_lap_raw * 2.50  # high intent
    w_hp_raw = events[1]["w_final"]
    w_hp = w_hp_raw * 0.20    # count<=1 and dur<3s
    total_cat_w = w_lap + w_hp
    hp_ratio = w_hp / total_cat_w
    print(f"W_Laptop_raw={w_lap_raw:.6f}, W_Laptop={w_lap:.6f}")
    print(f"W_TaiNghe_raw={w_hp_raw:.6f}, W_TaiNghe={w_hp:.6f}, ratio={hp_ratio:.6f} (<0.03 -> filtered!)")

    # Weighted average & L2 norm for Laptop cluster -> profile_vector
    p_raw = (events[0]["w_final"] * v_p1 + events[2]["w_final"] * v_p1p) / w_lap_raw
    p_u = l2_norm(p_raw)
    print("p_raw:", np.round(p_raw, 6))
    print("p_u (L2-normalized):", np.round(p_u, 6), "norm=", np.linalg.norm(p_u))

    # Preferred price range
    p_avg = (events[0]["w_final"] * 35.0 + events[2]["w_final"] * 33.0) / w_lap_raw
    p_min = max(0.0, 0.65 * p_avg)
    p_max = 1.45 * p_avg
    print(f"avgPrice={p_avg:.4f}M, [P_min, P_max]=[{p_min:.4f}M, {p_max:.4f}M]")

    # Candidate Cosine Similarity (dot product of L2-normalized vectors, clamped to [0,1])
    sim_c1 = max(0.0, min(1.0, float(np.dot(v_c1, p_u))))
    sim_c2 = max(0.0, min(1.0, float(np.dot(v_c2, p_u))))
    print(f"CosineSim(C1)={sim_c1:.6f}, CosineSim(C2)={sim_c2:.6f}")

    # Hybrid Ranking (UnifiedRankingEngine):
    # User history tokens in LAPTOP: {laptop:form:gaming, laptop:ram:16gb, laptop:gpu:discrete} (3 tokens)
    # C1 tokens: {laptop:form:gaming, laptop:ram:16gb, laptop:gpu:discrete} -> 3/3 = 1.0 -> S_spec = 1.00
    # Or if C1 has 2/3 tokens (e.g. gaming + discrete, 32gb): overlap = 2/3 -> S_spec = 0.35 + 0.65*(2/3) = 0.783333
    s_beh_c1, s_price_c1, s_spec_c1 = 1.00, 1.00, 0.35 + 0.65 * (2.0 / 3.0)
    s_tot_c1 = 0.50 * sim_c1 + 0.25 * s_beh_c1 + 0.15 * s_price_c1 + 0.10 * s_spec_c1

    s_beh_c2, s_price_c2, s_spec_c2 = 1.00, 14.0 / p_min, 0.35 + 0.65 * 0.0
    s_tot_c2 = 0.50 * sim_c2 + 0.25 * s_beh_c2 + 0.15 * s_price_c2 + 0.10 * s_spec_c2

    print(f"C1: S_vec={sim_c1:.4f}, S_beh={s_beh_c1:.2f}, S_price={s_price_c1:.4f}, S_spec={s_spec_c1:.4f} => S_total={s_tot_c1:.4f}")
    print(f"C2: S_vec={sim_c2:.4f}, S_beh={s_beh_c2:.2f}, S_price={s_price_c2:.4f}, S_spec={s_spec_c2:.4f} => S_total={s_tot_c2:.4f}")
    return {
        "v_p1": np.round(v_p1, 4).tolist(),
        "v_hp": np.round(v_hp, 4).tolist(),
        "v_p1p": np.round(v_p1p, 4).tolist(),
        "v_c1": np.round(v_c1, 4).tolist(),
        "v_c2": np.round(v_c2, 4).tolist(),
        "weights": [round(e["w_final"], 4) for e in events],
        "w_lap_raw": round(w_lap_raw, 4),
        "w_lap": round(w_lap, 4),
        "w_hp": round(w_hp, 4),
        "hp_ratio": round(hp_ratio, 5),
        "p_u": np.round(p_u, 4).tolist(),
        "p_avg": round(p_avg, 2),
        "p_min": round(p_min, 2),
        "p_max": round(p_max, 2),
        "c1": {"s_vec": round(sim_c1, 4), "s_beh": 1.0, "s_price": 1.0, "s_spec": round(s_spec_c1, 4), "s_total": round(s_tot_c1, 4)},
        "c2": {"s_vec": round(sim_c2, 4), "s_beh": 1.0, "s_price": round(s_price_c2, 4), "s_spec": 0.35, "s_total": round(s_tot_c2, 4)},
    }


def compute_real_ranking_table():
    print("\n=== 2. COMPUTING REAL HYBRID RANKING FOR 5 EVIDENCE CANDIDATES ===")
    with open("/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/experiment_data/deployment_evidence.json", encoding="utf-8") as f:
        ev = json.load(f)
    pmin = ev["pg_profile_row"]["preferred_price_min"]
    pmax = ev["pg_profile_row"]["preferred_price_max"]

    DSN = "host=localhost port=5434 dbname=regulation_db user=regulation_user password=regulation_password"
    # User profile tokens from the 6 seed laptops (high-end gaming/creator laptops)
    def extract_laptop_tokens(name, desc, specs):
        txt = (name + " " + (desc or "") + " " + json.dumps(specs or {}, ensure_ascii=False)).lower()
        t = set()
        if any(k in txt for k in ["mỏng nhẹ", "slim", "ultrabook", "văn phòng"]): t.add("laptop:form:ultrabook")
        if any(k in txt for k in ["gaming", "loq", "legion", "tuf", "rog", "predator"]): t.add("laptop:form:gaming")
        if any(k in txt for k in ["đồ họa", "creator", "workstation", "proart"]): t.add("laptop:form:creator")
        if any(k in txt for k in ["8gb", "8 gb"]): t.add("laptop:ram:8gb")
        if any(k in txt for k in ["16gb", "16 gb"]): t.add("laptop:ram:16gb")
        if any(k in txt for k in ["24gb", "32gb", "64gb"]): t.add("laptop:ram:32gb_plus")
        if any(k in txt for k in ["rtx", "geforce", "radeon rx"]): t.add("laptop:gpu:discrete")
        if any(k in txt for k in ["tích hợp", "iris", "intel arc", "uhd"]): t.add("laptop:gpu:integrated")
        if any(k in txt for k in ["apple", "m1", "m2", "m3", "m4"]): t.add("laptop:gpu:apple_silicon")
        if any(k in txt for k in ["13 inch", "13.", "14 inch", "14."]): t.add("laptop:size:compact")
        if any(k in txt for k in ["15 inch", "15.", "16 inch", "16."]): t.add("laptop:size:large")
        return t

    with psycopg.connect(DSN) as conn:
        with conn.cursor() as cur:
            # Exact same 6 seed laptops used in collect_evidence_and_run_eval.py
            cur.execute("""
                SELECT p.name, p.short_description, p.specifications FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE p.active = true AND c.name = 'Laptop' AND p.stock_quantity > 0
                ORDER BY p.rating_average DESC, p.price DESC LIMIT 6
            """)
            user_tokens = set()
            for r in cur.fetchall():
                user_tokens |= extract_laptop_tokens(r[0], r[1], r[2])

            rows = []
            for c in ev["pg_vector_candidates"]:
                cur.execute("SELECT name, short_description, specifications, price FROM products WHERE id = %s", (c["id"],))
                pname, pdesc, pspecs, pprice = cur.fetchone()
                pprice = float(pprice)
                s_vec = max(0.0, min(1.0, c["cosine_sim"]))
                s_beh = 1.00  # Primary = Laptop
                if pmin <= pprice <= pmax:
                    s_price = 1.00
                elif pprice < pmin:
                    s_price = max(0.20, pprice / pmin)
                else:
                    s_price = max(0.20, pmax / pprice)
                cand_tokens = extract_laptop_tokens(pname, pdesc, pspecs)
                if not cand_tokens:
                    s_spec = 0.65
                else:
                    matched = len(cand_tokens & user_tokens)
                    overlap = matched / max(1, len(user_tokens))
                    s_spec = min(1.00, 0.35 + 0.65 * overlap)
                s_total = 0.50 * s_vec + 0.25 * s_beh + 0.15 * s_price + 0.10 * s_spec
                rows.append({
                    "name": pname,
                    "price": pprice,
                    "s_vector": round(s_vec, 4),
                    "s_behavior": round(s_beh, 2),
                    "s_price": round(s_price, 4),
                    "s_spec": round(s_spec, 4),
                    "s_total": round(s_total, 4),
                })
    rows.sort(key=lambda x: x["s_total"], reverse=True)
    for i, r in enumerate(rows):
        r["rank"] = i + 1
        print(f"Rank {r['rank']}: {r['name']} | vec={r['s_vector']} beh={r['s_behavior']} price={r['s_price']} spec={r['s_spec']} => total={r['s_total']}")
    return rows


if __name__ == "__main__":
    ex = verify_worked_example()
    rk = compute_real_ranking_table()
    with open(os.path.join(OUT_DIR, "verified_results.json"), "w", encoding="utf-8") as f:
        json.dump({"worked_example": ex, "real_ranking": rk}, f, ensure_ascii=False, indent=2)
    print("Saved report_validation/verified_results.json")
