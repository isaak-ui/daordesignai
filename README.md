# 🔍 GEO Monitor Dashboard

A secure, internal tool for monitoring brand visibility and sentiment across search engines. Built with Streamlit, powered by Perplexity AI (search) and OpenAI GPT-4o (analysis).

## 🎯 Features

- **🔒 Password Protection**: Simple team-based authentication
- **🔎 Multi-Prompt Search**: Analyze multiple search queries simultaneously
- **📊 Sentiment Analysis**: AI-powered sentiment scoring (0.0-1.0)
- **📈 Share of Model**: Track your brand's mention percentage vs competitors
- **📋 Detailed Results**: View all metrics in an interactive table
- **💾 CSV Export**: Download complete analysis reports
- **☁️ Cloud-Ready**: Deploy to Streamlit Cloud, AWS, or any Python hosting

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Secrets

Create a `.streamlit/secrets.toml` file in your project root:

```toml
# .streamlit/secrets.toml

# Team Authentication
TEAM_PASSWORD = "your-secure-password-here"

# API Keys
OPENAI_KEY = "sk-your-openai-api-key"
PERPLEXITY_KEY = "pplx-your-perplexity-api-key"
```

**Important Security Notes:**
- Never commit `secrets.toml` to version control
- Add `.streamlit/secrets.toml` to your `.gitignore`
- Use strong passwords for team access
- Rotate API keys regularly

### 3. Run Locally

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
.
├── app.py                  # Main application
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── secrets.toml       # API keys & password (DO NOT COMMIT)
└── README.md              # This file
```

## ☁️ Cloud Deployment

### Streamlit Cloud (Recommended)

1. Push your code to GitHub (exclude `secrets.toml`)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repository
4. Add secrets in the Streamlit Cloud dashboard:
   - Go to App Settings → Secrets
   - Paste your secrets in TOML format

### AWS / GCP / Azure

1. Set environment variables or use cloud secret managers:
   ```bash
   export TEAM_PASSWORD="your-password"
   export OPENAI_KEY="sk-..."
   export PERPLEXITY_KEY="pplx-..."
   ```

2. Modify `app.py` to read from environment variables:
   ```python
   import os
   TEAM_PASSWORD = os.getenv("TEAM_PASSWORD") or st.secrets.get("TEAM_PASSWORD")
   ```

3. Deploy using your preferred method (Docker, Cloud Run, EC2, etc.)

## 🔑 API Key Setup

### OpenAI API Key

1. Go to [platform.openai.com](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key (starts with `sk-`)
4. Add to your `secrets.toml`

**Required Model**: GPT-4o (automatically used by the app)

### Perplexity API Key

1. Go to [perplexity.ai](https://www.perplexity.ai/settings/api)
2. Generate a new API key
3. Copy the key (starts with `pplx-`)
4. Add to your `secrets.toml`

**Required Model**: llama-3.1-sonar-small-128k-online (automatically used)

## 📖 How to Use

### Step 1: Login
Enter your team password on the login screen.

### Step 2: Configure Analysis
In the sidebar, enter:
- **Client Name**: Your brand/client name
- **Competitors**: One per line (e.g., "Competitor A")
- **Search Prompts**: Queries to analyze (e.g., "Best marketing agency in NYC")

### Step 3: Run Analysis
Click "🚀 Run Analysis" and wait for results.

### Step 4: Review Results
View metrics:
- **Share of Model**: Average percentage of mentions
- **Mention Rate**: How often your client is mentioned
- **Avg Sentiment**: Overall sentiment score
- **Detailed Table**: Per-prompt breakdown

### Step 5: Export Data
Click "📥 Download Report (CSV)" to save results.

## 🛡️ Security Best Practices

1. **Secrets Management**
   - Use strong, unique passwords
   - Never hardcode secrets in code
   - Use cloud secret managers in production

2. **API Key Rotation**
   - Rotate keys every 90 days
   - Monitor API usage for anomalies
   - Set spending limits on OpenAI/Perplexity accounts

3. **Access Control**
   - Change the team password regularly
   - Only share with authorized team members
   - Consider implementing user-level auth for larger teams

## 🔧 Troubleshooting

### "Missing API key in secrets"
- Ensure `.streamlit/secrets.toml` exists
- Verify all three keys are present: `TEAM_PASSWORD`, `OPENAI_KEY`, `PERPLEXITY_KEY`
- Check for typos in key names (case-sensitive)

### "Perplexity API Error"
- Verify your API key is valid
- Check your Perplexity account has credits
- Ensure you have internet connectivity

### "OpenAI Analysis Error"
- Verify your API key is valid
- Check your OpenAI account has credits
- Ensure GPT-4o access is enabled

### Password Not Working
- Check for extra spaces in `secrets.toml`
- Ensure password is in quotes: `TEAM_PASSWORD = "password123"`
- Restart the Streamlit app after changing secrets

## 📊 Understanding the Metrics

### Share of Model
Percentage of total brand mentions that belong to your client:
- **0-25%**: Low visibility
- **25-50%**: Moderate visibility
- **50-75%**: Strong visibility
- **75-100%**: Dominant visibility

### Sentiment Score
AI-analyzed sentiment from search results:
- **0.0-0.3**: Negative sentiment
- **0.3-0.7**: Neutral sentiment
- **0.7-1.0**: Positive sentiment

### Mention Rate
Percentage of searches where your client appears:
- **0-40%**: Needs improvement
- **40-70%**: Good presence
- **70-100%**: Excellent presence

## 💡 Tips for Best Results

1. **Use Diverse Prompts**: Mix branded, category, and intent-based queries
2. **Monitor Regularly**: Run weekly analyses to track trends
3. **Compare Periods**: Export CSV files to compare month-over-month
4. **Add Context**: Include location-based queries if relevant
5. **Test Variations**: Try different phrasings of the same query

## 📝 License

Internal tool - Proprietary

## 🤝 Support

For issues or questions, contact your development team.

---

**Built with ❤️ using Streamlit, OpenAI, and Perplexity AI**
