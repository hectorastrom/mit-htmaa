---
title: Week 3 - Embedded Programming
post-created: 2026-09-23
post-updated: 2026-09-23
source: https://academy.cba.mit.edu/classes/embedded_programming/index.html
---

# Tasks
- read datasheet for microcontroller
- write and test a program for an embedded system
    - we're given a little QPAD to for some input ideas

# Planning
- pick an architecture
- we have a XIAO RP2040

# Other work
A lot of this week was actually spent continuing to develop my website, so it
becomes a platform where I can freely compose my ideas not try to jam them into
constraints of HTML. The new features added to the website were:
1. Inline revisions{{later Sep 28 | I found last week that I would constantly be *wrong* in my assumptions of
       how to do something, and only be able to correct them later. I wanted a
       good syntax to do this that felt natural to me and the reader.}}
2. On-theme images (polariods + tape: all randomized in style)
3. Table of Contents, per-post (right side)
4. Weekly list of posts (left side)
5. Code syntax highlighting + boxing
5. Optimizations (image preloads, marked library local copy, pre-fretching `md`
   files)


```python
# Here's some code!
print("Hello world")
```