
# Import Python packages
import streamlit as st
from snowflake.snowpark import Session


# ----------------------------------
# 1. Connect to Snowflake
# ----------------------------------

connection_parameters = {
    "account": st.secrets["snowflake"]["account"],
    "user": st.secrets["snowflake"]["user"],
    "password": st.secrets["snowflake"]["password"],
    "role": st.secrets["snowflake"]["role"],
    "warehouse": st.secrets["snowflake"]["warehouse"],
    "database": st.secrets["snowflake"]["database"],
    "schema": st.secrets["snowflake"]["schema"]
}

# Create Snowflake session
session = Session.builder.configs(connection_parameters).create()


# ----------------------------------
# 2. Display App Title
# ----------------------------------

st.title("🥤 Customize Your Smoothie :cup_with_straw:")

st.write(
    "Choose the fruits you want in your custom Smoothie!"
)


# ----------------------------------
# 3. Get Customer Name
# ----------------------------------

name_on_order = st.text_input("Name on Smoothie:")

st.write(
    "The name of the Smoothie will be:",
    name_on_order
)


# ----------------------------------
# 4. Retrieve Fruit Options
# ----------------------------------

fruit_rows = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select("FRUIT_NAME").collect()

# Convert Snowpark rows into a Python list
fruit_options = [row["FRUIT_NAME"] for row in fruit_rows]

# Display available fruits
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)


# ----------------------------------
# 5. Submit Smoothie Order
# ----------------------------------

if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + " "

    time_to_insert = st.button("Submit Order")

    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter your name before submitting.")

        else:
            # Insert order into Snowflake
            session.sql(
                """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                    (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
                """,
                params=[
                    ingredients_string.strip(),
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered!",
                icon="✅"
            )
