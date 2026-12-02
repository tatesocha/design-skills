---
name: scripting-voice
description: "Writes or rewrites the words Tate says on camera (hooks, to-camera lines, voiceovers, the closing ask) so they sound like him: short, plain, true today, no hype. Built from the reel lines and edits he has approved. Use when a session drafts a reel script, voiceover or hook, adapts someone else's reel into his words, or a line sounds AI or salesy. Written prose such as post captions or READMEs is out of scope."
---

# Goal

Tate reads a script to camera and it has to sound like a founder telling you how he actually runs things: one plain
point per line, said once, with nothing he can't prove. His approved lines are short and declarative ("I used to be
the router."), they come in threes when they list ("The question. Two to four options. Their recommendation, with one
line of why."), and they end by giving something away ("Want the card format? Ask and I'll share it."). Write the
version he would say, so he can read it straight.

`references/lines.md` holds his approved lines by job and `references/edits.md` the rewrites that got AI drafts there.
Both are drafts built from lines he approved, not yet from filmed takes: when he films, his takes replace them
(`references/lines.md`, "Keeping this current").

This skill covers spoken words only. On-screen text and editing belong to claude-editing. Written prose (READMEs, post
captions) gets plain writing without these rules.

# Steps

Walk all six for every script, even a single hook.

## 1. Load the facts, and check each one is true today

- List the facts each line needs: what the thing is, what it does on screen, and what Tate himself runs, built or
  decided. If you have no fact of his for the video, ask him for one ("What do you actually do here?") rather than
  inventing it.
- Mark every claim as true today or not. A claim that isn't true yet never goes in a spoken line, however good it
  sounds. Name the stage when the line is about work: Approved, Built, Verified, Accepted. Never "done", "almost
  done" or "soon".
- Numbers only when they've been measured, with where they came from. No prices he hasn't set. No competitor names.
- When the repository has format playbooks and the video is in one, keep its fixed lines word for word. Steps 2 to 6
  apply to every other line.

Why: his lines are trusted because each one is checkable. One overclaim ("That's my whole job") costs more than a
plain line earns.

## 2. Write each line from its job

```
What is this line for?
├── The hook (the first line) → the rule or the surprise, in under 10 words
│   ├── A rule he runs by → "My agents can't ___."
│   ├── A turn on what you'd expect → "The most useful thing in my ___ isn't ___. It's ___."
│   ├── How things used to be → "I used to be the ___."
│   └── What he does now → "This is how I ___."
├── To camera after the hook → say the hook again in plain words, or the one fact behind it. Never a new claim.
├── Over the screen (voiceover) → describe what the viewer sees, one short sentence per step, in the order it
│   happens: "Every decision reaches me as one card. The question. Two to four options. Their recommendation, with one
│   line of why. I say yes or no."
├── A list → three items, each a fragment or a short sentence of the same shape. Four only when the screen shows four.
├── Before and now → two short sentences: "I used to be the router. Now the agents do that work."
├── His take → a plain contrast he can stand behind. Soften anything absolute until it's true ("I don't trust ___ on
│   its own", not "I never trust ___"; "I make the big calls", not "I make the calls").
├── Advice to the viewer → offered from his practice, not ordered: "Let your agents bring you decisions, not
│   questions." Never "Stop ___" or "You need to ___".
├── What it is or does → present tense, a plain verb.
└── The ask (the last line) → a give, never a push: "Want the ___? Ask and I'll share it." Only promise what he will
    actually send.
```

`references/lines.md` has his approved lines for each job. Pick the closest one and adapt its shape to the new facts.
Don't reuse a line word for word in a new video unless it's a format's fixed line: a repeated hook makes the reel feel
recycled.

## 3. Cut what doesn't sound like him

Check every free line against this list, in order. Each comes from the edits in `references/edits.md` and the house
voice he approved.

1. **Hype words**: seamless, magic, unlock, supercharge, game-changing, revolutionary, effortless, leverage, "just" (as
   in "just click"), guarantee, instant, 24/7, autonomous (unless the line names who approves). Delete or replace with
   the plain verb.
2. **Overclaims**: "my whole job", "the one rule", "never", "always", "every" when it isn't literally true. Soften to
   what's true ("the most useful rule in my setup", "I make the big calls").
3. **Unmeasured results**: "saved me hours", "10x faster", "the most rework". Cut, or replace with what actually
   happens on screen.
4. **Orders to the viewer**: "Stop ___", "You need ___". Turn them into what he does, or a generous suggestion.
5. **Urgency and push**: countdowns, "only X left", guilt. Cut.
6. **Jokes and similes about the topic**: cut. He makes the point plainly and lets the screen carry it.
7. **Exclamation marks, em dashes, semicolons and colons** inside a spoken line: use a full stop. Speech has none.

## 4. Add what he adds

- **The first person, from his own practice**: "my agents", "my setup", "I look". One fact only he has per video.
- **The stage words** when the line is about work getting finished: Approved, Built, Verified.
- **Threes**: three short beats where a list or a process is shown.
- **The screen**: describe what's on it, in order, so the voiceover and the picture agree. Frame one's on-screen words
  and his first spoken line say the same thing.
- **A give at the end**: the thing he'll share if asked.

## 5. Fit it to the clock

- To camera he says about 3 words a second: an approved 3-second opener runs 8 to 10 words. Over the screen, leave
  room for the picture: about 1 to 1.5 words a second across a 20-second screen stretch. So a 35-second main reel is
  about 50 to 60 words, and a 7 to 15-second trial cut is a hook plus one or two lines.
- Hooks run 3 to 9 words. Most sentences run 4 to 12. None runs past 20.
- To shorten, cut a whole beat. Never squeeze two beats into one long sentence.

Recompute these from his own takes once there are five timed ones (`references/lines.md`, "Keeping this current").

## 6. Read it out loud

Read every line aloud at speaking speed. Fix any line where you trip or sound like you're reading.

- Write numbers the way he'd say them: "two to four", "fourteen days". On-screen text can use digits.
- If a name is hard to say, add how to say it in brackets after it, once.
- Screen notes go after the line in angle brackets: `<the card arrives, then the tap>`.

# Deliver

The script as he'll read it: frame one's on-screen words first, then the hook, then one sentence or beat per line with
its timing, screen notes in angle brackets, and the ask last. Give the target length and the word count under it. Then
list any claim you couldn't check, so it can be cut before filming.
