"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const CALIBRATE_MS = 350; // measure room noise first
const MIN_THRESHOLD = 0.006;
const SILENCE_MS = 1500; // stop after this much silence once speech was heard
const MAX_MS = 30_000;
const NO_SPEECH_MS = 10_000;

function pickMime() {
  const candidates = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"];
  return candidates.find((m) => typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported(m)) ?? "";
}

export type RecordResult =
  | { kind: "audio"; blob: Blob }
  | { kind: "silence" } // nothing was said before the timeout
  | { kind: "cancelled" };

/**
 * Microphone recorder with live level and automatic end-of-speech detection.
 * `stop()` sends what was recorded; `cancel()` discards it.
 *
 * The AudioContext is created synchronously inside the click (before awaiting the mic
 * permission), otherwise Chrome leaves it "suspended" and the level reads 0.
 */
export function useRecorder() {
  const [level, setLevel] = useState(0);
  const streamRef = useRef<MediaStream | null>(null);
  const ctxRef = useRef<AudioContext | null>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const rafRef = useRef<number>(0);
  const cancelledRef = useRef(false);

  const release = useCallback(() => {
    cancelAnimationFrame(rafRef.current);
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    ctxRef.current?.close().catch(() => undefined);
    ctxRef.current = null;
    setLevel(0);
  }, []);

  useEffect(() => release, [release]);

  const stop = useCallback(() => {
    if (recorderRef.current?.state === "recording") recorderRef.current.stop();
  }, []);

  const cancel = useCallback(() => {
    cancelledRef.current = true;
    stop();
    release();
  }, [stop, release]);

  const start = useCallback((): Promise<RecordResult> => {
    cancelledRef.current = false;
    // Must happen synchronously in the user gesture.
    const ctx = new AudioContext();
    ctxRef.current = ctx;
    void ctx.resume();

    return navigator.mediaDevices
      .getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } })
      .then(
        (stream) =>
          new Promise<RecordResult>((resolve) => {
            streamRef.current = stream;
            if (ctx.state === "suspended") void ctx.resume();
            const analyser = ctx.createAnalyser();
            analyser.fftSize = 1024;
            ctx.createMediaStreamSource(stream).connect(analyser);

            const mime = pickMime();
            const recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
            recorderRef.current = recorder;
            const chunks: BlobPart[] = [];
            recorder.ondataavailable = (e) => {
              if (e.data.size) chunks.push(e.data);
            };

            const startedAt = performance.now();
            let noise = 0;
            let noiseSamples = 0;
            let threshold = MIN_THRESHOLD * 2;
            let heardSpeech = false;
            let lastLoud = startedAt;
            let timedOutSilent = false;
            const buf = new Float32Array(analyser.fftSize);

            const tick = () => {
              analyser.getFloatTimeDomainData(buf);
              let sum = 0;
              for (const v of buf) sum += v * v;
              const rms = Math.sqrt(sum / buf.length);
              setLevel(Math.min(1, rms * 15));
              const now = performance.now();
              const elapsed = now - startedAt;

              if (elapsed < CALIBRATE_MS) {
                noise += rms;
                noiseSamples += 1;
              } else {
                if (noiseSamples) {
                  threshold = Math.max(MIN_THRESHOLD, (noise / noiseSamples) * 2.5);
                  noiseSamples = 0;
                }
                if (rms > threshold) {
                  heardSpeech = true;
                  lastLoud = now;
                }
              }

              if (heardSpeech && now - lastLoud > SILENCE_MS) return stop();
              if (elapsed > MAX_MS) return stop();
              if (!heardSpeech && elapsed > NO_SPEECH_MS) {
                timedOutSilent = true;
                return stop();
              }
              rafRef.current = requestAnimationFrame(tick);
            };

            recorder.onstop = () => {
              release();
              if (cancelledRef.current) return resolve({ kind: "cancelled" });
              if (timedOutSilent || !chunks.length) return resolve({ kind: "silence" });
              resolve({ kind: "audio", blob: new Blob(chunks, { type: recorder.mimeType || "audio/webm" }) });
            };
            recorder.start(250);
            rafRef.current = requestAnimationFrame(tick);
          }),
      )
      .catch((err) => {
        release();
        throw err;
      });
  }, [release, stop]);

  return { start, stop, cancel, level };
}
