# toy

A runnable model of the layered-consciousness architecture. Standard library only.

    python3 mind.py --controller fixed --ticks 20          # reflex baseline
    python3 mind.py --controller llm --ticks 10 --model cydonia-24b            # postman, no charter
    python3 mind.py --controller llm --charter --ticks 10 --model cydonia-24b  # postman with values

The LLM path calls a local OpenAI-compatible endpoint (default
`http://127.0.0.1:8080/v1`). Cold model load is ~90s; a warm run is ~20s for 10
ticks. `--base-url` and `--model` override the endpoint.

Drives build pressure, bid for a capacity-limited workspace, and are satisfied when
acted on. The controller decides. `fixed` picks the loudest bid. `llm` asks the
model; with `--charter` the model is given a value layer that outranks the bids.
The self-model error is the gap between what the controller predicted it would
choose and what it chose.

Results of the first three runs: `../RESULTS.md`.
