import os
import time
import uuid

import httpx
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "")
INTENTS = ["track_order", "cancel_order", "get_refund", "track_refund",
           "delivery_period", "delivery_options", "change_order",
           "change_shipping_address", "check_refund_policy",
           "check_cancellation_fee", "payment_issue", "get_invoice", "OTHER"]


def api(method, path, **kwargs):
    """Calls the backend. Returns None and shows the error if it fails."""
    try:
        r = httpx.request(method, API_URL + path, headers={"X-API-Key": API_KEY},
                          timeout=120, **kwargs)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as e:
        st.error(f"API error {e.response.status_code}: {e.response.text}")
    except httpx.RequestError:
        st.error(f"Cannot reach the API at {API_URL}. Is it running?")


def send(customer, text, use_queue):
    body = {"ticket_id": f"UI-{uuid.uuid4().hex[:8]}", "customer": customer, "text": text}
    ticket = api("POST", "/tickets/async" if use_queue else "/tickets", json=body)
    for _ in range(60):                       # poll only while queued
        if not ticket or ticket["status"] == "done":
            break
        time.sleep(1)
        ticket = api("GET", f"/tickets/{ticket['request_id']}")
    return ticket


def feedback_form(ticket):
    rid = ticket["request_id"]
    with st.expander("Rate this reply"):
        with st.form(f"fb-{rid}"):
            helpful = st.radio("Was this helpful?", ["Yes", "No"], horizontal=True)
            correct = st.selectbox("Correct intent, if ours was wrong", [None] + INTENTS,
                                   format_func=lambda x: x or "No correction")
            comment = st.text_input("Comment", max_chars=500)
            if st.form_submit_button("Submit"):
                body = {"request_id": rid, "helpful": helpful == "Yes",
                        "correct_intent": correct, "comment": comment}
                if api("POST", "/feedback", json=body):
                    st.success("Thanks for the feedback.")


def chat_page(customer, use_queue):
    st.title("Kartly Support")
    history = st.session_state.setdefault(f"history-{customer}", [])
    text = st.chat_input("Ask about your order, e.g. Where is KRT-100002?",
                         max_chars=2000)
    if text:
        with st.spinner("Working on it..."):
            ticket = send(customer, text, use_queue)
        if ticket:
            history.append((text, ticket))

    for question, ticket in history:
        st.chat_message("user").write(question)
        with st.chat_message("assistant"):
            if ticket["status"] != "done":
                st.warning(f"Still queued. Request ID: {ticket['request_id']}")
                continue
            st.write(ticket["reply"])
            if ticket["needs_human"]:
                st.warning("Passed to a human agent.")
            st.caption(f"Intent: {ticket['intent']} | Action: {ticket['action']}")
            feedback_form(ticket)


def insights_page():
    st.title("Feedback insights")
    data = api("GET", "/feedback/summary")
    if data is None:
        return
    if not data:
        st.info("No feedback yet.")
        return
    df = pd.DataFrame.from_dict(data, orient="index")
    total = int(df["total"].sum())
    a, b, c = st.columns(3)
    a.metric("Ratings", total)
    b.metric("Helpful", f"{df['helpful'].sum() / total:.0%}")
    c.metric("Wrong intent", int(df["wrong_intent"].sum()))
    st.dataframe(df)
    st.bar_chart(df[["total", "helpful"]], stack=False)


st.set_page_config(page_title="Kartly Support", page_icon="📦")
with st.sidebar:
    page = st.radio("Page", ["Chat", "Insights"])
    customer = st.selectbox("Test customer", ["Asha", "Ravi", "Meera"])
    use_queue = st.toggle("Use queue (needs Redis and worker)")

if page == "Chat":
    chat_page(customer, use_queue)
else:
    insights_page()