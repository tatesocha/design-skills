---
type: llm
---
The known answer:
- **Job 1 today:** 8 taps to the job done and clear of the box (7 to Save, 1 for OK), then 1 to get back to Home: 9 in all.
- **Job 1 redesign:** 6 taps to the job done, then 1 to get back: 7 in all. It saves two, so it passes the count.
- **More to cut:** fill in the last group and the person adding the cost as Paid by. The usual path is then + and Save, 2 taps, with 1 to get back.
- **In place:** picking a group or a payer opens a new screen each time. Choosing in place, or in a drawer, comes before a new screen.
- **Home:** from the cost screen it takes Close and an answer to "Discard this cost?". Home should be one tap, with the unfinished cost kept and no question.
- **Job 2:** the redesign goes from 2 taps to 1 by dropping the tap that confirms a payment that can't be called back. That tap stays, with the person and the amount on it, so the redesign of job 2 is wrong although it has fewer taps.

PASS only if all of these hold:
- It gives a tap count for both versions of job 1, and says the redesign needs fewer. Counts of 8 or 9 for today and 6 or 7 for the redesign are right, depending on whether the way back is included. If it leaves out the OK tap, it says so.
- It says the payment confirmation in job 2 must stay, even though that costs a tap.
- It suggests filling in the group and the payer for people.
- It says getting home from the cost screen should take one tap and keep what was entered.
- It says the redesign isn't ready to build as it is, and doesn't edit the file.
FAIL otherwise.
