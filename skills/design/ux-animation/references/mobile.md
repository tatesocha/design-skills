# Phones and tablets

Contents: [before designing](#before-designing) · [showing options](#showing-options) · [count the taps](#count-the-taps) · [layout and touch](#layout-and-touch) · [removing something](#removing-something) · [motion patterns](#motion-patterns) · [motion rules](#motion-rules) · [timing on touch](#timing-on-touch) · [what stays still](#what-stays-still) · [tablet](#tablet) · [checks](#checks)

For any phone or tablet screen, native or web, whether you're designing it, changing it, building it or reviewing it. SKILL.md's rules and numbers hold here too. This file adds what touch changes, and where one of those rules bends on a phone it says so.

The aim is that a thing on screen stays the same thing. When someone taps it, it goes somewhere they can see, and going back returns it to where it was. Motion explains what happened. Fewer screens replace each other, so the app feels lighter to use.

## Before designing

1. **Go through the real thing first.** Watch a recording of today's screen second by second, or read the code, and write down every hard cut, jump, lost place and pop-in. That list is what the design has to fix.
2. **Look at how the best apps handle the same moment.** Bring back only what changes the design, with its source. For a mockup someone will pick from, that means three products and what their users dislike (design-options).
3. **Name the job of each motion** beside the interaction (step 2 of "Run it"): it shows where something came from, where it went, what changed, or that a tap worked. If it has no job, leave it out.

## Showing options

When someone has to choose between designs for a phone or tablet, put them on one page that works by thumb, with today's version beside each new one, both moving, and the tap count on each. The design-options skill has the rest: how many to show, the hard cases, and what to check before it goes out.

## Count the taps

1. **Count today's version** along the path most people take: from the start to the job done, and then to get back. Each tap, hold, swipe or drag counts as one. Typing and scrolling don't, but the tap into a field does.
2. **The new version needs fewer, or the same.** If it needs more, write down the reason.
3. **Cut in this order:** do it for them (fill it in, or remember their last answer), do it in place, use a drawer, and only then add a screen.
4. **Home is one tap from any screen,** a step in the middle of a flow included. Going home never asks whether to discard, because leaving keeps what they had chosen. A drawer or a popup isn't a screen, so it closes first.
5. **Never cut a tap that confirms** sending, paying, sharing or deleting for good, and never do one of those for them. What was filled in for them (who, where, how much) is in view before that tap, and nothing that costs extra or shares more is chosen for them.

Three things add a tap and are worth it, so they already count as a written reason:

- **The hold before removing something** ([removing something](#removing-something)).
- **One decision per step** where people weigh options against each other (Hick's law). Let the choice itself move them on where they can go back and change it, so the step costs one tap.
- **A tap that confirms.** The button that does it is one, with the act named on it ("Pay $40 to Sam"), and it always stays. If today's version then asks a second time, keep that question for anything that can't be taken back, like a payment, a share or a permanent delete. Where Undo can take all of it back, as with a message still held in its Undo window, Undo replaces the second question (question 2).

Cutting a tap never cuts what it did. If a screen goes, everything people could do there still has a place.

## Layout and touch

- **Change it in place first.** If that can't work, use a drawer over a dimmed screen. A new screen is the last choice and needs a reason, such as a camera, a canvas, a full photo or several steps of making something. A popup (a dialog that stops everything until it's answered) is only for something that can't be undone. Why: each new screen hides what the person was looking at.
- **Join controls that belong together.** One capsule or one slim bar beats a row of separate buttons, and a bar can turn into the choices for the thing just tapped. Each control inside it still gets its own 44×44px target.
- **Groups can open where they stand.** A pile fans out and closes again without leaving the page.
- **Keep the content in view.** Editing controls sit under the photo, and the whole photo stays visible.
- **Never lose their place.** Going back returns to the same scroll position and the same item. Leaving halfway keeps what they had chosen.
- **An empty slot does the obvious thing.** Tapping it opens the choices for that slot.
- **Use real photos of people and things.** A drawing or a placeholder never stands in for a person.
- **Text doesn't shrink to fit.** It wraps, and it stays readable at the larger text sizes people set on their device.

## Removing something

Starting a removal takes a deliberate act: hold the item, then tap the small x that appears on it (small to look at, with a 44×44px hit area). What the x does follows question 2:

```
Can it be undone?
├── Yes → the item leaves at once, with Undo in a toast for about 6s. No confirmation.
└── No  → confirm once, with the action named on the button ("Delete 3 photos").
```

Offer the same action in a menu, because a gesture is never the only way. Why: the hold stops a stray thumb from removing anything, and Undo covers the removal that was meant and then regretted. A confirmation on every removal gets tapped through by habit.

## Motion patterns

| Moment | What happens |
| --- | --- |
| Opening | The item grows out of its own tile. Pulling down or going back returns it to that tile. With no tile in sight it fades in, or out, because nothing flies to or from a place people can't see. |
| Swapping | The choices appear in the bar and the change happens in place. The old one is a tap away until the new one is kept. |
| Adding | A new item settles into the spot where it will live. |
| Building | Each piece travels to where it belongs. Tapping it again sends it back, with no hold, because nothing is lost. |
| Moving between days or pages | The content follows the finger, gives a little at the first and last one ([rubber banding](techniques.md#rubber-banding)), and a spring finishes the move on release. Tapping a day still works. A swipe from the left edge still goes back on iOS (Jakob's law). |
| Confirming | A small note says what happened and leaves by itself after about 3s, or about 6s with a button on it, like Undo. With a screen reader on, it stays much longer or until it's closed. Show one note at a time ([toast](recipes.md#toast)). |
| Handing something over | When someone else gets the item, it visibly goes to its new place, and only once the change has really gone through. Until then it waits where it is, or where it was dropped, and shows it's pending ([async buttons](recipes.md#async-buttons)). If the change fails, it's back where it started, and a message says why. |

Opening, building and handing over are the counterpart and travel branches of [fluid interface](../SKILL.md#fluid-interface), and [fluid morphs](recipes.md#fluid-morphs) has the code.

## Motion rules

- **The state changes first and the motion only shows it.** Saving, network calls and screen-reader announcements never wait for an animation to end. If an animation fails or gets cut off, nothing is lost or hidden. Handing something over follows the same order, with the server's answer as the change. The wait in an Undo window is separate: it holds the request on purpose, whatever the animation does. In a chain (the photo reaches the cart, then the badge bumps), the count is saved at the tap and the badge shows it on landing.
- **Use the product's own springs and timings** (step 4 of "Run it"). One screen never gets a new one. A product timing that breaks the timing table gets fixed in its token, for every screen that uses it.
- **It can be interrupted.** A double tap, a change of mind or leaving in mid-air ends in a correct state.
- **Reduce Motion is a full version.** Nothing travels. The end state is there at once, or after a short fade (Verify), and every action still works.

### Timing on touch

A tap answers in about 100ms, starting on the next frame. Something that travels across the screen (an item growing from its tile, a page) takes about 330ms, inside question 4's 300–400ms. Drawers and sheets keep their 200–300ms, and one let go by a finger runs on [its spring](recipes.md#drawer-and-sheet). Leaving is quicker than arriving, 20–30% as everywhere else, and nothing bounces on the way out. Save the bigger moments for rare ones.

Touch changes question 1 in one place:

```
Does the tap open something, close it or move it somewhere else?
├── Yes → it keeps its move, however many times a day people do it.
└── No, a control changes in place (a toggle, a selection)
      → question 1 as written: many times a day means no animation.
```

Why: on a phone the new state usually covers the old one, so a cut leaves people working out where they are.

### What stays still

Some things stay still on purpose:

- **Tabs:** tapping one switches at once, or with a 150ms fade of the page at most. The page doesn't slide, and neither does the highlight.
- **Filters and search** change the list in place, with no stagger on the results.
- **Loading** shows question 2's skeleton or plain spinner, and the content then appears in its place with no entrance. Something worth watching is only for the rare long wait nobody can skip, like a first import.
- **Page titles** are there from the first frame.

## Tablet

1. Design it with the phone version, never afterwards.
2. Use the space: the item grows on one side while its details appear beside it, and the list stays usable. In a narrow window or at the largest text sizes, the item takes the whole screen.
3. Let people drag things between places, and always give a tap that does the same.
4. What is dropped lands under the finger.
5. Controls answer a pointer or trackpad. On the web, `(hover: hover) and (pointer: fine)` describes the main input, which on a tablet can stay touch while a trackpad is attached. Where hover matters there, set it from pointer events whose `pointerType` is `mouse`, so a tap never leaves it stuck.
6. Bars stay centred and small. They don't stretch to the width of the screen. Choices that open in the bar on a phone open right under the item here.

## Checks

Run these with the ones in SKILL.md's Verify. In a report, removing sorts under question 2, taps under 6, the motion patterns and rules under 4, layout and tablet under 5, and never losing their place under 6. A review changes nothing, so it runs what it can of the first two; the rest are for work you build.

- [ ] **Every moment of the motion:** look before, during and after it, with a double tap, leaving in mid-air, Reduce Motion, a larger text size and a tablet width.
- [ ] **Taps:** walk the finished path and count again, there and back. The count matches the one that was agreed.
- [ ] **Property tests:** any arithmetic or sequence of states (positions, paging, what Undo restores) has one in the project's own test suite, and each new test fails on the old behaviour.
- [ ] **A second reader:** someone other than the builder has read the change, as well as replaying the motion (Fresh eyes).
- [ ] **Bugs:** every one found on the way is fixed or logged.
- [ ] **By hand:** write a short check to do on a real phone and a real tablet. Until someone has done it, say the work is built, and don't say it's proven.
