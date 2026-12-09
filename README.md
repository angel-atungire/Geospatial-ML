# ANC hotspots in Uganda: web app

Run locally:  `pip install -r requirements.txt` then `streamlit run app.py`

Deploy:
1. Create a public GitHub repository and upload `app.py`, `requirements.txt` and the `data/` folder.
2. Sign in at https://share.streamlit.io with GitHub, choose *Create app*, pick the repository, branch `main` and file `app.py`.
3. Copy the public URL (for example https://<name>.streamlit.app) into the report.
Re-running the notebook regenerates `data/`; pushing the new files redeploys the app.
