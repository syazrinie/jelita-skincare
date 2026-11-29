# JELITA — Your Skin, Your Glow

A Streamlit website for discovering Malaysian local skincare products and exploring catalogue-based skin-care tools.

## Included features

- Home dashboard
- Malaysian skincare product directory
- Ingredient explorer
- AI skin-photo analysis (OpenAI API key required; cosmetic observations only, not diagnosis)
- Personalised AM/PM routine suggestions based on the embedded catalogue
- Product comparison
- Skin progress tracker (temporary per-browser-session storage; not a permanent account)
- JELITA AI Assistant (OpenAI API key required)
- Sunscreen reapplication reminder (works only while the browser tab remains open)

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

## Publish with Streamlit Community Cloud

1. Create or sign in to a GitHub account: https://github.com
2. Create a new repository named `jelita-skincare`. **Private is recommended** because the repository contains the product catalogue and source code. Streamlit Community Cloud supports private repositories after you authorize access.
3. Upload the contents of this folder to the repository root. Make sure `app.py`, `requirements.txt`, `.streamlit/config.toml`, and `README.md` are at the root.
4. Open https://share.streamlit.io and sign in with GitHub.
5. Choose **Create app**.
6. Select your repository, branch `main`, and main file path `app.py`.
7. Open **Advanced settings** and choose Python 3.12 (or another supported version).
8. In **Secrets**, paste your actual secret in TOML format:

   ```toml
   OPENAI_API_KEY = "your-real-openai-api-key"
   ```

   Do not put your real API key in `app.py`, README, or GitHub. Do not upload `.streamlit/secrets.toml`.
9. Choose an available app subdomain such as `jelita-skincare` and click **Deploy**.
10. When deployment completes, test the public `https://...streamlit.app` URL on desktop and mobile.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## API key and costs

The directory, ingredient explorer, routine suggestions, comparison, tracker, and sunscreen reminder can be explored without an OpenAI key. AI photo analysis and the AI Assistant require an OpenAI API key. OpenAI API usage is billed separately from a ChatGPT subscription. Set spending limits and monitor usage in your OpenAI API account.

## Important prototype limitations before sharing publicly

- This is a public educational prototype, not a clinically validated skin assessment or medical service. AI output must not be treated as diagnosis or medical advice.
- The progress tracker stores entries only in the visitor's active Streamlit session. It does not provide user accounts or durable private cloud storage; entries can disappear when a session ends.
- Sunscreen reminders depend on the browser tab staying open. They are not reliable background push notifications.
- Product details reflect the supplied catalogue. Missing product fields are not invented; verify ingredients and usage against the manufacturer's current packaging before purchase or use.
- Before using this as a production service for real customers, add authentication, isolated persistent storage, privacy policy/consent flows, security review, and monitoring. Do not collect sensitive skin photos or personal data until those controls are implemented.
