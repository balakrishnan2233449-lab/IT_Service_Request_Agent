# Project 10: IT Service Request Approval Decision Support Agent

The agent **recommends**. A human **approves**. All data is synthetic.

## Run it (needs Python 3.10 or newer)
Open a terminal inside this folder.

    pip install -r requirements.txt
    streamlit run app.py

The **Form** option works without any API key.

## Turn on Chat (Groq)
Create your own key at console.groq.com. Never write it inside a code file. Set it in the same terminal, then start the app:

    Windows PowerShell:  $env:GROQ_API_KEY="your-key"
    Windows CMD:         set GROQ_API_KEY=your-key
    Mac / Linux:         export GROQ_API_KEY="your-key"

The model is `openai/gpt-oss-20b` (same as class). To change it, set `GROQ_MODEL`.

## Other commands
    python try_workflow.py     # one sample request in the terminal
    python -m pytest -q        # 19 tests
