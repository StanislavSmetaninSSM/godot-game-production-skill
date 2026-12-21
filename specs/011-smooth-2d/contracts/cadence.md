# Continuous loops

At 60 Hz sample the authored pose at i/60, for 0 <= i < N. The end pose belongs to the next loop. Compare at least two complete cycles, including the wrap, in an isolated strict 60 Hz test with no intentional hold. Reject missing, extra or reordered samples, changed loop content, unintended holds, invisible or recycled drawings. The check does not judge arbitrary one-shots, rigs, or intentional limited animation.
