---
description: Build a monetization roadmap for X (Twitter/X). Analyzes your niche, recommends revenue streams, generates a content strategy, and optionally watches competitor X videos to extract hooks and CTAs.
argument-hint: "<niche> [--followers N] [--goal N] [--videos url1 url2 ...]"
allowed-tools: [Bash, Read, AskUserQuestion]
---

Invoke the `x-earn` skill (defined in SKILL.md) with the user's arguments: $ARGUMENTS

Follow the skill's full pipeline: gather niche + follower info → run the x_earn.py report → optionally watch competitor X videos → present the complete monetization roadmap. If the user provided no arguments, ask them for their niche before proceeding.
