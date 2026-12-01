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

## The question

If a mind learns what matters from its own experience, does it end up caring about several
things, or does one want take over?

| Outcome | What happens |
|---|---|
| Tyranny | One want wins, gets valued more for winning, and crowds out everything else. |
| Chaos | Nothing settles. The values drift and never steer anything. |
| Character | A few things matter, held in a recognisable order that can still shift. |

Nietzsche described the self as "a society constructed out of drives and affects" and asked
how such a society avoids being ruled by one tyrant. Freud wrote about compulsion, the pull
to repeat one thing until it's all that's left. `PHILOSOPHY.md` follows both through.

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
- **The postman doesn't beat a simple rule.** Always attending to the loudest need leaves
  the being better off than following its learned values: wellbeing 0.69 against 0.52 over
  ten simulation runs. The postman learns its values from what it attends to and attends to
  what it values, so it can talk itself into a corner. The character comes from the cap.

## Limits

- These come from a 135-million-parameter model and a simulation, over five or ten runs.
- Nothing here claims the being feels anything. It's an account of what a mind does: how
  wants compete, how values form, and how a mind models itself and gets itself wrong.
- Corrections are kept in the record, not edited away. See `PROGRESS.md` and section 7 of
  `ARCHITECTURE.md`.

## Repository

| Path | What's there |
|---|---|
| `ARCHITECTURE.md` | The design as a paper, with equations and eight tested predictions. |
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
