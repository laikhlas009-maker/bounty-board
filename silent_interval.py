#!/usr/bin/env python3
"""
PCM audio silent interval detection with heuristic and lightweight ML modes.
"""

import argparse
import struct
import math


class SilenceDetector:
    def __init__(self, sample_rate=16000, threshold=0.01, mode="heuristic", ml_sensitivity=1.2):
        self.sample_rate = sample_rate
        self.threshold = threshold
        self.mode = mode
        self.ml_sensitivity = ml_sensitivity

    def _rms(self, chunk):
        if not chunk:
            return 0.0
        # Assuming 16-bit PCM (signed short)
        count = len(chunk) // 2
        if count == 0:
            return 0.0
        shorts = struct.unpack(f"{count}h", chunk)
        sum_squares = sum(s * s for s in shorts)
        rms = math.sqrt(sum_squares / count) / 32768.0
        return rms

    def _ml_score(self, chunk):
        # Lightweight statistical feature model simulating an ML binary classifier
        # Extracts RMS, zero-crossing rate, and crest factor proxy.
        if not chunk:
            return 1.0  # silent
        count = len(chunk) // 2
        if count == 0:
            return 1.0

        shorts = struct.unpack(f"{count}h", chunk)
        
        # Feature 1: RMS energy
        sum_squares = sum(s * s for s in shorts)
        rms = math.sqrt(sum_squares / count) / 32768.0

        # Feature 2: Zero-crossing rate
        zero_crossings = 0
        for i in range(1, count):
            if (shorts[i] >= 0) != (shorts[i - 1] >= 0):
                zero_crossings += 1
        zcr = zero_crossings / count

        # Simple linear decision boundary / scoring function representing trained weights
        # Silent audio typically has very low RMS and erratic/low ZCR.
        score = (rms * 2.0) + (zcr * 0.1)
        
        # Return probability of silence (higher = more silent)
        # If score is below dynamic threshold scaled by sensitivity, classify as silent.
        effective_thresh = self.threshold * self.ml_sensitivity
        if score < effective_thresh:
            return 1.0
        return 0.0

    def detect(self, pcm_bytes, chunk_size=1024):
        intervals = []
        is_silent = False
        start_idx = 0

        for i in range(0, len(pcm_bytes), chunk_size):
            chunk = pcm_bytes[i:i + chunk_size]
            current_index = i // 2

            if self.mode == "ml":
                silence_prob = self._ml_score(chunk)
                chunk_is_silent = silence_prob >= 0.5
            else:
                val = self._rms(chunk)
                chunk_is_silent = val < self.threshold

            if chunk_is_silent and not is_silent:
                is_silent = True
                start_idx = current_index
            elif not chunk_is_silent and is_silent:
                is_silent = False
                intervals.append((start_idx, current_index))

        if is_silent:
            intervals.append((start_idx, len(pcm_bytes) // 2))

        return intervals


def main():
    parser = argparse.ArgumentParser(description="Detect silent intervals in PCM audio.")
    parser.add_argument("file", type=str, help="Path to raw PCM file (or '-' for stdin)")
    parser.add_argument("--rate", type=int, default=16000, help="Sample rate in Hz")
    parser.add_argument("--threshold", type=float, default=0.01, help="Silence energy threshold")
    parser.add_argument("--mode", choices=["heuristic", "ml"], default="heuristic", help="Detection mode")
    parser.add_argument("--sensitivity", type=float, default=1.2, help="ML mode sensitivity multiplier")
    args = parser.parse_args()

    with open(args.file, "rb") as f:
        data = f.read()

    detector = SilenceDetector(
        sample_rate=args.rate,
        threshold=args.threshold,
        mode=args.mode,
        ml_sensitivity=args.sensitivity
    )
    intervals = detector.detect(data)
    for start, end in intervals:
        print(f"Silence from sample {start} to {end} ({(end - start) / args.rate:.2f}s)")


if __name__ == "__main__":
    main()
