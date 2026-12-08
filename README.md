# S3 File Manager

**Authors**: 
* Emérico Pedraza
* Sebastián Sesma
* Shehryar Hassan

A small [Streamlit](https://streamlit.io) app, behind a login, to upload files to an Amazon S3 bucket, list what is in it and delete files. Homework 3 for ECBS-5147 Data Engineering: Cloud Computing and Managed AI Services (CEU).

It extends the [s3-list example](https://github.com/CEU-Economics-and-Business/ECBS-5147-DE1-streamlit-s3-list).

## What it does

- **Login:** the app shows nothing until you enter the username and password from the environment variables.
- **Bucket dropdown:** choose one of the buckets in the AWS account. The bucket set in `MY_BUCKET` in `streamlit_app.py` is preselected.
- **Upload:** pick a file and click *Upload* (`put_object`, the file name is the key).
- **List:** a table with each file's name, size in bytes and last modified time (`list_objects_v2`). An empty bucket shows an info message.
- **Delete:** select a row in the table and click *Delete* (`delete_object`).
- **Errors:** AWS errors (`ClientError`, `BotoCoreError`) are shown with `st.error()`, not as a stack trace.
- **Under the hood:** an expander that logs every AWS call with its request ID, latency and estimated cost (S3 Standard prices for `eu-west-1`).

## Run it locally

You need [uv](https://docs.astral.sh/uv/) and AWS credentials that can use S3.

1. Copy the template and fill in your own values:

   ```
   cp .env.template .env
   ```

   | Variable | Meaning |
   |---|---|
   | `APP_USERNAME` | Username to log in to the app |
   | `APP_PASSWORD` | Password to log in to the app |
   | `AWS_ACCESS_KEY_ID` | AWS access key |
   | `AWS_SECRET_ACCESS_KEY` | AWS secret key |
   | `AWS_DEFAULT_REGION` | AWS region, `eu-west-1` |

2. Start the app:

   ```
   uv run --env-file .env streamlit run streamlit_app.py
   ```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (public).
2. On [share.streamlit.io](https://share.streamlit.io), create an app from the repo with `streamlit_app.py` as the main file.
3. Under *Advanced settings*, choose Python 3.13.
4. Under *App settings → Secrets*, paste the contents of your `.env`.

## Keep your keys out of git

`.env` is listed in `.gitignore` and must never be committed, not even once, because it would stay in the git history. Only `.env.template`, which has no real values, belongs in the repo. If a key ever leaks, delete the repository and rotate the key.

## Files

| File | Purpose |
|---|---|
| `streamlit_app.py` | The app |
| `pyproject.toml`, `uv.lock` | Dependencies, pinned |
| `.env.template` | The variables the app needs, with no values |
| `.gitignore` | Keeps `.env` and `.venv` out of git |
