# Medical ASR Benchmark

- **Problem:** Published word error rates rarely show how a recognizer handles medical dictation, or how it behaves under load.
- **Method:** Run 16 systems on the same 34 recordings, score them against one reference protocol, and load-test eight local systems on a single GPU.
- **Main result:** The lowest primary WER was 6.59% on dictation (MAI-Transcribe-2) and 4.22% on podcasts (Azure LLM Speech). Scoring rules alone moved one system from 26.13% to 4.03% on dictation.
- **Try it:** `python3 leaderboard.py` [rebuilds the WER tables](#reproduce-the-wer-results) offline from the recording-level scores.

How accurately do speech recognizers transcribe medical dictation and long-form discussion, and how quickly can they return a complete transcript under load? We evaluated **16 ASR systems** (11 local and 5 cloud) on **34 English recordings** totaling **333.31 minutes per system**. Each system transcribed the same 24 dictations and 10 podcast episodes, yielding 544 recording-level evaluations.

## Latency, throughput and GPU memory

**One RTX 3090 (24 GiB) · 8 local systems · 1–64 concurrent clients · 45,024 timed requests.** Two workloads covered 112 load profiles with zero failed requests. On consultation clips, Parakeet returned a complete transcript in **1.44 s at p95** with 64 clients, processing **364.4 audio seconds per wall-clock second**. MedASR reached **0.39 s at p95**, with a higher consultation word error rate (33.43% versus 7.18%).

### Consultation clips

The load test cycled through 32 predecoded utterances lasting 6–12 s (mean 8.12 s) after model warmup. C1 and C64 mean one and 64 concurrent clients. Latencies are seconds from request submission through the final transcript, including queueing. Throughput is aggregate audio seconds processed per wall-clock second. VRAM is peak sampled memory for the entire GPU. WER comes from the separate 330-utterance PriMock57 accuracy set. [All 56 load profiles](data/load-consultations.csv) · [Accuracy and model load times](data/dictation-and-consultations.csv)

| System | WER | C1 p95 (s) | C64 p50 (s) | C64 p95 (s) | C64 p99 (s) | C64 audio s/s | C64 VRAM (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MedASR | 33.43% | 0.031 | 0.38 | 0.39 | 0.40 | 1,349.6 | 3.30 |
| wav2vec 2.0 base 960h | 39.48% | 0.019 | 0.59 | 0.60 | 0.60 | 873.1 | 9.49 |
| Parakeet TDT 0.6B v3 | 7.18% | 0.146 | 1.42 | 1.44 | 1.44 | 364.4 | 7.74 |
| Nemotron 3.5 (IQ4_NL) | 6.61% | 0.304 | 8.01 | 8.41 | 8.57 | 64.3 | 23.54 |
| Granite Speech 5.0 2B | 9.27% | 1.652 | 9.40 | 9.46 | 9.46 | 55.3 | 7.86 |
| Qwen3-ASR 1.7B | 7.28% | 1.522 | 9.70 | 9.86 | 9.86 | 53.4 | 8.93 |
| Qwen3-ASR 0.6B | 8.06% | 1.468 | 9.34 | 9.90 | 9.90 | 54.8 | 6.61 |
| Whisper large-v3 | 10.53% | 0.505 | 23.66 | 23.91 | 24.10 | 22.0 | 6.98 |

Model startup was timed separately in the accuracy runs. Load time ranged from **2.63 s** for wav2vec 2.0 to **91.58 s** for Nemotron IQ4_NL. The consultation load profiles also report requests per second, mean GPU utilization and observed batch sizes for each concurrency level. [Model load times](data/dictation-and-consultations.csv) · [Load measurements](data/load-consultations.csv)

<details>
<summary>Scaling from 1 to 64 clients and results on podcast clips</summary>

![Consultation p95 completion latency by system at seven concurrency levels](figures/consultation-latency.png)

[Throughput curve](figures/consultation-throughput.png) · [GPU memory curve](figures/consultation-memory.png)

The second workload used the same timing protocol on 32 eight-second excerpts from ten Core IM episodes. [All 56 podcast load profiles](data/load-podcasts.csv) · [Podcast latency and throughput curves](figures/podcast-load.png)

| System | C1 p95 (s) | C64 p50 (s) | C64 p95 (s) | C64 p99 (s) | C64 req/s | C64 audio s/s | C64 VRAM (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MedASR | 0.036 | 0.33 | 0.34 | 0.34 | 193.6 | 1,548.6 | 3.63 |
| wav2vec 2.0 base 960h | 0.019 | 0.49 | 0.50 | 0.50 | 131.0 | 1,048.3 | 5.70 |
| Parakeet TDT 0.6B v3 | 0.159 | 1.27 | 1.29 | 1.29 | 50.3 | 402.7 | 6.41 |
| Nemotron 3.5 (IQ4_NL) | 0.300 | 9.11 | 9.42 | 9.61 | 7.0 | 55.7 | 23.28 |
| Granite Speech 5.0 2B | 1.561 | 7.28 | 7.35 | 7.35 | 8.8 | 70.3 | 7.69 |
| Qwen3-ASR 1.7B | 1.445 | 7.67 | 7.87 | 7.87 | 8.3 | 66.3 | 8.01 |
| Qwen3-ASR 0.6B | 1.404 | 7.33 | 7.42 | 7.42 | 8.7 | 69.7 | 5.29 |
| Whisper large-v3 | 0.597 | 28.61 | 29.62 | 29.67 | 2.2 | 17.7 | 7.26 |

</details>

## What changed the result?

**The choice of reference matters.** In Med-Dictate, a speaker may say “new paragraph” and a service may insert a paragraph break. The verbatim score counts the missing words. Azure LLM Speech scored 26.13% word error rate (WER) against the spoken reference and 4.03% under symmetric command, formatting and discourse normalization. VibeVoice scored 16.11% and 3.42%, respectively. The 10.03-point primary gap narrowed to 0.61 points under the diagnostic rules. The paired 95% interval for that diagnostic difference included zero. [Paired comparisons](data/paired-wer.csv)

**Context helped on dictation.** In a separate WhisperX / Whisper large-v3-turbo experiment, conditioning later chunks on the first chunk’s transcript reduced dictation WER from 8.86% to 5.57%. The paired difference was −3.28 percentage points (95% interval −5.24 to −1.40). On the ten podcast episodes, WER moved from 4.80% to 4.90% and the interval included zero. All strategies used the same 748 voice-activity segments. [Context results](data/whisperx-context.csv) · [Paired intervals](data/whisperx-paired.csv)

## Accuracy and transcription time by system

The four accuracy columns report word error rate. **Primary** measures agreement with the normalized reference. **Diagnostic** also standardizes formatting and selected discourse expressions on both sides and removes spoken formatting commands on dictation. Each cell pools errors and reference words across the corpus. Systems are ordered by primary podcast WER. [Recording-level counts](data/recording-scores.csv) · [Term occurrence recall and corpus totals](data/accuracy.csv)

**Total time** sums the recorded transcription times across all 333.31 audio minutes. **Real-time factor (RTF)** divides that time by audio duration. An RTF of 0.10 means one minute of processing per ten minutes of audio. Local timings exclude model loading and file decoding. Cloud timings include upload, network, queueing and service processing. The Azure run overlapped with a model download, and VibeVoice generated additional speaker and timestamp output. Per-recording latency percentiles reflect one pass over 24 dictations or ten episodes. [Elapsed time, RTF and p50/p95/p99 by corpus](data/recording-timings.csv)

| System | Dictation primary | Dictation diagnostic | Podcast primary | Podcast diagnostic | Total time (min) | Overall RTF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Azure LLM Speech | 26.13% | 4.03% | 4.22% | 3.70% | 5.30 | 0.0159 |
| MAI-Transcribe-2 | 6.59% | 2.70% | 4.34% | 3.77% | 1.10 | 0.0033 |
| AssemblyAI Universal-3.5 Pro (medical) | 24.94% | 4.21% | 4.34% | 3.75% | 7.77 | 0.0233 |
| ElevenLabs Scribe v2 Medical | 14.48% | 4.62% | 4.36% | 3.61% | 3.67 | 0.0110 |
| GPT Transcribe | 21.72% | 2.29% | 4.37% | 3.81% | 7.32 | 0.0220 |
| Whisper large-v3 | 8.24% | 4.75% | 4.46% | 3.94% | 14.75 | 0.0442 |
| Whisper large-v3-turbo | 7.97% | 4.05% | 4.49% | 3.96% | 3.90 | 0.0117 |
| VibeVoice-ASR | 16.11% | 3.42% | 4.82% | 4.20% | 54.43 | 0.1633 |
| Nemotron 3.5 Transcribe 30B-A4B | 16.96% | 3.03% | 5.15% | 4.45% | 7.80 | 0.0234 |
| Qwen3-ASR 1.7B | 12.26% | 4.26% | 5.45% | 4.88% | 13.83 | 0.0415 |
| Granite Speech 5.0 2B | 11.98% | 6.49% | 6.15% | 5.62% | 14.47 | 0.0434 |
| Parakeet TDT 0.6B v3 | 10.28% | 6.58% | 6.47% | 5.95% | 1.63 | 0.0049 |
| Medical-Whisper large-v3 | 8.41% | 6.79% | 6.60% | 5.78% | 14.48 | 0.0434 |
| Qwen3-ASR 0.6B | 8.31% | 6.75% | 6.87% | 6.22% | 13.48 | 0.0404 |
| MedASR | 16.89% | 6.43% | 19.06% | 18.15% | 0.37 | 0.0011 |
| wav2vec 2.0 base 960h | 35.29% | 42.51% | 27.19% | 26.48% | 0.47 | 0.0014 |

Core IM uses publisher-edited transcripts. Small differences can reflect editorial choices. For example, the paired 95% interval for Azure LLM Speech minus MAI-Transcribe-2 on podcast WER was −0.38 to +0.14 percentage points. [Methods and interpretation](METHODS.md)

## Reproduce the WER results

Run from this directory with Python 3. The command rebuilds all 32 pairs of scores from the 544 recording-level rows, checks coverage against the corpus manifest and compares the results with the archived summaries. It runs offline using the standard library.

```bash
python3 leaderboard.py
```

To score another system on either corpus, install the scoring dependencies and supply one JSON object per recording with `id`, `reference` and `hypothesis` strings. Use an empty hypothesis for a system that returned no text. The scorer checks the recording IDs and hashes of both normalized references before reporting WER. [Recording sources and preparation](METHODS.md#scoring-a-new-system)

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python score.py med-dictate predictions.jsonl
```

## Companion experiments

| Question | Experiment and result |
| --- | --- |
| Does a medical vocabulary prompt improve recognition? | Ten systems transcribed 24 dictations under four prompt conditions. An oracle list derived from each reference improved net term matches for all ten systems. Content-normalized WER improved for six and worsened for four. [Hotword experiment](data/hotwords.csv) |
| What happens when there is no speech? | Eight systems received 80 negative inputs and four speech controls each. Parakeet and Nemotron returned empty transcripts on all 80 negatives. Whisper large-v3 returned empty transcripts on five. All eight systems returned text on all four speech controls. [Non-speech results](data/non-speech.csv) |
| What can go wrong with parallel decoding? | With eight streams in the tested native WhisperX interleaved-context configuration, dictation WER reached 101.75%, versus 8.86% with interleaving off. Repeated insertions can push WER above 100%. [Stream sweep](data/whisperx-interleaved.csv) |
