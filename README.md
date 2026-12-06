# EcoScan

Identify waste items from a photo, or read a utility bill, using a vision LLM. The LLM's answer is then
checked by ordinary code, and anything doubtful is flagged for a human.

```python
from ecoscan import analyze_image, make_backend

backend = make_backend("anthropic")            # or "gemini", "openai", "ollama" (see below)
r = analyze_image("photo.jpg", backend=backend)

if r.kind == "waste":
    for item in r.waste.items:
        print(item.name, item.category, item.disposal, item.confidence)
    print(r.waste.by_category)                 # items and estimated grams per category
elif r.kind == "utility_bill":
    print(r.bill.units_consumed, r.bill.total_amount_due, r.bill.due_date)

if r.needs_review:                             # check this before trusting numbers automatically
    print(r.review_reasons)
```

`r.to_dict()` gives plain JSON. `analyze_image(path, hint="bill")` or `hint="waste"` skips the first LLM call
when you already know what the image is.

## Setup

```bash
pip install -r requirements.txt
```

Pick one LLM:

| Provider | Set up | Notes |
|---|---|---|
| Anthropic (Claude) | `export ANTHROPIC_API_KEY=...` | Default model `claude-sonnet-5-5`. Pass `make_backend("anthropic", "claude-haiku-4-5-20251001")` for a cheaper one. |
| Google Gemini | `export GEMINI_API_KEY=...` and `make_backend("gemini", "<model>")` | Google AI Studio has a free tier; check its current limits and vision-capable model names. |
| Ollama (local, free) | install Ollama, `ollama pull <vision model>`, then `make_backend("ollama", "<model>")` | Nothing leaves your computer. Smaller local models are noticeably less accurate. |
| OpenAI or any OpenAI-compatible server | `make_backend("openai", "<model>")` or `make_backend("openai-compatible", "<model>", base_url=...)` | |

Model names change often, so only the Anthropic default is built in; for the others you must name the model.

Optional: install the Tesseract program so bill numbers get an independent OCR cross-check. Without it the
library still works; that check is skipped.

## How accuracy is improved

**Waste**
- The model lists every item separately, and for each one writes down what it sees (label, resin code, colour,
  texture) before choosing a category. Evidence first, decision second.
- The prompt defines each category with edge cases (drink cartons, greasy pizza boxes, LED vs CFL bulbs,
  loose batteries).
- If any item has confidence below 0.75, a second pass reviews the list and corrects it.
- Output includes disposal stream, recyclability, condition and an estimated mass per item, so the impact
  calculation no longer depends on the user typing a weight.
- Dirty, dark or empty photos set `needs_review` instead of returning a confident wrong label.

**Bills**
- The LLM reads the image directly, so there is no garbled-OCR-text stage. Large bills are also sent as two
  zoomed halves so small print stays readable.
- Code then checks the answer: (current reading - previous reading) x multiplying factor must equal the units,
  dates must be in a sensible order, and the key numbers must appear in a separate Tesseract OCR pass.
- If a check fails, the model is shown which one and re-reads the bill once.
- Values the model cannot read come back as `null` and are listed in `illegible`, never guessed.

## Measure it

Accuracy claims should come from your own photos.

```bash
# folders named by true label: data/plastic/*.jpg, data/glass/*.jpg, ...
python -m ecoscan eval-waste data/ --provider anthropic --csv results.csv
# bills with answer files: bills/a.jpg + bills/a.json
python -m ecoscan eval-bills bills/ --provider anthropic
```

The waste report gives overall accuracy, per-class recall, a confusion table, how many images were flagged
for review, and the accuracy on the ones that were not flagged.

## Command line

```bash
python -m ecoscan scan photo.jpg bill.png
```

## Tests

```bash
python -m pytest
```

The tests use scripted model answers and fake SDK clients, so they need no key or network.

## Limits

- The pipeline logic, the request formats for both SDKs and the OCR cross-check are tested. The library has
  not been run against a live model or real waste photos yet; run `eval-waste` on a labelled set to get real numbers.
- Mass figures are rough typical values, not measurements.
- Photos are sent to the LLM provider. Bills contain names, addresses and account numbers; use Ollama if that
  is a concern, and do not upload other people's bills without permission.
