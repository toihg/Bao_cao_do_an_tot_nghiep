import math

print("=== 1. VERIFY SECTION 2.7 (15-STEP EXAMPLE) ===")
vecs = {
    "P1":  [0.8006, 0.2002, 0.5604, 0.0701],
    "Ptn": [0.0999, 0.1498, 0.0999, 0.9786],
    "P1p": [0.7795, 0.2199, 0.5796, 0.0899],
    "C1":  [0.8205, 0.1801, 0.5403, 0.0500],
    "C2":  [0.1998, 0.9192, 0.3297, 0.0799],
}
for k, v in vecs.items():
    norm = math.sqrt(sum(x*x for x in v))
    print(f"  ||{k}||_2 = {norm:.6f}")

# Step 5-6: Weights, Temporal Decay (half-life = 7 days = 604800s), Session Recency (0.55 + 0.45 * 0.95^k)
events = [
    ("k=0 ADD_TO_CART P1",  4.50, 0,      0),
    ("k=1 VIEW 2s Ptn",     0.15, 300,    1),
    ("k=2 VIEW 20s P1p",    1.80, 604800, 2),
]
w = []
for name, we, dt, idx in events:
    decay = 0.5 ** (dt / 604800.0)
    recency = 0.55 + 0.45 * (0.95 ** idx)
    wi = we * decay * recency
    w.append(wi)
    print(f"  {name}: decay={decay:.6f}, recency={recency:.6f}, w={wi:.6f}")

# Step 7: Category weights & noise filter
w_lap_raw = w[0] + w[2]
w_lap = w_lap_raw * 2.50
w_tai = w[1] * 0.20
share_tai = w_tai / (w_lap + w_tai)
print(f"  W_Laptop_raw={w_lap_raw:.6f}, W_Laptop={w_lap:.6f}, W_TaiNghe={w_tai:.6f}, share_TaiNghe={share_tai:.6f}")

# Step 8-9: Profile vector
p_raw = [(w[0]*vecs["P1"][i] + w[2]*vecs["P1p"][i]) / w_lap_raw for i in range(4)]
p_norm = math.sqrt(sum(x*x for x in p_raw))
p_u = [x / p_norm for x in p_raw]
print("  p_raw =", [round(x, 6) for x in p_raw])
print("  p_u   =", [round(x, 6) for x in p_u])

# Step 10: Price range
p_bar = (w[0]*35.0 + w[2]*33.0) / w_lap_raw
p_min, p_max = 0.65 * p_bar, 1.45 * p_bar
print(f"  P_bar={p_bar:.4f}, P_min={p_min:.4f}, P_max={p_max:.4f}")

# Step 11-14: Cosine, Price, Spec, Total
for name, price, ov in [("C1", 34.0, 2/3), ("C2", 14.0, 0.0)]:
    sv = sum(vecs[name][i]*p_u[i] for i in range(4))
    sb = 1.00
    sp = 1.00 if p_min <= price <= p_max else max(0.20, price / p_min)
    ss = 0.35 + 0.65 * ov
    st = 0.50*sv + 0.25*sb + 0.15*sp + 0.10*ss
    print(f"  {name}: S_vec={sv:.6f}, S_beh={sb:.2f}, S_price={sp:.6f}, S_spec={ss:.6f}, S_total={st:.6f}")

print("\n=== 2. VERIFY TABLE 4.3 (tab:real-ranking) ===")
rows = [
    ("ASUS ROG Strix G16 G614PW", 0.9494, 1.00, 1.0000, 0.8050, 0.9552),
    ("MSI Stealth 16 AI+ B3WF",   0.9394, 1.00, 1.0000, 0.8050, 0.9502),
    ("ASUS ROG Strix G16 G614PH", 0.9407, 1.00, 0.6865, 0.8700, 0.9103),
    ("MSI Prestige 14 AI+ D3MG",  0.9407, 1.00, 0.6003, 0.5450, 0.8649),
    ("HP 250R G10 CC9C0PT",       0.9431, 1.00, 0.3432, 0.5450, 0.8275),
]
for name, sv, sb, sp, ss, rep in rows:
    calc = 0.50*sv + 0.25*sb + 0.15*sp + 0.10*ss
    print(f"  {name:28s}: calc={calc:.6f} (round4={calc:.4f}), reported={rep:.4f}, diff={calc-rep:+.6f}")
