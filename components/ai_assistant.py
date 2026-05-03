import streamlit as st
import pandas as pd
import os

def render(df: pd.DataFrame):
    st.markdown('<div class="section-header">🤖 AI Assistant</div>', unsafe_allow_html=True)

    try:
        from openai import OpenAI
    except ImportError:
        st.error("The `openai` package is not installed. Run: `pip install openai` inside your venv.")
        return

    # API Key input
    api_key = st.text_input("Enter OpenAI API Key", type="password", key="openai_api_key")
    if not api_key:
        st.warning("Please enter your OpenAI API key to use the AI Assistant.")
        return

    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)

    # Query input
    query = st.text_area("Ask me anything about your data or models", height=100, key="ai_query")

    if st.button("Submit Query", key="submit_query"):
        if query:
            with st.spinner("Thinking..."):
                try:
                    # Prepare context from dataframe
                    context = f"Dataset shape: {df.shape}\nColumns: {list(df.columns)}\nSample data:\n{df.head().to_string()}"

                    # Create prompt
                    prompt = f"""
You are an AI assistant for a stock market analysis tool. The user has a dataset with the following information:
{context}

User query: {query}

Please provide a helpful, accurate response based on the data and general financial knowledge.
"""

                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=1000
                    )

                    st.markdown("### AI Response:")
                    st.write(response.choices[0].message.content)

                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a query.")

    # Model explanation section
    st.markdown("### Model Explanations")
    if "reg_model" in st.session_state or "clf_model" in st.session_state:
        model_type = "Regression" if "reg_model" in st.session_state else "Classification"
        st.write(f"Current {model_type} Model Loaded")

        if st.button("Explain Current Model", key="explain_model"):
            with st.spinner("Generating explanation..."):
                try:
                    # Get model info
                    model = st.session_state.get("reg_model") or st.session_state.get("clf_model")
                    model_name = type(model).__name__

                    explain_prompt = f"""
Explain what the {model_name} model does in the context of stock market prediction.
Provide insights on:
1. How it works
2. Strengths and weaknesses
3. When to use it for financial data
"""

                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": explain_prompt}],
                        max_tokens=500
                    )

                    st.markdown("### Model Explanation:")
                    st.write(response.choices[0].message.content)

                except Exception as e:
                    st.error(f"Error: {str(e)}")
    else:
        st.info("No model loaded. Train a model in the Model Laboratory first.")