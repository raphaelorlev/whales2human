# T-3247 · Does the echo off the ground tell who made the call? It marks the place, but that it names the whale is not shown (Pearl and Hermes Reef, planned test, main rule failed)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247) · [Plan](../../experiments/echo-tells-who/plan.md) · [Details](../../experiments/echo-tells-who/details.md) · [Replay](../../experiments/README.md#does-the-ground-tell-who-called)

**A microphone near the sea floor hears every click twice: straight, and a moment later off the ground. This echo is a fingerprint of the place from which the call came. We had hoped that it also tells who called. Our planned test does not show that.**

- **The fingerprint is real.** In 85 of 100 calls the echo of one half of the clicks looks like that of the other half. With a call from another hour it is alike in only 3 of 1,000.
- **That it names the caller is not shown.** The pulses of the whale's own head say whether two calls have one voice or two. The echo guesses that no better than a coin: .47 (.26 to .72), where .50 is chance and we had asked for .65. On the sound on which we made the rules it was .78. So an effect as strong as there is ruled out, a weaker one is not.
- **Two voices often share one echo.** That is the likely reason, and we found it afterwards. In 9 of 17 pairs of calls with two different voices both had the same echo. Whales that call one after the other are probably close together, and one place has one echo.
- **Still, place and voice go together, a little.** Calls with one echo sound more alike than calls with two (.71, this rule held). Within one and the same day this is less clear, .64 to .69. So the echo may help the voice. That it could take its place is not shown.

![Four panels of dots, known sound left, the test right. In both the blue dots, one voice, lie above the grey band in two of three cases. The orange dots, two voices, lie mostly below it on the known sound, but 9 of 17 lie above it in the test](../../experiments/echo-tells-who/pairs.png)

