# mind-model

Just after midnight on 1 December 2026, I described a picture to Claude. A crowded
intersection, cars pushing in from every side, and a postman standing in the middle
directing the traffic.

The cars were the things a mind wants: to eat, to rest, to get away from danger, to finish
the job, to stay healthy, to tell the truth. They all want through at once and only one can
go. The postman was my guess at what consciousness is. It isn't where the wants come from;
it's whatever decides which one gets the road right now.

I asked for it at master's-paper level, and for "a proof of consciousness, saved or
something". Then I asked Claude to keep working without me prompting each step. By 4:35
that morning there was an architecture, a simulation, and a small language model learning
from its own experience. Claude wrote the code, ran the experiments and drafted most of
these documents. I set the question, and I've kept pushing on it since.

It isn't a proof of consciousness. I should have known that at quarter past midnight.

What it is, is a working model of one idea. The postman doesn't follow a rulebook. It goes
by what it values, and it learns those values from what happens to it, so after each choice it
notices whether things got better or worse, and cares a little more or a little less about
what it just picked. Nobody installs the values. They grow.

That raises the question the project hangs on. If a mind learns what matters from its own
experience, does it end up caring about several things, or does one want take over?

There are two ways to fail. One want can win, get valued more for winning, and win again
until nothing else gets a hearing - an obsession, more or less. Or nothing ever settles and
the values drift for good. Between them sits what I'd call character: a few things that
matter, held in an order you'd recognise, that can still shift.

None of this is a new worry. Nietzsche described the self as "a society constructed out of
drives and affects" and asked how such a society avoids being ruled by one tyrant. Freud
wrote about compulsion, the pull to repeat one thing until it's all that's left.

The being exists twice: once as plain arithmetic, where each want is a number that builds up
like hunger through the day, and once with a small AI model in the postman's place, where
the values are the model's own leanings: ask it to finish "I value…" and see how likely it
is to say fear, hunger, rest, work, health or honesty. One number tracks how many values are
still in play: high means several are alive, and zero means one want has taken everything.

So what kept the values plural?

A cap. When the total strength of the being's values is held fixed, caring more about one
thing means caring less about the others, and the values stay spread. Take the cap away and
they collapse onto one want, on all five runs. Everything else added along the way mattered
far less, including the fixes the project's own history counted as breakthroughs.

And the postman? A mind that simply attends to its loudest need ends up better off than one
steered by its learned values: wellbeing of 0.69 against 0.52, across ten runs of the
simulation. The postman learns its values from what it attends to, then attends to what it
values, so it can talk itself into a corner. Whatever character the being has comes from the
cap.

These findings come from a 135-million-parameter model and a simulation, over five or ten
runs each. A later review also caught real mistakes: the simulation's postman had a
temperature setting that changed nothing it did, and several of the papers the project
cited were mistitled, misattributed or, in one case, the wrong paper. Both are fixed and
written up in the record.

Nothing here says the being feels anything. It's an account of what a mind does: how wants
compete, how one gets attended to, how values form, and how a mind models itself and gets
itself wrong. Whether there's something it's like to be that system is left open on
purpose.

If the picture holds, the traffic doesn't keep moving because the postman is wise. It keeps
moving because no one car is allowed the whole road.

## Reading further

- `PHILOSOPHY.md`: the project in Nietzsche's and Freud's terms.
- `ARCHITECTURE.md`: the design as a paper, with eight predictions and how each one fared.
- `sources/`: one note per paper the model draws on, each checked against the original.
- `BRIEF.md`: the idea as I first described it.
- `RESULTS.md` and `PROGRESS.md`: the working record in the order it happened, failures
  included.

## Running it

    /usr/bin/python3 toy/sim.py                          # the arithmetic version, a few seconds
    pip install -r toy/requirements.txt
    python toy/model.py --ticks 80                       # the language-model version
    python toy/model.py --ticks 80 --seeds 5 --no-norm   # the same, with the cap removed

`toy/README.md` has the details.

## Licence

MIT. See `LICENSE`.
