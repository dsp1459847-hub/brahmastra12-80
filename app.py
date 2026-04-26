import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter

st.set_page_config(page_title="MAYA AI - The Complete Masterpiece", layout="wide")

st.title("MAYA AI 🏆: The Complete Masterpiece Engine")
st.markdown("Isme **Histry Match**, **Number Votes**, **Jackpot Trap**, **Local/Global Streaks** aur naya **5D Binary Pattern (1/0)** sab kuch ek saath shamil hai!")

# --- 1. Sidebar ---
st.sidebar.header("📁 Data Settings")
uploaded_file = st.sidebar.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'])
selected_end_date = st.sidebar.date_input("Calculation Date (Pichli Tarikh)")
max_limit = st.sidebar.slider("Elimination Limit", 2, 5, 4)

shift_order = ["DB", "SG", "FD", "GD", "ZA", "GL", "DS"]

if uploaded_file is not None:
    try:
        # Data Loading
        if uploaded_file.name.endswith('.csv'): df = pd.read_csv(uploaded_file)
        else: df = pd.read_excel(uploaded_file)
        
        df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
        df = df.sort_values(by='DATE').reset_index(drop=True)
        for col in shift_order:
            if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce')

        filtered_df = df[df['DATE'].dt.date <= selected_end_date].copy()
        if len(filtered_df) == 0: st.stop()
        
        target_date_next = filtered_df['DATE'].iloc[-1] + timedelta(days=1)
        st.info(f"📅 **Selected Date:** {selected_end_date.strftime('%d %B %Y')} | 🎯 **Next Prediction:** {target_date_next.strftime('%d %B %Y')}")

        # --- 2. CORE FUNCTIONS ---
        def get_sub_parts(past_list, limit):
            past_list = [int(x) for x in past_list if pd.notna(x)]
            scores = {n: 0 for n in range(100)}
            elim = set()
            for days in range(1, len(past_list) + 1):
                sheet = past_list[-days:]
                counts = Counter(sheet)
                if len(counts) == len(sheet) and len(sheet) > 1: elim.update(sheet)
                for num, freq in counts.items():
                    if freq >= limit: elim.add(num)
                    scores[num] += freq
            ranked = sorted(range(100), key=lambda x: scores[x], reverse=True)
            return {
                "H1": ranked[0:11], "H2": ranked[11:22], "H3": ranked[22:33],
                "M1": ranked[33:44], "M2": ranked[44:55], "M3": ranked[55:66],
                "L1": ranked[66:77], "L2": ranked[77:88], "L3": ranked[88:100]
            }, list(elim)

        def get_winner_parts(history_list, tf):
            if len(history_list) < tf: return ["H1", "M1", "L1"]
            hit_history = {f"{t}{i}": 0 for t in ['H','M','L'] for i in [1,2,3]}
            test_len = min(15, len(history_list)-tf)
            for j in range(len(history_list)-test_len, len(history_list)):
                aj = history_list[j]
                pj = history_list[j-tf:j]
                sp, _ = get_sub_parts(pj, max_limit)
                for part, nums in sp.items():
                    if aj in nums: hit_history[part] += 1
            return [max(['H1','H2','H3'], key=lambda k: hit_history[k]),
                    max(['M1','M2','M3'], key=lambda k: hit_history[k]),
                    max(['L1','L2','L3'], key=lambda k: hit_history[k])]

        # Fast prediction for Binary 1/0 generation
        def get_fast_prediction(history_list):
            if len(history_list) < 15: return []
            sp, _ = get_sub_parts(history_list[-15:], max_limit)
            bh, bm, bl = get_winner_parts(history_list, 15)
            return sp[bh] + sp[bm] + sp[bl]

        # --- 3. BINARY HISTORY GENERATOR (For 5D Logic) ---
        binary_matrix = {}
        with st.spinner("⏳ Building 1/0 Binary History Matrix..."):
            for shift in shift_order:
                if shift in filtered_df.columns:
                    hist_full = filtered_df[shift].dropna().astype(int).tolist()
                    if len(hist_full) < 20: 
                        binary_matrix[shift] = []
                        continue
                    b_arr = []
                    limit_days = min(40, len(hist_full) - 15)
                    for b_day in range(limit_days, 0, -1):
                        h_test = hist_full[:-b_day]
                        actual_res = hist_full[-b_day]
                        preds = get_fast_prediction(h_test)
                        b_arr.append(1 if actual_res in preds else 0)
                    binary_matrix[shift] = b_arr

        # UI Formatter
        def render_ank(nums, jackpots, votes, highlight_num=None):
            nums.sort()
            html = "<div style='display: flex; flex-wrap: wrap; gap: 5px;'>"
            for n in nums:
                v = votes.get(n, 0)
                bg = "#2e2e2e"; border = "1px solid #444"
                if n == highlight_num: bg = "#28a745"; border = "2px solid white"
                elif n in jackpots: bg = "#FF4B4B"
                html += f"<div style='background:{bg}; padding:5px; border-radius:5px; text-align:center; min-width:38px; border:{border};'>" \
                        f"<span style='font-size:16px; font-weight:bold; color:white;'>{n:02d}</span><br>" \
                        f"<span style='font-size:9px; color:#aaa;'>{v}v</span></div>"
            html += "</div>"
            return html

        # --- 4. ALL SHIFT PROCESSING ---
        timeframes = [3, 5, 7, 10, 14, 15, 20, 25, 30]
        
        for shift_name in shift_order:
            if shift_name not in df.columns: continue
            target_history = filtered_df[shift_name].dropna().astype(int).tolist()
            if len(target_history) < 20: continue
            
            st.markdown(f"---")
            st.subheader(f"🧩 Shift: {shift_name}")
            
            # --- A. HISTRY MATCH (Pichla result check karna) ---
            actual_row = df[df['DATE'].dt.date == selected_end_date]
            actual_val = int(actual_row.iloc[0][shift_name]) if not actual_row.empty and pd.notna(actual_row.iloc[0][shift_name]) else None
            
            past_for_match = df[df['DATE'].dt.date < selected_end_date][shift_name].dropna().astype(int).tolist()
            match_preds = []
            if len(past_for_match) >= 15:
                for tf in timeframes:
                    if len(past_for_match) < tf: continue
                    bp = get_winner_parts(past_for_match, tf)
                    tsp, _ = get_sub_parts(past_for_match[-tf:], max_limit)
                    match_preds.extend(tsp[bp[0]] + tsp[bp[1]] + tsp[bp[2]])
            
            is_hit = (actual_val in match_preds) if actual_val is not None else False

            # --- B. NEXT DAY PREDICTIONS (9 Timeframes Voting) ---
            all_votes, jackpot_pool = [], []
            for tf in timeframes:
                if len(target_history) < tf: continue
                best_parts = get_winner_parts(target_history, tf)
                today_sp, today_el = get_sub_parts(target_history[-tf:], max_limit)
                preds = today_sp[best_parts[0]] + today_sp[best_parts[1]] + today_sp[best_parts[2]]
                all_votes.extend(preds)
                jackpot_pool.extend([n for n in preds if n in today_el])

            vote_counts = Counter(all_votes)
            final_35 = [x[0] for x in vote_counts.most_common(35)]
            p1, p2, p3 = final_35[0:11], final_35[11:23], final_35[23:35]
            f_jackpots = list(set([n for n in final_35 if n in jackpot_pool]))

            # --- C. STREAKS (Local & Global) ---
            local_streak = 0
            for i in range(1, 15):
                if len(target_history) < i+15: break
                if target_history[-i] not in final_35: local_streak += 1
                else: break
            
            global_streak = 0
            target_idx = shift_order.index(shift_name)
            prior_shifts = shift_order[:target_idx]
            latest_row = filtered_df.iloc[-1]
            for ps in reversed(prior_shifts):
                if ps in filtered_df.columns and pd.notna(latest_row[ps]):
                    ps_val = int(latest_row[ps])
                    ps_hist = filtered_df[ps].dropna().astype(int).tolist()[:-1]
                    if len(ps_hist) > 30:
                        ps_best = get_winner_parts(ps_hist, 15); ps_sp, _ = get_sub_parts(ps_hist[-15:], max_limit)
                        if ps_val not in (ps_sp[ps_best[0]]+ps_sp[ps_best[1]]+ps_sp[ps_best[2]]): global_streak += 1
                        else: break

            # --- D. THE 5D BINARY PATTERN (1/0) LOGIC ---
            target_bin = binary_matrix.get(shift_name, [])
            status_5d = "Normal / Mixed Signals (1x)"
            color_5d = "#1E90FF"
            state_str = "Not enough history"
            
            if len(target_bin) >= 30:
                local_pattern = tuple(target_bin[-2:])
                global_pattern = 0
                if target_idx > 0:
                    prev_shift = shift_order[target_idx - 1]
                    prev_bin = binary_matrix.get(prev_shift, [])
                    if len(prev_bin) > 0: global_pattern = prev_bin[-1]
                
                current_state = (local_pattern[0], local_pattern[1], global_pattern)
                tf_votes_for_1 = 0
                tf_votes_for_0 = 0
                
                for tf in timeframes:
                    if len(target_bin) < tf + 5: continue
                    hist_1, hist_0 = 0, 0
                    for i in range(len(target_bin) - tf, len(target_bin) - 1):
                        h_loc = (target_bin[i-2], target_bin[i-1]) if i >= 2 else (0,0)
                        h_glob = 0
                        if target_idx > 0:
                            prev_bin_hist = binary_matrix.get(shift_order[target_idx - 1], [])
                            if i < len(prev_bin_hist): h_glob = prev_bin_hist[i]
                            
                        if (h_loc[0], h_loc[1], h_glob) == current_state:
                            if target_bin[i+1] == 1: hist_1 += 1
                            else: hist_0 += 1
                            
                    if hist_1 > hist_0: tf_votes_for_1 += 1
                    elif hist_0 > hist_1: tf_votes_for_0 += 1

                if tf_votes_for_1 > tf_votes_for_0 and tf_votes_for_1 >= 4:
                    status_5d = f"🔥 STRONG HIGH FRAME (Predicts 1) | Votes: {tf_votes_for_1} TFs matched"
                    color_5d = "#00FF7F"
                elif tf_votes_for_0 > tf_votes_for_1 and tf_votes_for_0 >= 4:
                    status_5d = f"⚠️ DANGER / LOW FRAME (Predicts 0) | Votes: {tf_votes_for_0} TFs matched"
                    color_5d = "#FF4B4B"

                state_str = f"Local 2 Days Pattern: {local_pattern} | Global Prior Shift: {global_pattern}"

            # --- E. DISPLAY UI ---
            c_res, c_stat = st.columns([1, 2])
            with c_res:
                if actual_val is not None:
                    m_color = "#28a745" if is_hit else "#555"
                    st.markdown(f"<div style='background:{m_color}; padding:10px; border-radius:8px; text-align:center; color:white;'>"
                                f"Histry Match: <b>{actual_val:02d}</b><br>{'HIT! ✅' if is_hit else 'MISS ❌'}</div>", unsafe_allow_html=True)
                else:
                    st.write("Histry Match unavailable.")
            with c_stat:
                st.markdown(f"<div style='border:2px solid {color_5d}; padding:8px; border-radius:8px; background:{color_5d}15;'>"
                            f"<b style='color:{color_5d}; font-size:18px;'>{status_5d}</b><br>"
                            f"<small><b>State:</b> {state_str} | <b>Streaks:</b> Local: {local_streak}, Global: {global_streak}</small></div>", unsafe_allow_html=True)

            st.write(f"**Next Day ({target_date_next.strftime('%d %b')}) Predictions:**")
            col1, col2, col3 = st.columns(3)
            with col1: st.markdown("**🥇 PART 1**"); st.markdown(render_ank(p1, f_jackpots, vote_counts), unsafe_allow_html=True)
            with col2: st.markdown("**🥈 PART 2**"); st.markdown(render_ank(p2, f_jackpots, vote_counts), unsafe_allow_html=True)
            with col3: st.markdown("**🥉 PART 3**"); st.markdown(render_ank(p3, f_jackpots, vote_counts), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error: {e}")
            
