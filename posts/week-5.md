

Notes from Anthony: 
- In our section we'll mostly be milling our PCBs, this means that our design rule
for spaces (ie the smallest distance between things that should not touch) needs
to be at least 0.016 inches or ~.4mm in order to successfully cut.
- Most folks this week will choose to make something like a dev board. This is a
  board where you take all the pins you aren't already using and send them out
  to headers so that you can plug other things into your board.  This, done
  properly, future proofs you so the board you make this week can interface with
  boards you make later in the semester and save you some time.
- We say keep most things above 0.016" if you can, 0.01 is still pretty robust,
  0.006 done very carefully can survive but doing a bunch of traces at that size
  is very likely to fail causing you much headache and I would really not
  recommend it.  Holes should be at least 0.032" or ~0.8mm but if you have vias
  those should really come in 2 sizes.  The small option is ~0.83mm and the
  large option is about ~1.5mm

