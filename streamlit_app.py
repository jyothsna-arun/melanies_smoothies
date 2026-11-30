
# Import Python packages
import streamlit as st
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col
from cryptography.hazmat.primitives import serialization


# ----------------------------------
# 1. Connect to Snowflake
# ----------------------------------

# Read private key from Streamlit Secrets
private_key = serialization.load_pem_private_key(
    st.secrets["snowflake"]["private_key"].encode("utf-8"),
    password=None
)

# Convert PEM private key into DER format
private_key_der = private_key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

# Snowflake connection parameters
connection_parameters = {
    "account": st.secrets["snowflake"]["account"],
    "user": st.secrets["snowflake"]["user"],
    "private_key": private_key_der,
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

my_dataframe = session.table(
    "smoothies.public.fruit_options"
).select(col("FRUIT_NAME"))

# Display available fruits
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe,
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
                INSERT INTO smoothies.public.orders
                    (ingredients, name_on_order)
                VALUES (?, ?)
                """,
                params=[ingredients_string.strip(), name_on_order.strip()]
            ).collect()

            st.success(
                "Your Smoothie is ordered!",
                icon="✅"
            )
