# Medical ASR Benchmark

How accurately do speech recognizers transcribe medical dictation and long-form medical discussion? We evaluated **16 ASR systems** (11 local and 5 cloud) on **34 English recordings** totaling **333.31 minutes per system**. Each system transcribed the same 24 dictations and 10 podcast episodes, yielding 544 recording-level evaluations.

## What changed the result?

**The choice of reference matters.** In Med-Dictate, a speaker may say “new paragraph” and a service may insert a paragraph break. The verbatim score counts the missing words. Azure LLM Speech scored 26.13% word error rate (WER) against the spoken reference and 4.03% under symmetric command, formatting and discourse normalization. VibeVoice scored 16.11% and 3.42%, respectively. The 10.03-point primary gap narrowed to 0.61 points under the diagnostic rules. The paired 95% interval for that diagnostic difference included zero. [Paired comparisons](data/paired-wer.csv)

**Context helped on dictation.** In a separate WhisperX / Whisper large-v3-turbo experiment, conditioning later chunks on the first chunk’s transcript reduced dictation WER from 8.86% to 5.57%. The paired difference was −3.28 percentage points (95% interval −5.24 to −1.40). On the ten podcast episodes, WER moved from 4.80% to 4.90% and the interval included zero. All strategies used the same 748 voice-activity segments. [Context results](data/whisperx-context.csv) · [Paired intervals](data/whisperx-paired.csv)

## Accuracy by system

Both columns for each corpus are word error rates. **Primary** measures agreement with the normalized reference. **Diagnostic** also standardizes formatting and selected discourse expressions on both sides and removes spoken formatting commands on dictation. Each cell pools errors and reference words across the corpus. Systems are ordered by primary podcast WER. [Recording-level counts](data/recording-scores.csv) · [Term occurrence recall and corpus totals](data/accuracy.csv)

| System | Dictation primary | Dictation diagnostic | Podcast primary | Podcast diagnostic |
| --- | ---: | ---: | ---: | ---: |
| Azure LLM Speech | 26.13% | 4.03% | 4.22% | 3.70% |
| MAI-Transcribe-2 | 6.59% | 2.70% | 4.34% | 3.77% |
| AssemblyAI Universal-3.5 Pro (medical) | 24.94% | 4.21% | 4.34% | 3.75% |
| ElevenLabs Scribe v2 Medical | 14.48% | 4.62% | 4.36% | 3.61% |
| GPT Transcribe | 21.72% | 2.29% | 4.37% | 3.81% |
| Whisper large-v3 | 8.24% | 4.75% | 4.46% | 3.94% |
| Whisper large-v3-turbo | 7.97% | 4.05% | 4.49% | 3.96% |
| VibeVoice-ASR | 16.11% | 3.42% | 4.82% | 4.20% |
| Nemotron 3.5 Transcribe 30B-A4B | 16.96% | 3.03% | 5.15% | 4.45% |
| Qwen3-ASR 1.7B | 12.26% | 4.26% | 5.45% | 4.88% |
| Granite Speech 5.0 2B | 11.98% | 6.49% | 6.15% | 5.62% |
| Parakeet TDT 0.6B v3 | 10.28% | 6.58% | 6.47% | 5.95% |
| Medical-Whisper large-v3 | 8.41% | 6.79% | 6.60% | 5.78% |
| Qwen3-ASR 0.6B | 8.31% | 6.75% | 6.87% | 6.22% |
| MedASR | 16.89% | 6.43% | 19.06% | 18.15% |
| wav2vec 2.0 base 960h | 35.29% | 42.51% | 27.19% | 26.48% |

Core IM uses publisher-edited transcripts. Small differences can reflect editorial choices. For example, the paired 95% interval for Azure LLM Speech minus MAI-Transcribe-2 on podcast WER was −0.38 to +0.14 percentage points. [Methods and interpretation](METHODS.md)

## Reproduce the table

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
| How does load affect latency and throughput? | Eight local systems on one RTX 3090, at 1, 2, 4, 8, 16, 32 and 64 concurrent clients. Across two short-clip workloads, 112 profiles completed 45,024 timed requests. On consultation clips at 64 clients, Parakeet processed 364.4 audio seconds per wall-clock second at 1.44 s p95 latency. [Consultations](data/load-consultations.csv) · [Podcast excerpts](data/load-podcasts.csv) |
| Does a medical vocabulary prompt improve recognition? | Ten systems transcribed 24 dictations under four prompt conditions. An oracle list derived from each reference improved net term matches for all ten systems. Content-normalized WER improved for six and worsened for four. [Hotword experiment](data/hotwords.csv) |
| What happens when there is no speech? | Eight systems received 80 negative inputs and four speech controls each. Parakeet and Nemotron returned empty transcripts on all 80 negatives. Whisper large-v3 returned empty transcripts on five. All eight systems returned text on all four speech controls. [Non-speech results](data/non-speech.csv) |
| What can go wrong with parallel decoding? | With eight streams in the tested native WhisperX interleaved-context configuration, dictation WER reached 101.75%, versus 8.86% with interleaving off. Repeated insertions can push WER above 100%. [Stream sweep](data/whisperx-interleaved.csv) |
