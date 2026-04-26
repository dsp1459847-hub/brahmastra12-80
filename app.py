import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter

st.set_page_config(page_title="MAYA AI - 5D Relation Pattern", layout="wide")

st.title("MAYA AI 🏆: 5D Cross-Relation & Timeframe Engine")
st.markdown("Yeh system **Pichli Shift (Horizontal)** aur **Pichle Din (Vertical)** ke 1 aur 0 ka joint pattern banata hai. Fir us pattern ko 9 Timeframes mein test karke **Strong Hit** ya **Danger** batata hai!")

# --- 1. Sidebar ---
st.sidebar.header("📁 Data Settings")
uploaded_file = st.sidebar.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'])
selected_end_date = st.sidebar.date_input("Calculation Date")
max_limit = st.sidebar.slider("Elimination Limit", 2, 5, 4)

shift_order = ["DB", "SG", "FD", "GD", "ZA", "GL", "DS"]

if uploaded_file is not None:
    try:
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

        # --- 2. FAST CORE LOGIC (For generating 1s and 0s) ---
        def get_fast_prediction(history_list):
            if len(history_list) < 15: return []
            scores = {n: 0 for n in range(100)}
            for days in range(1, 16):
                sheet = history_list[-days:]
                counts = Counter(sheet)
                for num, freq in counts.items(): scores[num] += freq
            ranked = sorted(range(100), key=lambda x: scores[x], reverse=True)
            high, med, low = ranked[0:33], ranked[33:66], ranked[66:100]
            sp = {
                "H1": high[0:11], "H2": high[11:22], "H3": high[22:33],
                "M1": med[0:11], "M2": med[11:22], "M3": med[22:33],
                "L1": low[0:11], "L2": low[11:22], "L3": low[22:34]
            }
            
            hit_history = {k: 0 for k in sp.keys()}
            for j in range(len(history_list)-15, len(history_list)):
                aj = history_list[j]
                for part, nums in sp.items():
                    if aj in nums: hit_history[part] += 1
            
            bh = max(['H1','H2','H3'], key=lambda k: hit_history[k])
            bm = max(['M1','M2','M3'], key=lambda k: hit_history[k])
            bl = max(['L1','L2','L3'], key=lambda k: hit_history[k])
            return sp[bh] + sp[bm] + sp[bl]

        # Generate Binary History for a specific shift
        def get_binary_history(shift_name, limit_days=40):
            history = filtered_df[shift_name].dropna().astype(int).tolist()
            if len(history) < 20: return []
            binary_arr = []
            test_range = min(limit_days, len(history) - 15)
            for b_day in range(test_range, 0, -1):
                hist_for_test = history[:-b_day]
                actual_result = history[-b_day]
                preds = get_fast_prediction(hist_for_test)
                binary_arr.append(1 if actual_result in preds else 0)
            return binary_arr

        # Format numbers UI
        def render_ank(nums, votes):
            nums.sort()
            html = "<div style='display: flex; flex-wrap: wrap; gap: 5px;'>"
            for n in nums:
                v = votes.get(n, 0)
                html += f"<div style='background:#2e2e2e; padding:5px; border-radius:5px; text-align:center; min-width:38px; border:1px solid #444;'>" \
                        f"<span style='font-size:16px; font-weight:bold; color:white;'>{n:02d}</span><br>" \
                        f"<span style='font-size:9px; color:#aaa;'>{v}v</span></div>"
            html += "</div>"
            return html

        # --- 3. CROSS-RELATION & ALL SHIFT PROCESSING ---
        timeframes = [3, 5, 7, 10, 14, 15, 20, 25, 30]
        
        # Pre-calculate binary histories for all shifts to build the matrix
        binary_matrix = {}
        for shift in shift_order:
            if shift in filtered_df.columns:
                binary_matrix[shift] = get_binary_history(shift, 45)

        for shift_name in shift_order:
            if shift_name not in filtered_df.columns: continue
            target_bin = binary_matrix.get(shift_name, [])
            if len(target_bin) < 30: continue
            
            st.markdown(f"---")
            st.subheader(f"🧩 Shift: {shift_name}")

            with st.spinner(f"Pattern matching in progress..."):
                # A. Build the Cross-Pattern State (Local + Global)
                # Local: Target shift's last 2 days (e.g., [0, 1])
                local_pattern = tuple(target_bin[-2:]) if len(target_bin) >= 2 else (0,0)
                
                # Global: Immediately preceding shift's today value (e.g., [1])
                target_idx = shift_order.index(shift_name)
                global_pattern = 0
                if target_idx > 0:
                    prev_shift = shift_order[target_idx - 1]
                    prev_bin = binary_matrix.get(prev_shift, [])
                    if len(prev_bin) > 0: global_pattern = prev_bin[-1]
                
                current_state = (local_pattern[0], local_pattern[1], global_pattern)

                # B. Test this exact state across 9 Timeframes
                tf_votes_for_1 = 0
                tf_votes_for_0 = 0
                
                # We scan historical data for this 'current_state'
                # To align indices, we assume last element is index -1
                for tf in timeframes:
                    if len(target_bin) < tf + 5: continue
                    hist_1 = 0
                    hist_0 = 0
                    
                    # Look back up to 'tf' days
                    for i in range(len(target_bin) - tf, len(target_bin) - 1):
                        hist_local = (target_bin[i-2], target_bin[i-1]) if i >= 2 else (0,0)
                        
                        hist_global = 0
                        if target_idx > 0:
                            prev_shift = shift_order[target_idx - 1]
                            prev_bin_hist = binary_matrix.get(prev_shift, [])
                            if i < len(prev_bin_hist): hist_global = prev_bin_hist[i]
                            
                        test_state = (hist_local[0], hist_local[1], hist_global)
                        
                        if test_state == current_state:
                            if target_bin[i+1] == 1: hist_1 += 1
                            else: hist_0 += 1
                    
                    # Vote from this timeframe
                    if hist_1 > hist_0: tf_votes_for_1 += 1
                    elif hist_0 > hist_1: tf_votes_for_0 += 1

                # C. Final Multiplier Status Logic
                status = "NORMAL / UNCERTAIN (Invest 1x)"
                color = "#1E90FF"
                
                if tf_votes_for_1 > tf_votes_for_0 and tf_votes_for_1 >= 4:
                    status = f"🔥 STRONG HIGH FRAME (Predicts 1) - {tf_votes_for_1} Timeframes Matched!"
                    color = "#00FF7F"
                elif tf_votes_for_0 > tf_votes_for_1 and tf_votes_for_0 >= 4:
                    status = f"⚠️ DANGER / LOW FRAME (Predicts 0) - {tf_votes_for_0} Timeframes Warned!"
                    color = "#FF4B4B"

                state_str = f"Local 2 Days: {local_pattern} | Global Prior Shift: {global_pattern}"

            # D. Generate Next Day Predictions (Standard Voting for Numbers)
            target_history = filtered_df[shift_name].dropna().astype(int).tolist()
            all_votes = []
            for tf in timeframes:
                if len(target_history) < tf: continue
                preds = get_fast_prediction(target_history[-tf:])
                all_votes.extend(preds)

            vote_counts = Counter(all_votes)
            final_35 = [x[0] for x in vote_counts.most_common(35)]
            p1, p2, p3 = final_35[0:11], final_35[11:23], final_35[23:35]

            # E. DISPLAY UI
            st.markdown(f"<div style='border:2px solid {color}; padding:10px; border-radius:8px; background:{color}15;'>"
                        f"<b style='color:{color}; font-size:20px;'>{status}</b><br>"
                        f"<b>Current Cross-Pattern State:</b> {state_str}</div>", unsafe_allow_html=True)

            st.write(f"**Target Numbers:**")
            col1, col2, col3 = st.columns(3)
            with col1: st.markdown("**🥇 PART 1**"); st.markdown(render_ank(p1, vote_counts), unsafe_allow_html=True)
            with col2: st.markdown("**🥈 PART 2**"); st.markdown(render_ank(p2, vote_counts), unsafe_allow_html=True)
            with col3: st.markdown("**🥉 PART 3**"); st.markdown(render_ank(p3, vote_counts), unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error: {e}")
          
