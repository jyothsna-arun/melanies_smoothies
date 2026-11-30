
import streamlit as st
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

# Connect to Snowflake using Streamlit secrets
connection_parameters = {
    "account": st.secrets["snowflake"]["account"],
    "user": st.secrets["snowflake"]["user"],
    "password": st.secrets["snowflake"]["password"],
    "role": st.secrets["snowflake"]["role"],
    "warehouse": st.secrets["snowflake"]["warehouse"],
    "database": st.secrets["snowflake"]["database"],
    "schema": st.secrets["snowflake"]["schema"]
}

session = Session.builder.configs(connection_parameters).create()

# App title and description
st.title("🥤 Customize Your Smoothie :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smoothie!")

# Get customer name
name_on_order = st.text_input("Name on Smoothie:")
st.write("The name of the Smoothie will be:", name_on_order)

# Retrieve fruit options from Snowflake
my_dataframe = session.table(
    "smoothies.public.fruit_options"
).select(col("FRUIT_NAME"))

# Allow users to select up to 5 ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe,
    max_selections=5
)

# Submit smoothie order
if ingredients_list:
    ingredients_string = " ".join(ingredients_list)

    time_to_insert = st.button("Submit Order")

    if time_to_insert:
        if not name_on_order.strip():
            st.warning("Please enter your name before submitting.")
        else:
            session.sql(
                """
                INSERT INTO smoothies.public.orders
                    (ingredients, name_on_order)
                VALUES (?, ?)
                """,
                params=[ingredients_string, name_on_order]
            ).collect()

            st.success("Your Smoothie is ordered!", icon="✅")
