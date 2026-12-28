import math

def find_silent_intervals(pcm_data, threshold_db=-40.0, min_duration_ms=500, sample_rate=44100):
    """
    Detect silent intervals in raw PCM audio data.
    
    :param pcm_data: list or iterable of integer/float PCM samples (or bytes depending on format, assuming list/array of amplitudes)
    :param threshold_db: dB threshold below which audio is considered silent
    :param min_duration_ms: Minimum duration in milliseconds for an interval to be considered silent
    :param sample_rate: Audio sample rate in Hz
    :return: list of tuples (start_sec, end_sec)
    """
    if not pcm_data:
        return []

    # Calculate threshold amplitude from dB
    # dB = 20 * log10(amp / max_amp)
    max_amp = 32768.0  # Assuming 16-bit PCM standard
    threshold_amp = max_amp * (10.0 ** (threshold_db / 20.0))

    min_samples = int((min_duration_ms / 1000.0) * sample_rate)
    
    silent_intervals = []
    in_silence = False
    start_sample = 0

    for i, sample in enumerate(pcm_data):
        abs_sample = abs(sample)
        is_silent = abs_sample < threshold_amp

        if is_silent and not in_silence:
            in_silence = True
            start_sample = i
        elif not is_silent and in_silence:
            in_silence = False
            duration = i - start_sample
            if duration >= min_samples:
                silent_intervals.append((start_sample / sample_rate, i / sample_rate))

    # Check if silence extends to the end
    if in_silence:
        duration = len(pcm_data) - start_sample
        if duration >= min_samples:
            silent_intervals.append((start_sample / sample_rate, len(pcm_data) / sample_rate))

    return silent_intervals
