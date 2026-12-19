import streamlit as st
import pandas as pd
from datetime import datetime, date
from database import init_db, add_donation, get_donations, get_donation, update_status, get_stats, get_recent_activity
from ai_engine import recommend_donations, food_safety_note

st.set_page_config(page_title="FoodBridge", page_icon="🥗", layout="wide")
init_db()

st.markdown("""
<style>
.main {background: #f7faf7;}
.block-container {padding-top: 1.6rem;}
.hero {padding: 1.5rem 1.8rem; border-radius: 18px; background: linear-gradient(110deg,#14532d,#16a34a); color:white; margin-bottom:1rem;}
.hero h1 {font-size:2.4rem; margin:0;}
.hero p {font-size:1.05rem; margin:.4rem 0 0 0;}
div[data-testid="stMetric"] {background:white; padding:14px; border-radius:12px; border:1px solid #e5eee5;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🥗 FoodBridge")
st.sidebar.caption("Share more. Waste less.")
page = st.sidebar.radio("Navigation", ["Dashboard", "Donate Food", "Find Food", "Manage Donations", "About"])

st.markdown('<div class="hero"><h1>🥗 FoodBridge</h1><p>AI-powered food sharing that connects surplus food with people who need it.</p></div>', unsafe_allow_html=True)

if page == "Dashboard":
    stats = get_stats()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Food listings", stats["total"])
    c2.metric("Available", stats["available"])
    c3.metric("Claimed", stats["claimed"])
    c4.metric("Food shared (kg)", f'{stats["kg"]:.1f}')
    st.subheader("Recent food listings")
    rows = get_donations()
    if rows:
        df = pd.DataFrame(rows)
        show_cols = ["food_name","quantity","unit","category","location","expiry_date","status"]
        st.dataframe(df[show_cols].rename(columns={
            "food_name":"Food","quantity":"Quantity","unit":"Unit","category":"Category",
            "location":"Pickup location","expiry_date":"Best-before date","status":"Status"
        }), use_container_width=True, hide_index=True)
    else:
        st.info("No donations yet. Add the first food listing from Donate Food.")
    st.subheader("How FoodBridge works")
    a,b,c = st.columns(3)
    a.markdown("**1. List surplus food**\n\nRestaurants, stores and households add safe, unused food.")
    b.markdown("**2. Get smart matches**\n\nThe recommendation engine ranks available food by category, freshness and quantity.")
    c.markdown("**3. Share responsibly**\n\nRecipients request a listing and arrange pickup with the donor.")

elif page == "Donate Food":
    st.subheader("Create a food donation")
    with st.form("donation_form", clear_on_submit=True):
        c1,c2 = st.columns(2)
        food_name = c1.text_input("Food name *", placeholder="e.g. Vegetable rice")
        category = c2.selectbox("Food category", ["Cooked Meals","Fruits","Vegetables","Bakery","Dairy","Packaged Food","Other"])
        quantity = c1.number_input("Quantity *", min_value=0.1, value=5.0, step=0.5)
        unit = c2.selectbox("Unit", ["kg","meals","packets","boxes","litres","pieces"])
        donor = c1.text_input("Donor / organization *")
        location = c2.text_input("Pickup location *", placeholder="Area, city")
        expiry = c1.date_input("Best-before / use-by date", min_value=date.today())
        contact = c2.text_input("Contact information *")
        notes = st.text_area("Additional notes", placeholder="Storage details, pickup window, allergens, etc.")
        submitted = st.form_submit_button("Publish donation", type="primary")
    if submitted:
        if not all([food_name.strip(), donor.strip(), location.strip(), contact.strip()]):
            st.error("Please complete all required fields.")
        elif expiry < date.today():
            st.error("The date cannot be in the past.")
        else:
            new_id = add_donation(food_name, category, quantity, unit, donor, location, expiry.isoformat(), contact, notes)
            st.success(f"Donation published successfully! Listing ID: FB-{new_id:04d}")
            st.info("Please ensure the food is safe, properly stored and accurately labelled before pickup.")

elif page == "Find Food":
    st.subheader("Find available food")
    c1,c2,c3 = st.columns([2,1,1])
    search = c1.text_input("Search food or location")
    category_filter = c2.selectbox("Category", ["All"] + ["Cooked Meals","Fruits","Vegetables","Bakery","Dairy","Packaged Food","Other"])
    recipient = c3.text_input("Your organization / name")
    available = [d for d in get_donations(status="Available")]
    if category_filter != "All":
        available = [d for d in available if d["category"] == category_filter]
    if search:
        q = search.lower()
        available = [d for d in available if q in d["food_name"].lower() or q in d["location"].lower()]
    ranked = recommend_donations(available)
    if ranked:
        st.caption("AI-assisted ranking prioritizes freshness and practical pickup quantities. Confirm details with the donor.")
        for item in ranked:
            with st.container(border=True):
                left,right = st.columns([3,1])
                left.markdown(f"### {item['food_name']}")
                left.write(f"**{item['quantity']} {item['unit']}** · {item['category']}")
                left.write(f"📍 {item['location']}  |  Best-before: {item['expiry_date']}")
                left.caption(f"Donated by {item['donor']} · Match score: {item['match_score']}/100")
                if item.get("notes"):
                    left.write(item["notes"])
                right.write(f"**{item['status']}**")
                if right.button("Request this food", key=f"claim_{item['id']}", disabled=not recipient.strip()):
                    update_status(item["id"], "Claimed", recipient.strip())
                    st.success("Request recorded. Contact the donor to coordinate pickup.")
                    st.rerun()
        if not recipient.strip():
            st.info("Enter your name or organization above to enable the request button.")
    else:
        st.info("No matching available listings. Try another category or search term.")

elif page == "Manage Donations":
    st.subheader("Donation management")
    rows = get_donations()
    if not rows:
        st.info("No donations have been added yet.")
    else:
        for item in rows:
            with st.expander(f"FB-{item['id']:04d} · {item['food_name']} · {item['status']}"):
                st.write(f"**Donor:** {item['donor']}  |  **Quantity:** {item['quantity']} {item['unit']}")
                st.write(f"**Location:** {item['location']}  |  **Contact:** {item['contact']}")
                if item.get("claimed_by"):
                    st.write(f"**Requested by:** {item['claimed_by']}")
                new_status = st.selectbox("Update status", ["Available","Claimed","Picked Up","Cancelled"],
                                          index=["Available","Claimed","Picked Up","Cancelled"].index(item["status"]),
                                          key=f"status_{item['id']}")
                if st.button("Save status", key=f"save_{item['id']}"):
                    update_status(item["id"], new_status)
                    st.success("Status updated.")
                    st.rerun()

elif page == "About":
    st.subheader("About the project")
    st.write("FoodBridge is a prototype platform for reducing edible food waste by making surplus food visible and easier to share.")
    st.markdown("""
**Technology stack**
- **Frontend:** Streamlit (Python UI framework)
- **Backend:** Python application logic
- **Database:** SQLite using SQL tables
- **AI component:** Explainable recommendation scoring based on freshness, quantity and listing availability

**Responsible food-sharing reminder**

FoodBridge does not certify food safety. Donors must follow local food-safety rules, disclose allergens and storage conditions, and recipients should verify food condition before accepting it.
""")
    st.subheader("Food safety checklist")
    for note in food_safety_note():
        st.markdown(f"- {note}")
    st.caption("Academic prototype — use verified food-safety procedures and local regulations for any real deployment.")
