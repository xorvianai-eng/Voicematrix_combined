import { useEffect, useRef } from "react";

/**
 * Live oscilloscope / spectrum canvas driven by a Web Audio AnalyserNode.
 * Ported from the VocalMatrix-AI recorder, re-themed to the main site's
 * gold/black palette (no violet/teal).
 *   - active + stream: pulls from the mic MediaStream
 *   - otherwise:       draws a decorative gentle sine trace
 */
const GOLD = "#D4AF37";
const GOLD_LIGHT = "#E8C766";
const GOLD_DEEP = "#8A7320";

export default function WaveformCanvas({ stream, active }) {
  const canvasRef = useRef(null);
  const rafRef = useRef(null);
  const audioCtxRef = useRef(null);
  const analyserRef = useRef(null);
  const sourceRef = useRef(null);
  const idleTRef = useRef(0);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    function resize() {
      const dpr = window.devicePixelRatio || 1;
      canvas.width = canvas.clientWidth * dpr;
      canvas.height = canvas.clientHeight * dpr;
    }
    resize();
    window.addEventListener("resize", resize);
    const ctx2d = canvas.getContext("2d");

    let dataArray = null;
    if (active && stream) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      audioCtxRef.current = new AudioCtx();
      analyserRef.current = audioCtxRef.current.createAnalyser();
      analyserRef.current.fftSize = 512;
      const bufferLength = analyserRef.current.frequencyBinCount;
      dataArray = new Uint8Array(bufferLength);
      sourceRef.current = audioCtxRef.current.createMediaStreamSource(stream);
      sourceRef.current.connect(analyserRef.current);
    }

    function drawIdle() {
      const w = canvas.width;
      const h = canvas.height;
      ctx2d.clearRect(0, 0, w, h);
      const grad = ctx2d.createLinearGradient(0, 0, w, 0);
      grad.addColorStop(0, GOLD_DEEP);
      grad.addColorStop(0.5, GOLD);
      grad.addColorStop(1, GOLD_LIGHT);
      ctx2d.strokeStyle = grad;
      ctx2d.globalAlpha = 0.55;
      ctx2d.lineWidth = 2 * (window.devicePixelRatio || 1);
      ctx2d.beginPath();
      idleTRef.current += 0.02;
      const t = idleTRef.current;
      for (let x = 0; x < w; x++) {
        const nx = x / w;
        const y =
          h / 2 +
          Math.sin(nx * 12 + t) * (h * 0.12) +
          Math.sin(nx * 30 + t * 1.5) * (h * 0.06);
        if (x === 0) ctx2d.moveTo(x, y);
        else ctx2d.lineTo(x, y);
      }
      ctx2d.stroke();
      ctx2d.globalAlpha = 1;
    }

    function drawActive() {
      analyserRef.current.getByteTimeDomainData(dataArray);
      const w = canvas.width;
      const h = canvas.height;
      ctx2d.clearRect(0, 0, w, h);
      // Frequency bars
      const bars = 64;
      const step = Math.floor(dataArray.length / bars);
      const barW = (w / bars) * 0.7;
      for (let i = 0; i < bars; i++) {
        const v = Math.abs(dataArray[i * step] - 128) / 128;
        const barH = v * h;
        const x = (i / bars) * w;
        const grad = ctx2d.createLinearGradient(0, h - barH, 0, h);
        grad.addColorStop(0, GOLD_LIGHT);
        grad.addColorStop(1, GOLD_DEEP);
        ctx2d.fillStyle = grad;
        ctx2d.fillRect(x, h - barH, barW, barH);
      }
      // Waveform trace overlay
      ctx2d.strokeStyle = "rgba(232, 199, 102, 0.9)";
      ctx2d.lineWidth = 2 * (window.devicePixelRatio || 1);
      ctx2d.beginPath();
      const slice = w / dataArray.length;
      let x = 0;
      for (let i = 0; i < dataArray.length; i++) {
        const v = dataArray[i] / 128.0;
        const y = (v * h) / 2;
        if (i === 0) ctx2d.moveTo(x, y);
        else ctx2d.lineTo(x, y);
        x += slice;
      }
      ctx2d.stroke();
    }

    function loop() {
      if (active && stream && analyserRef.current) drawActive();
      else drawIdle();
      rafRef.current = requestAnimationFrame(loop);
    }
    loop();

    return () => {
      window.removeEventListener("resize", resize);
      cancelAnimationFrame(rafRef.current);
      if (sourceRef.current) { try { sourceRef.current.disconnect(); } catch (e) {} }
      if (audioCtxRef.current && audioCtxRef.current.state !== "closed") {
        audioCtxRef.current.close().catch(() => {});
      }
    };
  }, [stream, active]);

  return (
    <canvas
      ref={canvasRef}
      data-testid="waveform-canvas"
      className="w-full h-40 sm:h-48 rounded-2xl border border-border bg-card"
    />
  );
}
