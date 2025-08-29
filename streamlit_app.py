import streamlit as st
import pandas as pd

session = st.connection("snowflake").session()

st.title("Product Inventory")

menu = ["View Products", "Add Product", "Update Product", "Delete Product"]
choice = st.sidebar.radio("Menu", menu)

# ---------------------------
# READ (View)
# ---------------------------
if choice == "View Products":
    st.subheader("All Products")
    df = session.sql("SELECT * FROM PRODUCTS ORDER BY PRODUCT_ID").to_pandas()
    df.index = range(1, len(df) + 1)
    df.index.name = "S.No"
    st.dataframe(df, use_container_width=True)

# ---------------------------
# CREATE (Insert)
# ---------------------------
elif choice == "Add Product":
    st.subheader("Add a New Product")

    name = st.text_input("Product Name")
    categories = ["Accessories", "Electronics", "Furniture", "Stationery", "Clothing"]
    category = st.selectbox("Category", categories)
    desc = st.text_area("Description")
    price_input = st.text_input("Price")
    price = float(price_input) if price_input.strip() != "" else None
    stock = st.number_input("Stock Quantity", min_value=0, step=1)
    if st.button("Add Product"):
        if price is None:
            st.warning("⚠️ Please enter a valid price")
        else:
            session.sql(f"""
                INSERT INTO PRODUCTS (PRODUCT_NAME, CATEGORY, DESCRIPTION, PRICE, STOCK_QUANTITY)
                VALUES ('{name}', '{category}', '{desc}', {price}, {stock})
            """).collect()
            st.success(f"✅ Added product: {name}")


# ---------------------------
# UPDATE
# ---------------------------
elif choice == "Update Product":
    st.subheader("Update a Product")

    products_df = session.sql("SELECT PRODUCT_ID, PRODUCT_NAME FROM PRODUCTS ORDER BY PRODUCT_ID").to_pandas()
    product_map = dict(zip(products_df["PRODUCT_NAME"], products_df["PRODUCT_ID"]))
    selected_name = st.selectbox("Choose Product", list(product_map.keys()))
    product_id = product_map[selected_name]

    product = session.sql(f"SELECT * FROM PRODUCTS WHERE PRODUCT_ID={product_id}").to_pandas().iloc[0]

    name = st.text_input("Product Name", product["PRODUCT_NAME"])
    categories = ["Accessories", "Electronics", "Furniture", "Stationery", "Clothing"]
    category = st.selectbox("Category", categories, index=categories.index(product["CATEGORY"]) if product["CATEGORY"] in categories else 0)

    desc = st.text_area("Description", product["DESCRIPTION"])
    price_input = st.text_input("Price", str(product["PRICE"]))
    price = float(price_input) if price_input.strip() != "" else 0.0

    stock = st.number_input("Stock Quantity", min_value=0, step=1, value=int(product["STOCK_QUANTITY"]))

    if st.button("Update Product"):
        session.sql(f"""
            UPDATE PRODUCTS
            SET PRODUCT_NAME='{name}', CATEGORY='{category}', DESCRIPTION='{desc}',
                PRICE={price}, STOCK_QUANTITY={stock}
            WHERE PRODUCT_ID={product_id}
        """).collect()
        st.success(f"✅ Updated {selected_name}")


# ---------------------------
# DELETE
# ---------------------------
elif choice == "Delete Product":
    st.subheader("Delete a Product")

    products_df = session.sql("SELECT PRODUCT_ID, PRODUCT_NAME FROM PRODUCTS ORDER BY PRODUCT_ID").to_pandas()
    product_map = dict(zip(products_df["PRODUCT_NAME"], products_df["PRODUCT_ID"]))
    selected_name = st.selectbox("Choose Product to Delete", list(product_map.keys()))
    product_id = product_map[selected_name]

    if st.button("Delete Product"):
        session.sql(f"DELETE FROM PRODUCTS WHERE PRODUCT_ID={product_id}").collect()
        st.success(f"🗑️ Deleted {selected_name}")
