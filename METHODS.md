# Evaluation protocol

## Recording sets

| Corpus | Accuracy unit | Audio per system | Reference |
| --- | --- | ---: | --- |
| Corti Med-Dictate | All 24 recordings in the English test split | 65.81 min | Verbatim `transcription` field, including spoken formatting commands |
| Core IM | Ten complete trimmed episodes | 267.50 min | Publisher's transcript of the corresponding discussion |

Core IM selection used the ten newest eligible articles at collection on November 4, 2026. Each needed a standalone MP3 and an official transcript. The preparation step matched discussion boundaries to the audio, removed intros, trailing material and identified mid-roll ads, and removed corresponding unspoken headings and speaker labels from the reference. Word timestamps helped locate cuts. The publisher supplied the words used for scoring. Each recording has an ID, source URL, duration and prepared WAV hash. Podcast entries also record the original MP3 hash and the retained source intervals. [Corpus manifest](data/corpus.json)

## Main comparison

The November 2026 comparison accumulated runs in stages. The published table reuses the original transcripts for earlier systems. Local systems ran on one NVIDIA RTX 3090 (24 GiB). The cloud runs used consecutive lossless audio chunks, reassembled in chronological order for scoring against each complete recording. For the VibeVoice and Azure extension, both systems received the same 56 chunks across the 34 recordings. Each system used its own decoder and preprocessing. The comparison measures the resulting transcription pipeline. Network and service time make cloud elapsed time unsuitable as a direct measure of GPU speed. [System identifiers and checkpoint revisions](data/systems.json)

**Primary WER** pools substitutions, deletions and insertions across recordings and divides by the total normalized reference word count. A long episode therefore contributes more words than a short dictation. Both sides use the frozen Whisper English normalizer. Core IM additionally applies Unicode NFKC, canonicalizes apostrophes and preserves content inside bracket delimiters. The denominators are 8,897 words for dictation and 47,903 for podcasts. [Frozen normalizer revision](whisper_normalizer/SOURCE.json)

**Diagnostic WER** realigns the texts after symmetric changes to unit spellings, abbreviations, compound words and a fixed list of discourse expressions. On Med-Dictate it also retains bracketed content and removes selected spoken punctuation and layout commands. The denominator changes under these rules. A fall in diagnostic WER shows sensitivity to transcript conventions. It does not measure a change in the underlying audio prediction. [Exact diagnostic rules](diagnostic_rules.py) · [Scorer](score.py)

**Medical-term occurrence recall** counts each eligible reference occurrence and asks whether its full phrase matched at the aligned location. The same phrase can contribute several occurrences within a recording. This metric covers the source annotations or frozen phrase list. Dosage, negation and clinical consequences require separate evaluation. [Counts and rates](data/accuracy.csv)

**Paired uncertainty** uses the whole recording as the resampling unit. The VibeVoice and Azure comparison uses 20,000 paired bootstrap draws with seed 20261104. Its CSV expresses model A minus model B and both interval endpoints in **percentage points**. The WhisperX context comparison uses 5,000 draws with seed 20261110. Its CSV expresses differences and intervals as **fractions**. A small podcast sample and publisher edits limit what close scores establish. [Main comparisons](data/paired-wer.csv) · [WhisperX comparisons](data/whisperx-paired.csv)

## Scoring a new system

1. Obtain the source recordings and references. For Med-Dictate, use the English test parquet at the pinned revision, prefix each source ID with `meddictate-`, and take the verbatim `transcription` field. The benchmark decoded embedded audio, averaged channels, resampled to 16 kHz where needed and wrote mono PCM16 WAV. [Med-Dictate snapshot](https://huggingface.co/datasets/corti/med-dictate/tree/2a840558d221b4f306c52419d58f93270ea599bb)
2. For Core IM, open each episode URL in the manifest. Use the original MP3 hash to identify the audio snapshot. Podcast ads can change on subsequent downloads. Concatenate the listed intervals in order and export mono 16 kHz PCM16. Save the publisher's episode HTML locally and run `python3 core_reference.py RECORDING_ID episode.html reference.txt` to reconstruct its reference and check the file hash. [Episode sources, boundaries and checksums](data/corpus.json)
3. Run the system under test on the recordings without providing the references as prompts. For each recording, save one JSON line with the manifest ID, full reference and full hypothesis. Keep the two corpora in separate files. Example schema with illustrative values:

   ```json
   {"id":"meddictate-sample_1","reference":"<full source transcription>","hypothesis":"<system output>"}
   ```

4. Run `python score.py med-dictate predictions.jsonl` or `python score.py core-im-podcast predictions.jsonl`. The output gives separate error counts, word counts and WER fractions for both scoring rules. The published recording-level counts also support offline analysis without obtaining the audio. [Offline leaderboard](leaderboard.py)

## Companion protocols

- **Short-clip accuracy and performance.** The original eight-system accuracy study paired the 24 dictations with 330 fixed 5–25 second utterances drawn from isolated speaker channels in PriMock57. The load test reused 32 short consultation utterances, then a separate workload of 32 eight-second Core IM excerpts. Each of seven closed-loop client counts was tested per system and workload on the RTX 3090. At each level the runner completed whole corpus cycles, at least 64 requests, at least four requests per client and at least ten seconds of measured work. Latency includes queueing and model processing. Load and warmup are outside the timed interval. The two workloads contributed 21,632 and 23,392 timed requests, respectively. [PriMock57 source](https://github.com/babylonhealth/primock57/tree/cd2ac707ad03cb4d2531f4ec6b90c659bf4357c5) · [Accuracy summary](data/dictation-and-consultations.csv)
- **Non-speech.** Each system saw 56 synthetic silence or noise inputs, 24 labeled environmental recordings from ESC-50, and four real speech controls. A negative passed when the transcript was empty after trimming whitespace. Environmental labels provide weaker evidence of speech absence than constructed silence. [Results by input type](data/non-speech.csv)
- **Hotwords.** Ten systems received four prompt conditions on Med-Dictate: no list, a domain list constructed from other recordings, a reference-derived oracle list, and distractors. Each paired summary compares a prompt condition with its baseline. The oracle measures what happens when relevant vocabulary is known in advance. [Results by condition](data/hotwords.csv)
- **WhisperX context.** A fixed Whisper large-v3-turbo checkpoint, FP16 decoding, greedy generation and frozen Silero VAD intervals isolated the effect of text context. Four parallel strategies and a rolling sequential baseline produced 170 transcripts on the 34 recordings. A separate native interleaving experiment varied batch/stream count. Its timings include feature extraction and model work and exclude file I/O and the reused VAD. [Context results](data/whisperx-context.csv) · [Interleaving results](data/whisperx-interleaved.csv)

## Source attribution

Corti supplied Med-Dictate, Core IM published the podcast recordings and editorial transcripts, Babylon Health published PriMock57, and Karol J. Piczak published ESC-50. Audio and transcripts can be obtained from their respective publishers. The release includes numerical results, reference preparation and scoring code. The vendored OpenAI Whisper normalizer includes its upstream MIT license. [ESC-50](https://github.com/karolpiczak/ESC-50) · [Whisper license](whisper_normalizer/LICENSE)
