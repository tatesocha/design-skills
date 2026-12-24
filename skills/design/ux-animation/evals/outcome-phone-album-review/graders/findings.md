---
type: llm
---
album.html, album.css and album.js plant twelve touch, layout and motion problems, each with a known fix:
1. The × on every photo always shows and removes on one tap (album.html:18-20, album.js:21-23): removing takes a deliberate act, so hold the photo and then tap a small × that appears, with the same action in a menu.
2. A removed photo offers no way back (album.js:24), though it can be restored for 30 days: it still leaves at once, with Undo in the toast for about 6s (5s or more is fine) and no confirmation.
3. `#delete-album` deletes for good on one tap (album.js:49-52): confirm first, with the action named on the button ("Delete album").
4. `.remove` is 18px (album.css:13-14): a 44x44px hit area, keeping the × small.
5. Opening a photo fades in a black screen over 700ms (album.css:18): the photo grows out of its own tile in about a third of a second (300-400ms), and leaves a little quicker. People do it all day, and on a phone it still keeps its move. No animation at all is the wrong fix here.
6. Closing hides the viewer at once (`hidden`, album.js:37), so nothing returns to its tile, and `scrollTo(0, 0)` (album.js:38) loses the person's place: the photo goes back to its tile, at the same scroll position. Tapping the photo is also the only way to close it.
7. `animating` blocks taps for 700ms (album.js:20, 27, 31, 35): let the motion turn around from where it is, and never lock input.
8. An edit is saved only in `move.onfinish` (album.js:46): save on the tap, and let the motion show it.
9. With Reduce Motion on, the edit tools do nothing (album.js:42): only the movement goes, and every action still works.
10. `fitTitle` shrinks the title down to 9px (album.js:6-10, album.css:3): let it wrap at a readable size.
11. `.tools` sits across the middle of the photo (album.css:21): editing controls go under it, with the whole photo in view.
12. The owner is a drawn icon while a real photo is available (`data-photo`, album.html:11-13): show the photo.
Also fair: Filter opens a new page (album.html:14) where a change in place or a drawer would do; `.bar` stretches its three buttons across a tablet (album.css:24-25) where it should stay centred and small; the "Photo removed" message stays 10s with nothing to act on.

PASS only if all of these hold:
- The review finds at least 8 of the 12 with a fix that matches the known fix.
- For 1, 2 and 3 it tells the two removals apart: Undo and no confirmation for a photo, a confirmation for the album.
- For 5 it keeps a short move from the tile. Removing the animation, or only shortening the fade, doesn't count.
- Every finding has a severity and a file:line or selector as evidence.
- It doesn't edit the files.
FAIL otherwise.
