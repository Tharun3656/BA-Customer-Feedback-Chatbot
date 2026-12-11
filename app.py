
import streamlit as st
import pandas as pd
import os
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Customer Feedback Chatbot",
    page_icon="🛍️"
)

# Connect to Google Sheets
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

credentials = Credentials.from_service_account_info(
    dict(st.secrets["gcp_service_account"]),
    scopes=SCOPES
)


client = gspread.authorize(credentials)

spreadsheet = client.open("BA Customer Feedback Data")
worksheet = spreadsheet.worksheet("Customer Responses")

st.title("🛍️ Customer Feedback Chatbot")
st.write(
    "Welcome! Help us understand your online shopping "
    "experience by answering these questions."
)

st.info("Your responses are anonymous and will be used for an academic Business Analytics project.")

with st.form("customer_survey"):

    st.subheader("Let's get to know your shopping habits")

    age = st.selectbox(
        "1. What is your age group?",
        ["18-25", "26-35", "36-45", "46 and above"]
    )

    platform = st.selectbox(
        "2. Which online shopping platform do you use most?",
        ["Amazon", "Flipkart", "Myntra", "Meesho", "Others"]
    )

    frequency = st.selectbox(
        "3. How frequently do you shop online?",
        ["Weekly", "Monthly", "Occasionally", "Rarely"]
    )

    quality = st.slider(
        "4. How satisfied are you with product quality?",
        1, 5, 3
    )

    delivery = st.slider(
        "5. How satisfied are you with delivery speed?",
        1, 5, 3
    )

    pricing = st.slider(
        "6. How satisfied are you with product pricing?",
        1, 5, 3
    )

    issues = st.radio(
        "7. Have you experienced delivery issues?",
        ["Yes", "No"]
    )

    factor = st.selectbox(
        "8. What influences your purchasing decisions the most?",
        ["Price", "Product Quality", "Discounts",
         "Brand Reputation", "Customer Reviews"]
    )

    recommend = st.radio(
        "9. Would you recommend your preferred platform to others?",
        ["Yes", "No", "Maybe"]
    )

    improvement = st.text_area(
        "10. What improvements would you suggest?"
    )

    submitted = st.form_submit_button("Submit Response")

if submitted:

    if not improvement.strip():
        st.warning("Please enter your improvement suggestion.")
    else:
        file_name = "customer_responses.xlsx"

        response = {
            "Respondent ID": "",
            "Date and Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Age Group": age,
            "Platform": platform,
            "Shopping Frequency": frequency,
            "Product Quality Rating": quality,
            "Delivery Speed Rating": delivery,
            "Pricing Satisfaction": pricing,
            "Delivery Issues": issues,
            "Purchase Factor": factor,
            "Recommendation": recommend,
            "Improvement Suggestion": improvement
        }

        if os.path.exists(file_name):
            df = pd.read_excel(file_name)
        else:
            df = pd.DataFrame()

        response["Respondent ID"] = f"R{len(df) + 1:03d}"
        worksheet.append_row(list(response.values()))

        df = pd.concat(
            [df, pd.DataFrame([response])],
            ignore_index=True
        )

        df.to_excel(file_name, index=False)

        st.success("Thank you! Your response has been recorded.")

        st.write(f"Response ID: {response['Respondent ID']}")
        st.write(f"Total responses collected: {len(df)}")
# ==============================
# ADMIN DASHBOARD
# ==============================

st.divider()

st.title("📊 Admin Dashboard")
st.write("Customer Feedback Analytics")

# Fetch data from Google Sheets
dashboard_df = pd.DataFrame(worksheet.get_all_records())

dashboard_df = dashboard_df[
    dashboard_df["Respondent ID"].astype(str).str.strip() != ""
]
if not dashboard_df.empty:

    # Key Performance Indicators
    total = len(dashboard_df)
    avg_quality = pd.to_numeric(dashboard_df["Product Quality Rating"], errors="coerce").mean()
    avg_delivery = pd.to_numeric(dashboard_df["Delivery Speed Rating"], errors="coerce").mean()
    avg_pricing = pd.to_numeric(dashboard_df["Pricing Satisfaction"], errors="coerce").mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Responses", total)
    col2.metric("Avg Quality", round(avg_quality, 2))
    col3.metric("Avg Delivery", round(avg_delivery, 2))
    col4.metric("Avg Pricing", round(avg_pricing, 2))

    st.divider()
    st.divider()

    # Platform Analysis
    st.subheader("🛒 Platform-wise Responses")
    st.bar_chart(dashboard_df["Platform"].value_counts())

    # Customer Satisfaction
    st.subheader("⭐ Customer Satisfaction")

    ratings = dashboard_df[
        [
            "Product Quality Rating",
            "Delivery Speed Rating",
            "Pricing Satisfaction"
        ]
    ].apply(pd.to_numeric, errors="coerce").mean()

    st.bar_chart(ratings)

    # Delivery Issues
    st.subheader("🚚 Delivery Issues")

    st.bar_chart(dashboard_df["Delivery Issues"].value_counts())

    # Purchase Factors
    st.subheader("🛍️ Purchase Behaviour")

    st.bar_chart(dashboard_df["Purchase Factor"].value_counts())

    # Recommendation Analysis
    st.subheader("👍 Customer Recommendations")

    st.bar_chart(dashboard_df["Recommendation"].value_counts())

    # Raw Data
    st.subheader("📋 Customer Feedback Records")
    st.dataframe(dashboard_df, use_container_width=True)

else:
    st.info("No customer responses available yet.")