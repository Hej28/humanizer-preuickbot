# Hej's Homemade Humanizer - Preuickbot

> [!WARNING]
> **This skill is still experimental.** I have too few writing samples to judge the accuracy and readability of its revisions. Please compare each change with your original text and use your own judgment.

I made this for myself at first.

I use "which" a lot. Sometimes I forget to add an "s", and sometimes I am not sure whether I should use the past tense.

When I ask AI to revise my writing, it usually fixes all of these things. But after that, some sentences don't really sound like me anymore.

So I made Preuickbot.

I called it Preuickbot because I think it's precise and quick. I put those two words together with "bot" to make the name.

You can also think of it as using AI to learn how you write and help lower your AI writing score.

## What does it do?

<img src="preuickbot/assets/preuickbot.svg" alt="Preuickbot" width="62" align="right">

Preuickbot is a writing skill for Codex. You can use my writing style or teach it your own. It asks how you would write a sentence, then uses your answer to revise similar passages. You can answer in English, Chinese or a mix of both.

Before I change a sentence, I want to know what came before it and what the next sentence needs from it. If I replace a model name with “it”, can you still tell which model collected the data? Sometimes repeating the name is the most natural thing to do. The same goes for numbers. If I write that we used 30 samples, I might have had more than 30 left to choose from.

Preuickbot reads the passage again after editing. If the original makes the meaning clear, it fixes the ambiguity and gives the sentence one more pass in your style. If either of two readings could be right, it keeps your words and points out the question.

## One paper, three reports

I tested the workflow behind Preuickbot on one English academic paper. Turnitin initially flagged 59% of the qualifying text as AI writing. I revised the paper in several rounds, writing some sentences myself and using them as examples for the next round.

I used Turnitin for every AI writing check on this paper. I haven’t tried any other AI detectors.

**Original**

<p align="center">
  <img src="assets/test-original.png" alt="Turnitin report for Original — 59% detected as AI" width="76%" align="middle">
  <img src="assets/reaction-original.png" alt="My reaction — −100,000,000,000 Social Credit" width="21%" align="middle">
</p>

**Revision 3**

<p align="center">
  <img src="assets/test-revision-3.png" alt="Turnitin report for Revision 3 — 22% detected as AI" width="76%" align="middle">
  <img src="assets/reaction-revision-3.png" alt="My reaction — +15 Social Credit" width="21%" align="middle">
</p>

**Revision 4**

<p align="center">
  <img src="assets/test-revision-4.png" alt="Turnitin report for Revision 4 — *% detected as AI" width="76%" align="middle">
  <img src="assets/reaction-revision-4.png" alt="My reaction — +30,000,000 Social Credit" width="21%" align="middle">
</p>

The final report displayed `*%`. According to that report, scores below 20% are hidden. The exact percentage is unknown.

I cropped the screenshots for privacy. The Social Credit memes on the right are my reactions. A lower score tells you very little about how well the paper reads or whether the revisions kept the facts straight.

## Installation

I recommend using Preuickbot with Codex.

Copy the [preuickbot](preuickbot/) folder into your Codex skills directory. With the default setup, the skill file should be at `~/.codex/skills/preuickbot/SKILL.md`.

## Usage

In Codex, try a prompt like this one.

```text
$preuickbot Learn my writing style from these two paragraphs.
Show me the revised sentences first and flag anything that might change the meaning.
```

If you have an AI writing report, you can include it with the matching draft. When you have a new report, bring it back with the revised draft to compare which passages were highlighted.

The PDF comparison scripts use Python 3 and `pdfplumber`. You can also paste a passage directly.

## How it remembers your writing

You can keep your examples in the current conversation or ask Preuickbot to remember them for future sessions. With memory enabled, the skill saves examples and preferences in a local `profiles/` folder. You can ask it to pause learning or forget a particular example.

The public copy includes examples of my writing style. Your own profile stays separate. Keep it private when sharing your copy.

## Things I'd like to improve

- Try it with more writers and more kinds of writing.
- Check how often a revision changes a fact or makes a sentence harder to read.
- Improve support for different document formats.

---

> Yes, I know I use too many "which".
>
> That's how I write.
>
> — hej
