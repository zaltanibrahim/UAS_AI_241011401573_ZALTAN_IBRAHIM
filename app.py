from pathlib import Path
import streamlit as st
from ai_engine import ForwardChainingCFEngine

BASE_DIR = Path(__file__).resolve().parent
KB_PATH = BASE_DIR / "data" / "knowledge_base.json"

st.set_page_config(
    page_title="Sistem Pakar Diagnosis Gangguan Laptop & Jaringan",
    page_icon="💻",
    layout="wide",
)

engine = ForwardChainingCFEngine(KB_PATH)

if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0
if "last_output" not in st.session_state:
    st.session_state.last_output = None
if "validation_error" not in st.session_state:
    st.session_state.validation_error = ""

# --- BERANDA & PETUNJUK SINGKAT ---
st.title("Sistem Pakar Diagnosis Gangguan Laptop & Koneksi Jaringan")
st.caption(
    "Metode: Forward Chaining + Certainty Factor (CF) | Prototipe Akademik Mata Kuliah Kecerdasan Buatan"
)

with st.expander("Petunjuk Penggunaan & Batasan Sistem", expanded=False):
    st.markdown(
        """
        1. **Pilih gejala** yang sedang dialami pada laptop atau koneksi jaringan.
        2. **Tentukan tingkat keyakinan (CF User)** untuk tiap gejala yang dipilih (`0.2` s.d. `1.0`).
        3. Klik **Jalankan Diagnosis** untuk melihat peringkat diagnosis, aturan aktif, dan langkah inferensi.
        4. Gunakan tombol **Reset / Skenario Baru** untuk menguji kasus lain secara mandiri.
        5. **Batasan:** Sistem ini merupakan prototipe berbasis aturan pakar pada domain terbatas; hasil diagnosis awal perlu diverifikasi lanjutan pada perangkat aktual.
        """
    )

col_reset, _ = st.columns([1, 5])
with col_reset:
    if st.button("Reset / Skenario Baru", type="secondary"):
        st.session_state.reset_counter += 1
        st.session_state.last_output = None
        st.session_state.validation_error = ""
        st.rerun()

st.divider()

# --- FORM KONSULTASI ---
st.subheader("1. Form Konsultasi Gejala")

selected_facts_cf: dict[str, float] = {}
cf_options = list(engine.cf_scale.keys()) if engine.cf_scale else [
    "Tidak Yakin (0.2)",
    "Kurang Yakin (0.4)",
    "Cukup Yakin (0.6)",
    "Yakin (0.8)",
    "Sangat Yakin (1.0)",
]
cf_map = engine.cf_scale if engine.cf_scale else {
    "Tidak Yakin (0.2)": 0.2,
    "Kurang Yakin (0.4)": 0.4,
    "Cukup Yakin (0.6)": 0.6,
    "Yakin (0.8)": 0.8,
    "Sangat Yakin (1.0)": 1.0,
}

with st.form(key=f"consultation_form_{st.session_state.reset_counter}"):
    for code, desc in engine.facts.items():
        c1, c2 = st.columns([3, 2])
        with c1:
            checked = st.checkbox(
                f"**[{code}]** {desc}",
                key=f"chk_{code}_{st.session_state.reset_counter}",
            )
        with c2:
            cf_label = st.selectbox(
                f"Keyakinan ({code})",
                options=cf_options,
                index=3,
                key=f"cf_{code}_{st.session_state.reset_counter}",
                label_visibility="collapsed",
            )
        if checked:
            selected_facts_cf[code] = float(cf_map[cf_label])

    submitted = st.form_submit_button("Jalankan Diagnosis", type="primary")

if submitted:
    if not selected_facts_cf:
        st.session_state.validation_error = (
            "Pilih minimal **1 gejala** terlebih dahulu sebelum menjalankan diagnosis."
        )
        st.session_state.last_output = None
    else:
        invalid_vals = [v for v in selected_facts_cf.values() if not (0.0 < v <= 1.0)]
        if invalid_vals:
            st.session_state.validation_error = (
                "Nilai Certainty Factor harus berada pada rentang lebih dari 0.0 hingga 1.0."
            )
            st.session_state.last_output = None
        else:
            st.session_state.validation_error = ""
            st.session_state.last_output = engine.infer(selected_facts_cf)

if st.session_state.validation_error:
    st.error(st.session_state.validation_error)

# --- HASIL & JEJAK PENALARAN ---
output = st.session_state.last_output
if output is not None:
    st.divider()
    st.subheader("2. Hasil Diagnosis & Rekomendasi Tindakan")

    results = output["results"]
    if not results:
        st.warning(
            "Kombinasi gejala yang dipilih belum memicu aturan diagnosis yang spesifik. "
            "Coba tambahkan gejala pendukung lain."
        )
    else:
        top = results[0]
        st.success(
            f"**Diagnosis Utama:** {top['name']} ({top['conclusion_id']}) — "
            f"**CF: {top['cf']} ({top['percentage']}%)**"
        )

        for idx, item in enumerate(results, start=1):
            with st.container(border=True):
                st.markdown(
                    f"### #{idx} — {item['name']} (`{item['conclusion_id']}`) | "
                    f"CF: **{item['cf']}** (**{item['percentage']}%**)"
                )
                st.write(f"**Penjelasan:** {item['description']}")
                st.info(f"**Saran Penanganan:** {item['solution']}")

    st.subheader("3. Aturan Aktif & Langkah Inferensi (Trace Log)")
    if not output["active_rules"]:
        st.write("Belum ada aturan yang terpenuhi seluruh premisnya.")
    else:
        for step in output["active_rules"]:
            premise_text = ", ".join(
                f"{p} (CF={cf})" for p, cf in step["premise_cfs"].items()
            )
            st.markdown(
                f"- **Langkah {step['step']} — Aturan `{step['rule_id']}`:** "
                f"Premis terpenuhi: [{premise_text}] → "
                f"$CF_{{min}} = {step['min_premise_cf']}$, "
                f"$CF_{{pakar}} = {step['cf_expert']}$, "
                f"$CF_{{aturan}} = {step['cf_rule_result']}$ → "
                f"**{step['conclusion_name']} (`{step['conclusion_id']}`)** "
                f"(CF terupdate: **{step['updated_conclusion_cf']}**). "
                f"*Alasan:* {step['explanation']}"
            )