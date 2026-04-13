import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Medicine System", layout="wide")

st.title("💊 Medication Inventory System")

menu = st.sidebar.selectbox("Menu", ["Dashboard", "Add Medicine", "Inventory"])

# ================= DASHBOARD =================
if menu == "Dashboard":
    st.header("📊 Inventory Dashboard")

    data = requests.get(f"{API}/medicines").json()
    df = pd.DataFrame(data)

    if not df.empty:

        # -------- SUMMARY --------
        st.subheader("📌 Quick Summary")
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Medicines", len(df))
        col2.metric("Expired", (df["status"] == "Expired").sum())
        col3.metric("Low Stock", (df["status"] == "Low Stock").sum())
        col4.metric("Out of Stock", (df["status"] == "Out of Stock").sum())

        # -------- STATUS BAR --------
        st.markdown("### 📊 Medicine Status Overview")
        status_counts = df["status"].value_counts()
        st.bar_chart(status_counts)

        # -------- PIE CHART --------
        st.markdown("### 🥧 Status Distribution")

        fig, ax = plt.subplots(figsize=(4, 4))
        ax.pie(
            status_counts,
            labels=status_counts.index,
            autopct="%1.1f%%",
            textprops={'fontsize': 8}
        )
        ax.set_title("Medicine Status", fontsize=10)

        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.pyplot(fig)

        # -------- CATEGORY --------
        st.markdown("### 🧪 Category Distribution")
        st.bar_chart(df["category"].value_counts())

        # -------- ALERTS --------
        st.markdown("### 🚨 Alerts System")

        expired = df[df["status"] == "Expired"]
        near_expiry = df[df["status"] == "Near Expiry"]
        out_stock = df[df["status"] == "Out of Stock"]

        if not expired.empty:
            st.error(f"{len(expired)} Expired Medicines")
            st.dataframe(expired[["id", "name", "expiry_date"]])

        if not near_expiry.empty:
            st.warning(f"{len(near_expiry)} Near Expiry Medicines")
            st.dataframe(near_expiry[["id", "name", "expiry_date"]])

        if not out_stock.empty:
            st.error(f"{len(out_stock)} Out of Stock Medicines")
            st.dataframe(out_stock[["id", "name", "quantity"]])

        # -------- FILTER --------
        st.markdown("### 🔍 Explore Medicines")

        selected_status = st.selectbox(
            "Filter by Status",
            ["All"] + list(df["status"].unique())
        )

        if selected_status != "All":
            st.dataframe(df[df["status"] == selected_status])
        else:
            st.dataframe(df)

        # -------- TOTAL VALUE --------
        total_value = (df["quantity"] * df["price"]).sum()
        st.markdown("### 💰 Total Inventory Value")
        st.metric("Total Value", f"₹ {total_value}")


# ================= ADD MEDICINE =================
elif menu == "Add Medicine":
    st.header("➕ Add Medicine")

    name = st.text_input("Medicine Name")
    category = st.selectbox("Category", ["Tablet", "Capsule", "Syrup", "Injection", "Cream"])
    supplier = st.text_input("Supplier Name")
    quantity = st.number_input("Quantity", min_value=0)
    price = st.number_input("Price", min_value=0.0)
    expiry = st.date_input("Expiry Date")
    reorder = st.number_input("Reorder Level", min_value=0)

    if st.button("Add Medicine"):
        if name == "" or supplier == "":
            st.error("Please fill all required fields")
        else:
            data = {
                "name": name,
                "category": category,
                "supplier": supplier,
                "quantity": quantity,
                "price": price,
                "expiry_date": str(expiry),
                "reorder_level": reorder
            }

            requests.post(f"{API}/add", json=data)
            st.success("Medicine Added Successfully")
            st.rerun()


# ================= INVENTORY =================
elif menu == "Inventory":
    st.header("📦 Inventory")

    data = requests.get(f"{API}/medicines").json()
    df = pd.DataFrame(data)

    if not df.empty:

        # -------- FILTER --------
        status_filter = st.selectbox(
            "Filter by Status",
            ["All"] + list(df["status"].unique())
        )

        if status_filter != "All":
            df = df[df["status"] == status_filter]

        # 🔍 -------- SEARCH FEATURE (ADDED HERE) --------
        st.markdown("### 🔍 Search Medicine")

        search_query = st.text_input("Enter medicine name")

        if search_query:
            search_results = df[df["name"].str.contains(search_query, case=False)]

            if not search_results.empty:
                st.success(f"Found {len(search_results)} result(s)")
                st.dataframe(search_results)

                for _, row in search_results.iterrows():
                    if row["quantity"] > 0:
                        st.success(f"{row['name']} Available (Qty: {row['quantity']})")
                    else:
                        st.error(f"{row['name']} Out of Stock ❌")
            else:
                st.error("No medicine found ❌")

        # -------- MAIN TABLE --------
        st.dataframe(df)

        # -------- UPDATE STOCK --------
        st.markdown("### 🔄 Update Stock")

        update_id = st.number_input("Enter Medicine ID", min_value=0)
        new_quantity = st.number_input("New Quantity", min_value=0)

        if st.button("Update Stock"):
            all_data = requests.get(f"{API}/medicines").json()

            for med in all_data:
                if med["id"] == update_id:
                    updated_data = {
                        "name": med["name"],
                        "category": med["category"],
                        "supplier": med["supplier"],
                        "quantity": new_quantity,
                        "price": med["price"],
                        "expiry_date": med["expiry_date"],
                        "reorder_level": med["reorder_level"]
                    }

                    requests.put(f"{API}/update/{update_id}", json=updated_data)
                    st.success("Stock Updated Successfully")
                    st.rerun()
                    break

        # -------- DELETE --------
        st.markdown("### 🗑️ Delete Medicine")

        delete_id = st.number_input("Enter ID to Delete", min_value=0)

        if st.button("Delete Medicine"):
            requests.delete(f"{API}/delete/{delete_id}")
            st.success("Deleted Successfully")
            st.rerun()