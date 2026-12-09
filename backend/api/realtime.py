from fastapi import APIRouter, UploadFile, File
import tempfile
import os
import numpy as np
import librosa

router = APIRouter()

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", 
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni"
]

def _freq_to_note(freq: float):
    midi = int(round(69 + 12 * np.log2(freq / 440.0)))
    note = NOTE_NAMES[midi % 12]
    octave = midi // 12 - 1
    return note, octave

@router.post("/api/analyze_v2")
async def analyze_voice(file: UploadFile = File(...)):
    # Save upload to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # Load audio and run pyin
        y, sr = librosa.load(tmp_path, sr=22050, mono=True)
        f0, _, voiced_prob = librosa.pyin(y, fmin=250.0, fmax=2000.0, sr=sr)
        
        counts = {4: [0] * 12, 5: [0] * 12, 6: [0] * 12}
        
        for i, freq in enumerate(f0):
            if freq is None or np.isnan(freq): continue
            if voiced_prob is not None and voiced_prob[i] < 0.5: continue
            
            note, octave = _freq_to_note(float(freq))
            if octave in counts:
                counts[octave][NOTE_NAMES.index(note)] += 1

        result = {}
        
        # Apply the EXACT V2 Logic we discussed
        for oct_num in [4, 5, 6]:
            raw_hits = counts[oct_num]
            total = sum(raw_hits)
            avg = total / 12.0
            hyper_limit = avg * 1.5
            
            # Standard Deviation for this specific octave
            sd = np.std(raw_hits)
            normal_min = avg - sd
            normal_max = avg + sd
            
            notes_data = []
            for idx, name in enumerate(NOTE_NAMES):
                n = raw_hits[idx]
                
                if n == 0: status = "missing"
                elif n < 10: status = "weak"
                elif n > hyper_limit: status = "hyperactive"
                elif normal_min <= n <= normal_max: status = "normal"
                elif n < normal_min: status = "low"
                else: status = "high"
                
                # Calculate percentage for the UI progress bar (max 100%)
                percent = min(100, int((n / hyper_limit) * 100)) if hyper_limit > 0 else 0
                
                notes_data.append({
                    "note": name,
                    "nakshatra": NAKSHATRAS[idx],
                    "hits": n,
                    "status": status,
                    "percent": percent
                })
                
            result[str(oct_num)] = {
                "name": "Emotional & Nakshatra" if oct_num == 4 else ("Physical Health" if oct_num == 5 else "Blood Biomarkers"),
                "average": round(avg, 1),
                "notes": notes_data
            }

        return {"status": "success", "octaves": result}

    finally:
        os.unlink(tmp_path)