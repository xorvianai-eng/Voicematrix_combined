// Browser recording (WebM/Opus) → mono 16-bit PCM WAV Blob
// No third-party libs. Uses AudioContext.decodeAudioData().
// Ported from the VocalMatrix-AI recorder — critical conversion step.

/**
 * Decode any browser-recorded Blob into an AudioBuffer.
 * @param {Blob} blob
 * @returns {Promise<AudioBuffer>}
 */
async function blobToAudioBuffer(blob) {
  const arrayBuffer = await blob.arrayBuffer();
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  const ctx = new AudioCtx({ sampleRate: 44100 });
  try {
    const audioBuffer = await ctx.decodeAudioData(arrayBuffer.slice(0));
    return audioBuffer;
  } finally {
    if (ctx.state !== "closed") ctx.close().catch(() => {});
  }
}

/** Downmix multi-channel AudioBuffer to mono Float32Array. */
function toMono(audioBuffer) {
  const ch = audioBuffer.numberOfChannels;
  const length = audioBuffer.length;
  if (ch === 1) return audioBuffer.getChannelData(0);
  const out = new Float32Array(length);
  const channels = [];
  for (let c = 0; c < ch; c++) channels.push(audioBuffer.getChannelData(c));
  for (let i = 0; i < length; i++) {
    let sum = 0;
    for (let c = 0; c < ch; c++) sum += channels[c][i];
    out[i] = sum / ch;
  }
  return out;
}

/** Write a null-terminated ASCII string into DataView. */
function writeString(view, offset, str) {
  for (let i = 0; i < str.length; i++) view.setUint8(offset + i, str.charCodeAt(i));
}

/**
 * Encode Float32 mono samples → 16-bit PCM WAV ArrayBuffer.
 */
function encodeWav(samples, sampleRate) {
  const bytesPerSample = 2;
  const blockAlign = 1 * bytesPerSample;
  const byteRate = sampleRate * blockAlign;
  const dataSize = samples.length * bytesPerSample;
  const buffer = new ArrayBuffer(44 + dataSize);
  const view = new DataView(buffer);

  // RIFF header
  writeString(view, 0, "RIFF");
  view.setUint32(4, 36 + dataSize, true);
  writeString(view, 8, "WAVE");
  // fmt chunk
  writeString(view, 12, "fmt ");
  view.setUint32(16, 16, true); // subchunk size (PCM)
  view.setUint16(20, 1, true);  // PCM format
  view.setUint16(22, 1, true);  // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, byteRate, true);
  view.setUint16(32, blockAlign, true);
  view.setUint16(34, 16, true); // bits per sample
  // data chunk
  writeString(view, 36, "data");
  view.setUint32(40, dataSize, true);

  // PCM samples
  let offset = 44;
  for (let i = 0; i < samples.length; i++) {
    let s = Math.max(-1, Math.min(1, samples[i]));
    s = s < 0 ? s * 0x8000 : s * 0x7fff;
    view.setInt16(offset, s, true);
    offset += 2;
  }
  return buffer;
}

/**
 * Convert any browser-recorded Blob into a mono 16-bit PCM WAV Blob.
 * @param {Blob} blob
 * @returns {Promise<Blob>} audio/wav
 */
export async function blobToWavBlob(blob) {
  const audioBuffer = await blobToAudioBuffer(blob);
  const mono = toMono(audioBuffer);
  const wavBuffer = encodeWav(mono, audioBuffer.sampleRate);
  return new Blob([wavBuffer], { type: "audio/wav" });
}
