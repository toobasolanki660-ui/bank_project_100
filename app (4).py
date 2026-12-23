@st.cache_data
def load_and_clean_data(uploaded_file):
    # Sirf CSV read karein — koi st.sidebar ya st.write yahan NAHI hona chahiye
    df = pd.read_csv(uploaded_file)
    return df

# --- Main App ---
if uploaded_file is not None:
    df = load_and_clean_data(uploaded_file)

    # Ab yahan BAHAR saare widgets aur cleaning code rakhein:
    st.sidebar.header("🧹 Data Cleaning Controls")
    clean_dups = st.sidebar.checkbox("1. Duplicate Rows Remove karein", value=True)
    clean_missing = st.sidebar.checkbox("2. Missing Values Fill karein", value=True)
    clean_spaces = st.sidebar.checkbox("3. Extra Spaces & Text Format Fix karein", value=True)

    # ... baaqi saara cleaning logic, report, aur uske neeche charts ...
