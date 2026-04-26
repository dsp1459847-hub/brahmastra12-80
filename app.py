import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter

st.set_page_config(page_title="MAYA AI - Ultimate Dynamic Pattern Engine", layout="wide")

st.title("MAYA AI 🏆: Dynamic Tier-Pattern Master Engine")
st.markdown("Yeh engine **2, 3, 5, 7 aur 10 din** ke patterns test karta hai, aur batata hai ki aaj sabse strong pattern **Part 1, Part 2 ya Part 3** mein se kis par ishara kar raha hai. Saath hi Histry Match aur Votes bhi shamil hain!")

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

        # Fast consensus generator for building Tier History
        def get_fast_consensus(hist_list):
            if len(hist_list) < 15: return [], [], []
            tfs = [5, 15, 30] # Fast TFs for historical checking
            all_v = []
            for tf in tfs:
                if len(hist_list) >= tf:
                    bp = get_winner_parts(hist_list, tf)
                    sp, _ = get_sub_parts(hist_list[-tf:], max_limit)
                    all_v.extend(sp[bp[0]] + sp[bp[1]] + sp[bp[2]])
            vc = Counter(all_v)
            top35 = [x[0] for x in vc.most_common(35)]
            return top35[0:11], top35[11:23], top35[23:35] # P1, P2, P3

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

        # --- 4. ALL SHIFT PROCESSING WITH DYNAMIC PATTERNS ---
        full_timeframes = [3, 5, 7, 10, 14, 15, 20, 25, 30]
        
        for shift_name in shift_order:
            if shift_name not in df.columns: continue
            target_history = filtered_df[shift_name].dropna().astype(int).tolist()
            if len(target_history) < 25: continue
            
            st.markdown(f"---")
            st.subheader(f"🧩 Shift: {shift_name}")
            
            # --- A. HISTRY MATCH (Pichla result check karna) ---
            actual_row = df[df['DATE'].dt.date == selected_end_date]
            actual_val = int(actual_row.iloc[0][shift_name]) if not actual_row.empty and pd.notna(actual_row.iloc[0][shift_name]) else None
            
            past_for_match = df[df['DATE'].dt.date < selected_end_date][shift_name].dropna().astype(int).tolist()
            match_preds = []
            if len(past_for_match) >= 15:
                for tf in full_timeframes:
                    if len(past_for_match) < tf: continue
                    bp = get_winner_parts(past_for_match, tf)
                    tsp, _ = get_sub_parts(past_for_match[-tf:], max_limit)
                    match_preds.extend(tsp[bp[0]] + tsp[bp[1]] + tsp[bp[2]])
            
            is_hit = (actual_val in match_preds) if actual_val is not None else False

            # --- B. BUILD TIER HISTORY (P1, P2, P3, 0) FOR DYNAMIC PATTERN ---
            with st.spinner("Analyzing Dynamic Tier Patterns..."):
                tier_hist = []
                days_to_check = min(60, len(target_history) - 15)
                for b_day in range(days_to_check, 0, -1):
                    h_test = target_history[:-b_day]
                    actual_res = target_history[-b_day]
                    p1_test, p2_test, p3_test = get_fast_consensus(h_test)
                    
                    if actual_res in p1_test: tier_hist.append('P1')
                    elif actual_res in p2_test: tier_hist.append('P2')
                    elif actual_res in p3_test: tier_hist.append('P3')
                    else: tier_hist.append('0') # 0 means Failed

                # --- C. FIND BEST PATTERN LENGTH (2, 3, 4, 5, 7, 10 days) ---
                best_prob = -1
                best_pred = '0'
                best_len = 0
                pattern_stats = ""
                
                pattern_lengths_to_test = [2, 3, 4, 5, 7, 10]
                
                for p_len in pattern_lengths_to_test:
                    if len(tier_hist) <= p_len: continue
                    cur_pattern = tier_hist[-p_len:] # Aaj ka current sequence
                    
                    matches = []
                    # Find this sequence in the past
                    for i in range(len(tier_hist) - p_len):
                        if tier_hist[i:i+p_len] == cur_pattern:
                            # What came NEXT?
                            if i + p_len < len(tier_hist):
                                matches.append(tier_hist[i+p_len])
                    
                    if matches:
                        counts = Counter(matches)
                        top_match, top_count = counts.most_common(1)[0]
                        prob = top_count / len(matches)
                        
                        # We want the highest probability pattern
                        if prob > best_prob:
                            best_prob = prob
                            best_pred = top_match
                            best_len = p_len
                            pattern_stats = f"{top_count}/{len(matches)} times ({int(prob*100)}%)"

                # Status UI Logic based on Dynamic Pattern
                status_color = "#1E90FF"
                status_text = f"Normal Pattern (Best length: {best_len} days)"
                
                if best_pred == 'P1':
                    status_text = f"🔥 STRONG ON PART 1 (Pattern Len: {best_len} days | Hit Rate: {pattern_stats})"
                    status_color = "#00FF7F"
                elif best_pred == 'P2':
                    status_text = f"⚡ STRONG ON PART 2 (Pattern Len: {best_len} days | Hit Rate: {pattern_stats})"
                    status_color = "#FFA500"
                elif best_pred == 'P3':
                    status_text = f"✨ TARGETING PART 3 (Pattern Len: {best_len} days | Hit Rate: {pattern_stats})"
                    status_color = "#9370DB"
                elif best_pred == '0':
                    status_text = f"⚠️ DANGER ZONE - Pattern says FAIL (Length: {best_len} days | Fail Rate: {pattern_stats})"
                    status_color = "#FF4B4B"
                    
                cur_pat_str = " ➔ ".join(tier_hist[-best_len:]) if best_len > 0 else "N/A"

            # --- D. NEXT DAY PREDICTIONS (Full 9 Timeframes Consensus) ---
            all_votes, jackpot_pool = [], []
            for tf in full_timeframes:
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
                st.markdown(f"<div style='border:2px solid {status_color}; padding:8px; border-radius:8px; background:{status_color}15;'>"
                            f"<b style='color:{status_color}; font-size:18px;'>{status_text}</b><br>"
                            f"<small><b>Current Sequence:</b> [ {cur_pat_str} ] ➔ <b>Predicts: {best_pred}</b></small></div>", unsafe_allow_html=True)

            st.write(f"**Next Day ({target_date_next.strftime('%d %b')}) Predictions:**")
            col1, col2, col3 = st.columns(3)
            
            # Highlight boxes dynamically based on AI's Tier prediction
            bg_p1 = "#2e2e2e" if best_pred != 'P1' else f"{status_color}30"
            bg_p2 = "#2e2e2e" if best_pred != 'P2' else f"{status_color}30"
            bg_p3 = "#2e2e2e" if best_pred != 'P3' else f"{status_color}30"

            with col1: 
                st.markdown(f"<div style='background:{bg_p1}; padding:5px; border-radius:5px;'><b>🥇 PART 1</b></div>", unsafe_allow_html=True)
                st.markdown(render_ank(p1, f_jackpots, vote_counts), unsafe_allow_html=True)
            with col2: 
                st.markdown(f"<div style='background:{bg_p2}; padding:5px; border-radius:5px;'><b>🥈 PART 2</b></div>", unsafe_allow_html=True)
                st.markdown(render_ank(p2, f_jackpots, vote_counts), unsafe_allow_html=True)
            with col3: 
                st.markdown(f"<div style='background:{bg_p3}; padding:5px; border-radius:5px;'><b>🥉 PART 3</b></div>", unsafe_allow_html=True)
                st.markdown(render_ank(p3, f_jackpots, vote_counts), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error: {e}")
                    
