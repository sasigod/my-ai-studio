# My AI Studio

A starter web app for AI video generation (through Replicate), text-to-speech voiceovers, and basic video trimming/merging.

## Deploy on Render
1. Upload the contents of this folder to a GitHub repository.
2. In Render, create a **Web Service** and connect that repository.
3. Choose **Docker** as the runtime and deploy.
4. In Render → Environment, add `REPLICATE_API_TOKEN` and `REPLICATE_MODEL`.

`REPLICATE_MODEL` must be a Replicate model version compatible with the input fields `prompt` and `aspect_ratio`. Model input fields differ; edit `app.py` if your chosen model expects different inputs.

## Local run
Install FFmpeg, then run `pip install -r requirements.txt` and `uvicorn app:app --reload`.

## Important
- The Replicate API is usage-billed; generation is not unlimited or automatically free.
- Keep API tokens only in server environment variables. Never put them in browser code or a public repository.
- This is a starter project, not a production-secure public service. Add authentication, upload limits, rate limits, persistent object storage, and cleanup before sharing widely.
- Uploaded/generated files are stored locally and may be lost on Render restarts or ephemeral service replacement. Use persistent/object storage for durable files.
