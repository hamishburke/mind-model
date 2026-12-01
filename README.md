# mind-model

A working model of a mind as a set of competing wants, steered by values it learns from
its own experience.

## The idea

Picture a crowded intersection with cars pushing in from every side, and a postman in the
middle directing the traffic.

- **The cars** are the things a mind wants: to eat, to rest, to get away from danger, to
  finish the job, to stay healthy, to tell the truth. They all want through at once, and
  only one can go.
- **The postman** is the model of consciousness. It doesn't create the wants. It decides
  which one gets the road right now.
- **The postman's values** aren't installed. After each choice it notices whether things
  got better or worse, and cares a little more or less about what it just picked.

"Better" has a fixed, narrow meaning. Each want has a pressure from 0 (satisfied) to 1
(urgent), and the being's wellbeing is 1 minus the average pressure. A choice counts as
better if wellbeing afterwards is above its recent average. So every want counts equally,
and the yardstick is relative and hand-written: the values are learned, but what they're
learned against isn't.

## The question

If a mind learns what matters from its own experience, does it end up caring about several
things, or does one want take over?

| Outcome | What happens |
|---|---|
| Tyranny | One want wins, gets valued more for winning, and crowds out everything else. |
| Chaos | Nothing settles. The values drift and never steer anything. |
| Character | A few things matter, held in a recognisable order that can still shift. |

Nietzsche proposed treating the soul as "a society constructed out of drives and affects",
and observed that "every drive wants to be master" of the others. Freud wrote about a
compulsion to repeat that overrides the pursuit of pleasure. `PHILOSOPHY.md` maps both onto
the model, and says where the mapping breaks.

## How it's tested

The same being is built twice:

- **A simulation** (`toy/sim.py`). Each want is a number that builds up over time, like
  hunger through the day.
- **A language model** (`toy/model.py`). A small AI model takes the postman's place, and its
  values are its own leanings: how likely it is to finish "I value…" with fear, hunger,
  rest, work, health or honesty.

One number tracks how many values are still in play. High means several are alive; zero
means one want has taken everything.

## Findings

- **A cap on the values keeps them plural.** When the total strength of the values is held
  fixed, caring more about one thing means caring less about the others. Without the cap
  the values collapse onto one want on all five runs. Every other mechanism mattered far
  less ([toy/ABLATION.md](toy/ABLATION.md)).
- **The postman doesn't beat a simple rule.** A rule that always attends to the loudest
  need scores better on wellbeing: 0.69 against 0.52 over ten simulation runs. That on its
  own is a rigged contest, since the rule directly minimises the pressure wellbeing is
  made of. So the postman was also scored on something it should be good at: looking
  after the slow wants, health and honesty. It does worse there too. It leaves them unmet
  for 53 ticks at a stretch against the rule's 23, and it's the only controller that lets
  a want reach crisis. Its values favour the wants it chose early, and hold the slow ones
  down. The plurality comes from the cap, not the postman.

## Limits

- These come from a 135-million-parameter model and a simulation, over five or ten runs.
- The measure tracks how spread out the values are, not whether they're ordered. It can
  tell tyranny from the other outcomes, but not character from a crowd that values
  everything equally.
- Nothing here claims the being feels anything. It's an account of what a mind does: how
  wants compete, how values form, and how a mind models itself and gets itself wrong.
- Corrections are kept in the record, not edited away. See `PROGRESS.md` and section 7 of
  `ARCHITECTURE.md`.

## Repository

| Path | What's there |
|---|---|
| `ARCHITECTURE.md` | The design as a paper, with equations and nine tested predictions. |
| `PHILOSOPHY.md` | The project in Nietzsche's and Freud's terms. |
| `sources/` | One note per paper the model draws on, each checked against the original. |
| `toy/` | The simulation, the language-model being, and the ablation. |
| `RESULTS.md` | The run-by-run record of the language model. |
| `PROGRESS.md` | The working log, in order. |
| `BRIEF.md` | The original brief. |

## Running it

```bash
/usr/bin/python3 toy/sim.py                          # the simulation, a few seconds
/usr/bin/python3 toy/sim.py --check                  # fails if a recorded result no longer holds

pip install -r toy/requirements.txt
python toy/model.py --ticks 80                       # the language-model being
python toy/model.py --ticks 80 --seeds 5 --no-norm   # the same, with the cap removed
```

`toy/README.md` has the details.

## Licence

MIT. See `LICENSE`.
