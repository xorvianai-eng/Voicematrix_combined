import os
import tempfile
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

from voice_analysis import analyze, UnusableRecording
from astro import _octave4_hits
from report_generator.career_nakshatra import career_nakshatra

router = APIRouter(tags=["3D reports"])

MAX_AUDIO_BYTES = 40 * 1024 * 1024


@router.post("/analyze_v2")
async def analyze_v2(file: UploadFile = File(...)):
    data = await file.read(MAX_AUDIO_BYTES + 1)

    if not data:
        raise HTTPException(status_code=400, detail="Empty audio file.")

    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio file is too large.")

    suffix = os.path.splitext(file.filename or "audio.wav")[1] or ".wav"
    tmp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        try:
            analysis = analyze(tmp_path)
        except UnusableRecording as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        except Exception:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Recording unusable — we could not process this audio. "
                    "Please re-record and try again."
                ),
            )

        now = datetime.now(timezone.utc)
        client_info = {
            "client_name": "Live Client",
            "age_gender": "—",
            "email": "",
            "scan_date": now.strftime("%Y-%m-%d %H:%M"),
            "report_id": f"LIVE-{uuid.uuid4().hex[:12].upper()}",
        }

        career_report = career_nakshatra(
            _octave4_hits(analysis["grid"]),
            client_info,
        )

        return career_report

    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass