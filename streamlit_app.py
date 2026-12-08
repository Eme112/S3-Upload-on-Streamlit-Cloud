import os
import time
from collections import Counter
from datetime import datetime

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

# Estimated price per request in USD (S3 in eu-west-1: $0.005 per 1,000 LIST requests)
PRICES = {
    "list_buckets": 0.005 / 1000,
    "put_object": 0.005 / 1000,  # PUT requests are priced like LIST requests
    "list_objects_v2": 0.005 / 1000,
}

# What the app did behind the scenes while drawing the page
under_the_hood = []


def add_under_the_hood(timestamp, service, event, comment):
    under_the_hood.append({"Time": timestamp, "Service": service, "Event": event, "Comment": comment})


def display_under_the_hood():
    with st.expander("Under the hood"):
        st.dataframe(under_the_hood, hide_index=True)


st.set_page_config(page_title="S3 File Manager", page_icon="🪣")
st.title("🪣 S3 File Manager")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    start = time.perf_counter()
    response =  s3.list_buckets()
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES["list_buckets"]
    add_under_the_hood(
        datetime.now(), "s3", "list_buckets",
        f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

buckets = response["Buckets"]
# st.metric("Buckets", len(buckets))
# st.dataframe(
#     [{"Name": bucket["Name"], "Created": bucket["CreationDate"]} for bucket in buckets],
#     hide_index=True,
#     column_config={"Created": st.column_config.DatetimeColumn(format="YYYY-MM-DD")},
# )

# This is for preselecting my bucket
MY_BUCKET = "emerico"
bucket_names = [bucket["Name"] for bucket in buckets]
default_index = bucket_names.index(MY_BUCKET) if MY_BUCKET in bucket_names else 0
selected_bucket = st.selectbox("Available Buckets", bucket_names, index=default_index)

# For uploading a file to the selected bucket
uploaded_file = st.file_uploader("Choose a file")
if st.button("Upload"):
    if uploaded_file is None:
        st.warning("Choose a file first.")
    else:
        try:
            start = time.perf_counter()
            put_response = s3.put_object(
                Bucket=selected_bucket,
                Key=uploaded_file.name,
                Body=uploaded_file.getvalue(),
            )
            latency_ms = (time.perf_counter() - start) * 1000
            est_cost = PRICES["put_object"]
            add_under_the_hood(
                datetime.now(), "s3", "put_object",
                f"request ID {put_response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
            )
            st.success(f"Uploaded {uploaded_file.name} to {selected_bucket}")
        except (ClientError, BotoCoreError) as e:
            st.error(f"Could not upload the file: {e}")

# List the files in the selected bucket
st.subheader(f"Files in {selected_bucket}")
try:
    start = time.perf_counter()
    list_response = s3.list_objects_v2(Bucket=selected_bucket)
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES["list_objects_v2"]
    add_under_the_hood(
        datetime.now(), "s3", "list_objects_v2",
        f"request ID {list_response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )
    files = list_response.get("Contents", [])
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the files: {e}")
else:
    if files:
        st.dataframe(
            [{"Name": f["Key"], "Size (bytes)": f["Size"], "Last modified": f["LastModified"]} for f in files],
            hide_index=True,
            column_config={"Last modified": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm:ss")},
        )
    else:
        st.info("This bucket is empty.")

display_under_the_hood()
