import os, uuid, time, subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from gtts import gTTS
import replicate

BASE = Path(__file__).parent
UPLOADS = BASE / 'uploads'
UPLOADS.mkdir(exist_ok=True)
app = FastAPI(title='My AI Studio')
app.mount('/static', StaticFiles(directory=BASE / 'static'), name='static')

@app.get('/', response_class=HTMLResponse)
def home():
    return (BASE / 'static' / 'index.html').read_text()

@app.post('/api/voiceover')
def voiceover(text: str = Form(...), language: str = Form('en')):
    if not text.strip(): raise HTTPException(400, 'Enter voiceover text.')
    out = UPLOADS / f'{uuid.uuid4().hex}.mp3'
    try: gTTS(text=text, lang=language).save(str(out))
    except Exception as e: raise HTTPException(500, f'Voice generation failed: {e}')
    return {'url': f'/files/{out.name}'}

@app.post('/api/generate')
def generate(prompt: str = Form(...), aspect_ratio: str = Form('9:16')):
    token = os.getenv('REPLICATE_API_TOKEN')
    model = os.getenv('REPLICATE_MODEL')
    if not token: raise HTTPException(400, 'Server admin must set REPLICATE_API_TOKEN.')
    if not model: raise HTTPException(400, 'Server admin must set REPLICATE_MODEL to a compatible Replicate model version.')
    try:
        client = replicate.Client(api_token=token)
        # Model input schemas differ. This starter assumes prompt + aspect_ratio.
        output = client.run(model, input={'prompt': prompt, 'aspect_ratio': aspect_ratio})
        if isinstance(output, list): output = output[0]
        return {'result': str(output)}
    except Exception as e:
        raise HTTPException(500, f'Generation failed. Check the selected model input schema. Details: {e}')

@app.post('/api/merge')
async def merge(files: list[UploadFile] = File(...)):
    if len(files) < 2: raise HTTPException(400, 'Upload at least two videos.')
    names=[]
    for f in files:
        p=UPLOADS/f'{uuid.uuid4().hex}_{Path(f.filename or "video.mp4").name}'
        p.write_bytes(await f.read()); names.append(p)
    listing=UPLOADS/f'{uuid.uuid4().hex}.txt'
    listing.write_text('\n'.join("file '"+str(p.resolve()).replace("'", "'\\''")+"'" for p in names))
    out=UPLOADS/f'{uuid.uuid4().hex}_merged.mp4'
    try: subprocess.run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(out)],check=True,capture_output=True)
    except Exception as e: raise HTTPException(500, 'Video merge failed. Ensure the clips use compatible formats and FFmpeg is installed.')
    return {'url': f'/files/{out.name}'}

@app.post('/api/trim')
async def trim(file: UploadFile = File(...), start: float = Form(0), duration: float = Form(10)):
    if start < 0 or duration <= 0: raise HTTPException(400, 'Start must be zero or more and duration must be positive.')
    src=UPLOADS/f'{uuid.uuid4().hex}_{Path(file.filename or "video.mp4").name}'
    src.write_bytes(await file.read())
    out=UPLOADS/f'{uuid.uuid4().hex}_trimmed.mp4'
    try: subprocess.run(['ffmpeg','-y','-ss',str(start),'-i',str(src),'-t',str(duration),'-c','copy',str(out)],check=True,capture_output=True)
    except Exception: raise HTTPException(500, 'Trim failed. Check the video format and FFmpeg installation.')
    return {'url': f'/files/{out.name}'}

@app.get('/files/{name}')
def get_file(name: str):
    p=UPLOADS/Path(name).name
    if not p.is_file(): raise HTTPException(404, 'File not found')
    return FileResponse(p)
