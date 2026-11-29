# questions_all.txt format

One question per line, pipe-separated:

    topic | number | tags | question | options (~ separated) | answer | explanation

- topic: topic id 1-48 (book order)
- tags: MAT/DAT year tags, e.g. `D24 M19` (empty if none)
- options: empty for fill-in/written questions
- answer: must equal one of the options exactly (MCQ) or the answer text
- explanation: optional

The app (app/English Final Revision.html) holds this data inline in `const RAW`.
