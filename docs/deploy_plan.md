# Deploy plan (T035)

The API runs on Render and the interface on Streamlit Community Cloud. [Deployment settings](deployment.md) · [Recorded smoke test](../reports/smoke_test.md)

| Part | Host | Settings |
|---|---|---|
| API | Render free web service | `render.yaml`; Python 3.14.6 |
| UI | Streamlit Community Cloud | main file `app/Home.py`; Python 3.14; secret `API_URL` |

## Known limits

- A free Render service sleeps after 15 minutes without traffic and takes about a minute to wake.
- Its filesystem is erased on redeploy, restart and sleep, so prediction logs are lost. Run the replay
  and export the report in one session; do not rely on the server's files.
- Fallback for the demo: run both parts locally and keep a recorded video.
