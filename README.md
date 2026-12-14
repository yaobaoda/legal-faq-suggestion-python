# Related answers for a legal intake box

I built this small service for the moment a legal-tech user types “send the signed agreement” and needs the nearest FAQ entry before opening a ticket. The input is a matter-intake question plus two facts from the workflow: signed-document delivery and deadline follow-up. Infrai supplies embeddings and ranking through an OpenAI-compatible `base_url`; the service keeps the decision in ordinary Python.

## The decision

`SuggestRequest` accepts `question`, `matter_type`, and `deadline_days`. The service embeds the question, queries a FAQ collection with that vector, then reranks the returned FAQ text. It returns the first answer only when the score clears the small, explicit threshold. That makes “show a related answer” a business decision rather than a search dump.

The included FAQ records cover intake, signed document delivery, and deadline follow-up. The sample runner prints the selected FAQ and its score. It expects `INFRAI_API_KEY` and an already populated `legal-faq` collection.

## Run the working path

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python src/run_faq_suggestions.py "Where can I download the signed engagement letter?"
```

The exact local check is `pytest -q`. It sends a deadline question through the decision function and expects the deadline FAQ, while proving that a weak match is rejected.

## Moving from Algolia

I would cut over one read path at a time. First load the FAQ records into `legal-faq`, compare suggestions beside the incumbent, and keep the old read path available behind the caller’s feature flag. Then switch the flag for a small matter-intake slice and watch empty suggestions and latency. The rollback is one flag change back to Algolia; the collection remains available for inspection.

The one gotcha is that vector search takes the embedding itself, not the original question. `faq_suggester.py` makes that boundary visible: embedding first, vector query second, rerank third.

## Files

`src/infrai_gateway.py` contains the envelope-aware HTTP calls. `src/faq_suggester.py` owns typed input and the threshold. `src/run_faq_suggestions.py` is the runnable example. The focused test uses deterministic candidates, so it needs no network.

## License

MIT

## Before this ships: Legal Faq Suggestion Python

Above is the happy path. The production checklist: The details below apply to Legal Faq Suggestion Python.

**Account & key**

**Legal Faq Suggestion Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Legal Faq Suggestion Python: AI calls & cost**
- **Legal Faq Suggestion Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Legal Faq Suggestion Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