*How to read it: each dot is two calls up to 20 s apart, none is left out. Blue: the pulses of the head say "one voice". Orange: they say "two voices". The higher the dot, the more alike are the two echoes. If the echo told who called, all blue dots would lie above the grey band and all orange ones below it. Blue does as well in the test as before, 65 of 100 lie above. Orange does not. The marks give [the reason for each dot on the wrong side](../../experiments/echo-tells-who/details.md#every-pair-with-a-reason).*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Told apart* means: how often a pair of the one kind has a higher value than a pair of the other. .50 is chance, 1.00 is never wrong. In brackets stand two 95% ranges. The first comes from drawing whole encounters by lot, the second from drawing stretches of five minutes.

| Question | What was asked for | Known sound | **The test** | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Is there a fingerprint? | 50 of 100 calls steady, at most 2 of 100 alike by chance | 84, and .4 | **85, and .3** | held | the ground marks nearly every call with its place |
| 2. Does it tell who, judged by the spacing of the head's pulses? | told apart .65 or more, both ranges above .50 | .78 (.71 to .89; .70 to .87) | **.47** (.26 to .72; .27 to .71), 51 and 17 pairs | **not held** | like a coin, but with 17 pairs of two voices the range is wide |
| 3. Does it tell who, judged by the whole row of pulses? | the same | .72 (.66 to .75; .66 to .77) | **.71** (.64 to .75; .62 to .78), 245 and 96 pairs | held | calls with one echo also sound more alike, [within one day](../../experiments/echo-tells-who/details.md#one-day-at-a-time) a little less clearly |
| 4. Does a quick next call come from the same whale? | from one place: both lower ends above 50 of 100. With one spacing: above 37 | 69 and 86 | **77** (64 to 88; 64 to 89) of 64 next calls, and 9 of 9 | held, but it counts for nothing | "from one place" is not "from one whale" |

**Rules 2 and 3 were to carry the question together. One of them failed, so the test does not show that the echo tells who.**

## Why ask

Most recordings of sperm whales come from one microphone near the sea floor. It has no direction, so nobody knows which whale made which call. @Tenischev set the goal and gave the reason to hope: whoever accounts for the echoes should know better who called. @vezmenov had asked near the Bahamas whether reflected paths tell two callers apart, and one late pulse fitted two whales ([T02](../current/bahamas-echo.md)). We knew of no test with the ground's echo of calls.

## How it works

1. **The witness is the ground.** What arrives 7.2 to 40 thousandths of a second (ms) after a click is mostly the same click, sent back by the ground. We divide the click out. The answer of the ground is left, and that depends on where the caller is.
2. **The judge is the whale's head.** A click is a row of pulses, because the sound runs to and fro in the head. The time between them, the *spacing*, differs from whale to whale ([T-2686](../../discoveries/who-clicks.md)). We read it from the first 6.4 ms alone.
3. **The question.** Take two calls up to 20 s apart. If both have one spacing, are their echoes more alike than if they have two? We hold only pairs of equal age against each other, because the shorter the time, the more alike everything is.
4. **Rules from two recorders, test on seven others.** All hang near the sea floor at Pearl and Hermes Reef in the Hawaiian Islands, 2010 to 2024. 1,707 calls were known, 814 are the test.

## Why it failed

![Three pairs of calls. In the first the pulses of the head and the echo off the ground are the same in both calls. In the second both differ. In the third the pulses differ, 3.16 and 4.04 ms, but the echoes look the same](../../experiments/echo-tells-who/three.png)

*How to read it: left the pulses of the head, right what the ground sends back. The first call goes up in blue, the second one down in orange. Where the two mirror each other, they are alike. In the third pair the heads differ and the ground is the same.*

All of this was asked after the count. It explains, it does not prove ([details](../../experiments/echo-tells-who/details.md#why-it-failed)).

1. **Two whales in one place have one echo, and that does happen.** Seventeen times two calls ran at the same moment, so there two whales called for sure. Their echoes are alike in 3 cases and half alike in 5.
2. **The ground is not blind.** Two calls of one encounter 3 to 10 minutes apart are alike in only 6 of 100 cases. So a whale that calls shortly after another one is often where that one is.
3. **At this spot the echo is mostly one single copy,** and that says little more than the angle at which the sound arrives.
4. **The judge may err.** The pulses of a head look different from the side. One whale that turns between two calls could count as two. In three of the five moments behind the pairs of two voices in one place the voices come in turn, which speaks against it.

**Every pair has a reason.** Of the 51 pairs with one voice 33 have one echo, as we had hoped. In 6 the echo is too faint, in 8 the calls lie 10 s or more apart, and 4 we cannot explain. Of the 17 pairs with two voices 6 have two echoes, 8 have one, and 3 are in doubt.

## What could fool us

- **The witness heard a little of the voice.** In some whales the third pulse of the head falls into our fingerprint. The plan had overlooked that. Counted again without it rule 2 fails as before, .48, rule 3 holds with .66, and the first half of rule 4 no longer holds.
- **Two busy days carry rule 3.** Our plan holds pairs of equal age against each other, whatever their day. @alitsvin allowed only pairs of the same recorder and day, and let every day count the same ([#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265)). A program of our own gives the same numbers. Rule 3 falls from .71 to .64 (.48 to .78, the eight days drawn by lot). If a day counts as its pairs it is .67 (.56 to .72). So the rule held as planned, but the true value may lie below the .65 that we had asked for. Rule 2 fails either way, with .43 and .50 ([day by day](../../experiments/echo-tells-who/details.md#one-day-at-a-time)).
- **An ear that knows only how loud the two calls are does better than the echo in the test,** .71 against .47, and within one day .71 against .43. On the known sound it was the other way round, .54 against .78. We make no rule of it, but who builds on this should take loudness along.
- **Other readers and other lines do not save rule 2.** A second reader that works by other means has .47, too. With the spacing from the cepstrum, the common way, it is .55. Without each encounter in turn it is .44 to .53 ([all changes](../../experiments/echo-tells-who/details.md#how-we-tried-to-break-it-or-to-save-it)).

## What it does not show

- **That the echo knows nothing of the caller.** The range of rule 2 goes up to .72, and rule 3 held. A test with more pairs of two voices may still find something. But even .72 would be far from a name.
- **That the whales lay side by side.** This explanation came after the count. A test of its own has to show it.
- **Many places.** 64 of the 68 pairs behind rule 2 come from two recorders at one spot. All 68 come from 16 encounters on 12 days. At 12 recorders elsewhere in the Pacific only 4 pairs have two clear spacings, too few to say anything.
- **Meaning.** Not who answers whom, nor why.

## How it was checked

The [plan](https://github.com/Tenischev/whales2human/blob/9dbfe8d29/experiments/echo-tells-who/plan.md) with all programs was public at 23:57:52 UTC on 25 December, before the test sound was read for this question. A second program, written from the words of the plan, counts the same. If the echo knew as much as on the known sound, rule 2 would have held in 84 of 100 tries, and in 4 if it knew nothing. We had used the recordings before, but nobody had held the ground's echoes of two calls against each other. All counts run without sound, the [302 recordings](../../experiments/echo-tells-who/recordings.csv) are listed with SHA-256 ([more](../../experiments/echo-tells-who/details.md#how-it-was-checked)).

## What comes next

- **Are whales that answer each other side by side?** One microphone can measure that, without a tag: two voices, one echo. We saw it in 25 of 85 pairs within 20 s and in 14 of 152 pairs 20 to 60 s apart. This is a lead from known sound and no result.
- **Place and voice together.** One echo and one voice: that is one whale. Whether a rule that uses both beats the voice alone needs calls that nobody has read for this.
- **A test with known callers** needs a microphone some metres above the ground beside others that give the direction of each call. We know of no public recording of that kind with calls. Whoever has one can use the programs of this folder.

The sound is NOAA's: Pacific Islands Passive Acoustic Network at 200 kHz, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)). The spacing as a judge goes back to [T-2686](../../discoveries/who-clicks.md) by @gulldan, the question to T02 by @vezmenov, the look at single days to @alitsvin. The list of calls is that of [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086).
