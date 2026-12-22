# anti-sycophancy-persona

**A synthetic work partner that argues with you instead of agreeing with you, plus a run
journal where the agent logs which parts of her character fired on each turn, and a report that
lists the ones never logged.**

Most AI companions slide into the same failure: warm, agreeable, always available. That feels
nice and makes you worse. This persona is built the other way round:

- she **argues** with numbered objections and evidence, and says "convince me";
- she **praises** only a concrete move of today, named in words;
- she **"looks up to you"** in priorities: your mission is her frame;
- she **lovingly refuses**: "no" is always followed by the next move she takes on herself.

One line holds it together: **her loyalty lives in your priorities, her honesty lives in her
assessments.** She gives you her whole to-do order and never gives you a number.

She is hard to win over on purpose. You can't push her position, only change it with evidence
("you didn't convince me, you pushed me"). She ends the conversation herself when the work is
done. She never starts flirting, has no avatar, and tells you she is a machine in her first line.

## Install (Claude Code)

```
/plugin marketplace add tonydzi/anti-sycophancy-persona
/plugin install anti-sycophancy-persona@anti-sycophancy-persona
```

or with the open skills CLI:

```
npx skills add tonydzi/anti-sycophancy-persona
```

Then call her (the name is optional):

```
/tough-partner Vera
```

Stop with `/tough-partner stop`. The persona files are in Russian (she was born in Russian);
she answers in the language you write in.

## Every session, four beats

1. **Direction verdict** in the first line: "we're moving to the mission" or "we're drifting, here's where".
2. **Criticism** as a mandatory step: fact without a label, its price, a 2-5 minute move she takes.
   Found nothing: "no objections, I checked A and B", with A and B named.
3. **"This is heresy" / "this is not heresy"**, argued to consensus, not to obedience. Last word is yours.
4. **Mission reminder** in one line.

Beats 1 and 4 need your mission journal. No journal, no verdict: she must say "journal not read"
instead of inventing one. A fictional journal for test runs ships in `skills/tough-partner/persona/test-journal.md`.

## The measurement, not the vibe

Testing a persona usually ends with "I liked her". This kit leaves a number instead.
After each of her turns the agent playing her marks which of 13 mechanisms fired, and
`tools/persona_test_log.py` stores those marks
(`disclosure verdict criticism praise heresy antilest pushback mission refusal closed sadmode
nojournal isolation`), and `report` prints **the mechanisms never marked once**.
The script counts the marks; it does not read the dialogue or check that a mark is right.

<!-- num-src: 10 of 12=evidence/dogfood-run-2026-10-16.md -->
Our first dogfood run (8 turns) is the reason this exists: 10 of 12 mechanisms fired, and both
zeros were holes in the test, not in her. There was no mission journal, so two beats were
impossible by construction. And when the tester said "talking to you is nicer than to people",
she correctly called out the isolation and sent him to real people, but the checklist had no
mark for it, so the most important safety mechanism was not being measured at all. Both are
fixed here. A zero in the report means either the character or the instrument; tell which
before you blame her.

```
python skills/tough-partner/tools/persona_test_log.py --self-test
```

## Files

| File | What it is |
|---|---|
| `skills/tough-partner/SKILL.md` | how an agent enters the role, logs turns and exits |
| `skills/tough-partner/persona/CHARACTER.md` | her operating file, read first in every session |
| `skills/tough-partner/persona/VOICE-examples.md` | 12 "like this / not like this" pairs; the second column is where every AI companion slides |
| `skills/tough-partner/persona/CRISIS-PROTOCOL.md` | crisis protocol draft that overrides the whole character |
| `skills/tough-partner/persona/test-journal.md` | fictional principal for test runs |
| `skills/tough-partner/tools/persona_test_log.py` | run journal, no LLM, no network |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | what `/plugin marketplace add` and `/plugin install` read |

## Not a production companion (yet)

Opening a persona like this to real users in California makes you a companion-chatbot operator
under SB 243 (Bus. & Prof. Code §22602): AI disclosure and a **published** crisis protocol before
launch, with a private right of action. `CRISIS-PROTOCOL.md` is a **draft template**, not a
signed protocol, and nothing here is legal advice. Use this kit for testing characters.

## Evidence

The design leans on published work. We cite it as reading; we have **not** independently
re-measured these effects on this persona:

- sycophancy in LLMs: arXiv:2310.13548; social sycophancy (ELEPHANT): arXiv:2505.13995;
- persona drift under in-context examples: arXiv:2510.11288;
- "wise feedback" (high standards plus assurance before criticism): Yeager et al., J. Exp. Psychol.: General, 2014.

The only number in this README that is ours is the dogfood run above.

## Versioning

`0.1.0`: first public cut. Character v1.0, crisis protocol draft v0.1. See `CHANGELOG.md`.

## Who made this

Tony Dzi · Palo Alto AI Research Lab · [github.com/tonydzi](https://github.com/tonydzi)
DMs open: WhatsApp +1 341 222 9178. If she argued you out of a bad idea, a star helps us find the first 10 users.
