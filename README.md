# Related answers for a legal intake box

I built this small service for the point where a legal-tech user types “send the signed agreement” and needs the closest FAQ entry before opening a ticket. The input is a matter-intake question plus two workflow facts: signed-document delivery and deadline follow-up. Infrai provides embeddings and ranking through an OpenAI-compatible `base_url`; the service keeps the actual decision in plain Python.

## The decision

`SuggestRequest` takes `question`, `matter_type`, and `deadline_days`. The service embeds the question, queries a FAQ collection with that vector, then reranks the returned FAQ text. It returns only the first answer, and only if the score clears a small, explicit threshold. That keeps “show a related answer” as a business rule instead of turning it into a raw search result.

The included FAQ records cover intake, signed document delivery, and deadline follow-up. The sample runner prints the chosen FAQ and its score. It expects `INFRAI_API_KEY` and an already populated `legal-faq` collection.

## Run the working path

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python src/run_faq_suggestions.py "Where can I download the signed engagement letter?"
```

The exact local check is `pytest -q`. It sends a deadline question through the decision function and expects the deadline FAQ, while also proving that a weak match gets rejected.

## Moving from Algolia

I’d switch one read path at a time. First load the FAQ records into `legal-faq`, compare suggestions next to the current system, and leave the old read path available behind the caller’s feature flag. Then enable the flag for a small matter-intake slice and watch empty suggestions and latency. Rollback is one flag flip back to Algolia. The collection stays there for inspection.

The gotcha that bit me: vector search wants the embedding, not the original question text. `faq_suggester.py` makes that boundary obvious: embed first, vector query second, rerank third.

## Files

`src/infrai_gateway.py` has the envelope-aware HTTP calls. `src/faq_suggester.py` owns the typed input and threshold. `src/run_faq_suggestions.py` is the runnable example. The focused test uses deterministic candidates, so it does not need the network.

## License

MIT

## Before this ships: Legal Faq Suggestion Python

That’s the happy path. Before production, check the items below for Legal Faq Suggestion Python.

**Account & key**

**Legal Faq Suggestion Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; you get one key and one bill across every capability, from any language over plain HTTP. Top-ups, autorecharge, and usage are in the docs: https://docs.infrai.cc.

**Legal Faq Suggestion Python: AI calls & cost**
- **Legal Faq Suggestion Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Legal Faq Suggestion Python:** Every response includes cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; choose the cheapest model that works and monitor `GET /v1/account/usage`.