"""
GEO Monitor Dashboard
A secure internal tool for monitoring brand mentions and sentiment across search engines.
"""

import streamlit as st
import requests
import json
import pandas as pd
from openai import OpenAI
from typing import List, Dict, Tuple
import time

# Page config
st.set_page_config(
    page_title="GEO Monitor Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SECURITY LAYER - Password Protection
# ============================================================================

def check_password() -> bool:
    """Returns True if the user has entered the correct password."""

    # Initialize session state for authentication
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    # If already authenticated, return True
    if st.session_state.authenticated:
        return True

    # Show password input
    st.title("🔒 GEO Monitor - Team Access")
    st.markdown("### Enter your team password to continue")

    password_input = st.text_input(
        "Team Password",
        type="password",
        key="password_input",
        placeholder="Enter password..."
    )

    if st.button("Access Dashboard", type="primary"):
        if password_input == st.secrets["TEAM_PASSWORD"]:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("❌ Incorrect password. Please try again.")
            return False

    # Stop execution until authenticated
    st.stop()
    return False


# ============================================================================
# API FUNCTIONS
# ============================================================================

def search_with_perplexity(query: str, api_key: str) -> Dict:
    """
    Search using Perplexity API.

    Args:
        query: Search query string
        api_key: Perplexity API key

    Returns:
        Dictionary with search results and citations
    """
    url = "https://api.perplexity.ai/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.1-sonar-small-128k-online",
        "messages": [
            {
                "role": "system",
                "content": "You are a search assistant. Provide detailed information about brand mentions and recommendations."
            },
            {
                "role": "user",
                "content": query
            }
        ],
        "temperature": 0.2,
        "top_p": 0.9,
        "return_citations": True,
        "search_recency_filter": "month"
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Perplexity API Error: {str(e)}")
        return {"choices": [{"message": {"content": "No results found"}}], "citations": []}


def analyze_with_openai(
    prompt_text: str,
    search_result: str,
    client_name: str,
    competitors: List[str],
    openai_client: OpenAI
) -> Tuple[bool, float, float]:
    """
    Analyze search results using OpenAI GPT-4o.

    Args:
        prompt_text: The original search prompt
        search_result: Result text from Perplexity
        client_name: Name of the client brand
        competitors: List of competitor names
        openai_client: OpenAI client instance

    Returns:
        Tuple of (mentioned, sentiment_score, share_of_model)
    """

    all_brands = [client_name] + competitors

    analysis_prompt = f"""
You are analyzing search engine results to determine brand visibility and sentiment.

SEARCH PROMPT: "{prompt_text}"
SEARCH RESULT: "{search_result}"

CLIENT BRAND: {client_name}
COMPETITORS: {', '.join(competitors)}

Please analyze this search result and provide:

1. Was "{client_name}" mentioned? (yes/no)
2. Sentiment score for "{client_name}" (0.0 = very negative, 0.5 = neutral, 1.0 = very positive)
3. Share of Model: What percentage of the total mentions across all brands ({', '.join(all_brands)}) does "{client_name}" represent?
   - Count how many times each brand is mentioned
   - Calculate: (client_mentions / total_brand_mentions)
   - Return as decimal (e.g., 0.33 for 33%)

Respond in this EXACT JSON format:
{{
    "mentioned": true/false,
    "sentiment": 0.0-1.0,
    "share_of_model": 0.0-1.0
}}
"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a precise brand analysis expert. Always respond with valid JSON."},
                {"role": "user", "content": analysis_prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        return (
            result.get("mentioned", False),
            float(result.get("sentiment", 0.5)),
            float(result.get("share_of_model", 0.0))
        )
    except Exception as e:
        st.error(f"OpenAI Analysis Error: {str(e)}")
        return (False, 0.5, 0.0)


def extract_top_citation(citations: List[str]) -> str:
    """Extract the first citation URL or return 'N/A'."""
    if citations and len(citations) > 0:
        return citations[0]
    return "N/A"


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application logic."""

    # Check password first - this stops execution if not authenticated
    if not check_password():
        return

    # Header
    st.title("🔍 GEO Monitor Dashboard")
    st.markdown("**Track your brand's visibility and sentiment across search engines**")
    st.markdown("---")

    # ========================================================================
    # SIDEBAR CONFIGURATION
    # ========================================================================

    with st.sidebar:
        st.header("⚙️ Configuration")

        # Client Name
        client_name = st.text_input(
            "Client Name",
            placeholder="e.g., Acme Corp",
            help="Enter your client's brand name"
        )

        # Competitors
        competitors_input = st.text_area(
            "Competitors (one per line)",
            placeholder="Competitor A\nCompetitor B\nCompetitor C",
            help="Enter competitor names, one per line"
        )

        # Parse competitors
        competitors = [
            comp.strip()
            for comp in competitors_input.split('\n')
            if comp.strip()
        ]

        # Search Prompts
        st.markdown("### 🔎 Search Prompts")
        prompts_input = st.text_area(
            "Enter search prompts (one per line)",
            placeholder="Best marketing agency in NYC\nTop digital marketing companies\nWho provides SEO services",
            height=150,
            help="Enter search queries to monitor"
        )

        # Parse prompts
        prompts = [
            prompt.strip()
            for prompt in prompts_input.split('\n')
            if prompt.strip()
        ]

        # Run Analysis Button
        run_analysis = st.button("🚀 Run Analysis", type="primary", use_container_width=True)

        st.markdown("---")
        st.caption("🔐 Logged in as Team Member")
        if st.button("🚪 Logout"):
            st.session_state.authenticated = False
            st.rerun()

    # ========================================================================
    # VALIDATION
    # ========================================================================

    if not client_name:
        st.info("👈 Please enter a **Client Name** in the sidebar to get started.")
        return

    if not competitors:
        st.warning("👈 Please add at least one **Competitor** in the sidebar.")
        return

    if not prompts:
        st.info("👈 Please enter at least one **Search Prompt** in the sidebar.")
        return

    # ========================================================================
    # RUN ANALYSIS
    # ========================================================================

    if run_analysis:
        # Initialize API clients
        try:
            openai_client = OpenAI(api_key=st.secrets["OPENAI_KEY"])
            perplexity_key = st.secrets["PERPLEXITY_KEY"]
        except KeyError as e:
            st.error(f"❌ Missing API key in secrets: {str(e)}")
            st.stop()

        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()

        results = []
        total_prompts = len(prompts)

        for idx, prompt in enumerate(prompts):
            status_text.text(f"Analyzing prompt {idx + 1}/{total_prompts}: {prompt[:50]}...")

            # Search with Perplexity
            search_response = search_with_perplexity(prompt, perplexity_key)

            # Extract result text and citations
            result_text = search_response.get("choices", [{}])[0].get("message", {}).get("content", "")
            citations = search_response.get("citations", [])
            top_source = extract_top_citation(citations)

            # Analyze with OpenAI
            mentioned, sentiment, share = analyze_with_openai(
                prompt,
                result_text,
                client_name,
                competitors,
                openai_client
            )

            # Store results
            results.append({
                "Prompt": prompt,
                "Mentioned": "✅ Yes" if mentioned else "❌ No",
                "Sentiment": f"{sentiment:.2f}",
                "Share of Model": f"{share:.2%}",
                "Top Source": top_source
            })

            # Update progress
            progress_bar.progress((idx + 1) / total_prompts)

            # Rate limiting
            time.sleep(0.5)

        status_text.text("✅ Analysis complete!")
        progress_bar.empty()

        # Store results in session state
        st.session_state.results = results
        st.session_state.client_name = client_name

    # ========================================================================
    # DISPLAY RESULTS
    # ========================================================================

    if "results" in st.session_state and st.session_state.results:
        results = st.session_state.results
        df = pd.DataFrame(results)

        st.markdown("## 📊 Analysis Results")

        # Calculate overall metrics
        total_prompts = len(df)
        mentioned_count = len(df[df["Mentioned"] == "✅ Yes"])
        mention_rate = (mentioned_count / total_prompts) * 100 if total_prompts > 0 else 0

        # Extract numeric values for calculations
        df["sentiment_numeric"] = df["Sentiment"].astype(float)
        df["share_numeric"] = df["Share of Model"].str.rstrip('%').astype(float) / 100

        avg_sentiment = df["sentiment_numeric"].mean()
        avg_share = df["share_numeric"].mean()

        # Display Key Metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="📈 Share of Model",
                value=f"{avg_share:.1%}",
                help="Average percentage of brand mentions across all searches"
            )

        with col2:
            st.metric(
                label="💭 Mention Rate",
                value=f"{mention_rate:.0f}%",
                help="Percentage of searches where client was mentioned"
            )

        with col3:
            st.metric(
                label="😊 Avg Sentiment",
                value=f"{avg_sentiment:.2f}",
                help="Average sentiment score (0.0 = negative, 1.0 = positive)"
            )

        with col4:
            st.metric(
                label="🔎 Total Searches",
                value=total_prompts,
                help="Number of search prompts analyzed"
            )

        st.markdown("---")

        # Display Results Table
        st.markdown("### 📋 Detailed Results")

        # Display without the numeric helper columns
        display_df = df.drop(columns=["sentiment_numeric", "share_numeric"])
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        # Download Button
        st.markdown("### 💾 Export Data")

        csv = display_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Report (CSV)",
            data=csv,
            file_name=f"geo_monitor_{st.session_state.client_name}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            type="primary"
        )

    else:
        st.info("👆 Click **Run Analysis** in the sidebar to start monitoring your brand.")


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()
