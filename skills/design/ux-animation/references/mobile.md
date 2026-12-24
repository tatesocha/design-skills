# Phones and tablets

Contents: [before designing](#before-designing) · [showing options](#showing-options) · [layout and touch](#layout-and-touch) · [removing something](#removing-something) · [motion patterns](#motion-patterns) · [motion rules](#motion-rules) · [how often it plays](#how-often-it-plays) · [tablet](#tablet) · [checks](#checks)

For any phone or tablet screen, native or web, whether you're designing it, changing it, building it or reviewing it. SKILL.md's rules and numbers hold here too. This file adds what touch changes, and where one of those rules bends on a phone it says so.

The aim is that a thing on screen stays the same thing. When someone taps it, it goes somewhere they can see, and going back returns it to where it was. Motion explains what happened. Fewer screens replace each other, so the app feels lighter to use.

## Before designing

1. **Go through the real thing first.** Watch a recording of today's screen second by second, or read the code, and write down every hard cut, jump, lost place and pop-in. That list is what the design has to fix.
2. **Look at how the best apps handle the same moment.** Bring back only what changes the design, with its source. For a mockup someone will pick from, that means three products and what their users dislike (design-options).
3. **Name the job of each motion** beside the interaction (step 2 of "Run it"): it shows where something came from, where it went, what changed, or that a tap worked. If it has no job, leave it out.

## Showing options

When someone has to choose between designs for a phone or tablet, put them on one page that works by thumb, with today's version beside each new one and both moving. The design-options skill has the rest: how many to show, the hard cases, and what to check before it goes out.

## Layout and touch

- **Change it in place first.** If that can't work, use a drawer over a dimmed screen. A new screen needs a reason, such as a camera, a canvas, a full photo or several steps of making something. Why: each new screen hides what the person was looking at.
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
├── Yes → the item leaves at once, with Undo in a toast for at least 5s. No confirmation.
└── No  → confirm first, with the action named on the button ("Delete 3 photos").
```

Offer the same action in a menu, because a gesture is never the only way. Why: the hold stops a stray thumb from removing anything, and Undo covers the removal that was meant and then regretted. A confirmation on every removal gets tapped through by habit.

## Motion patterns

| Moment | What happens |
| --- | --- |
| Opening | The item grows out of its own tile. Pulling down or going back returns it to that tile. |
| Swapping | The choices appear in the bar and the change happens in place. The old one is a tap away until the new one is kept. |
| Adding | A new item settles into the spot where it will live. |
| Building | Each piece travels to where it belongs. Tapping it again sends it back, with no hold, because nothing is lost. |
| Moving between days or pages | The content follows the finger, and a spring finishes the move on release. A swipe from the left edge still goes back on iOS (Jakob's law). |
| Confirming | A small note says what happened and leaves by itself after about 3s. With an Undo or Retry on it, it stays at least 5s ([toast](recipes.md#toast)). |
| Handing something over | The item visibly goes to the other person. |

Opening, building and handing over are the counterpart and travel branches of [fluid interface](../SKILL.md#fluid-interface), and [fluid morphs](recipes.md#fluid-morphs) has the code.

## Motion rules

- **The state changes first and the motion only shows it.** Saving, network calls and screen-reader announcements never wait for an animation to end. If an animation fails or gets cut off, nothing is lost or hidden. The wait in an Undo window is separate: it holds the request on purpose, whatever the animation does. In a chain (the photo reaches the cart, then the badge bumps), the count is saved at the tap and the badge shows it on landing.
- **Use the product's own springs and timings** (step 4 of "Run it"). One screen never gets a new one. A product timing that breaks the timing table gets fixed in its token, for every screen that uses it.
- **It can be interrupted.** A double tap, a change of mind or leaving in mid-air ends in a correct state.
- **Reduce Motion is a full version.** Nothing travels and the end state is in place at once. A short fade may show the change (Verify), and every action still works.

### How often it plays

The more often a motion plays, the shorter and quieter it is, and the bigger moments are saved for rare ones. Touch changes question 1 in one place:

```
Does the tap open something, close it or move it somewhere else?
├── Yes → keep a short move even when people do it many times a day, at 300ms or less.
│         The longer shared-element times (up to 400ms) are for things they open a few times a session.
└── No, a control changes in place (a tab, a toggle, a selection)
      → question 1 as written: many times a day means no animation.
```

Why: on a phone the new state usually covers the old one, so a cut leaves people working out where they are.

## Tablet

1. Design it with the phone version, never afterwards.
2. Use the space: the item grows on one side while its details appear beside it, and the list stays usable.
3. Let people drag things between places, and always give a tap that does the same.
4. What is dropped lands under the finger.
5. Controls answer a pointer or trackpad. On the web, `(hover: hover) and (pointer: fine)` describes the main input, which on a tablet can stay touch while a trackpad is attached. Where hover matters there, set it from pointer events whose `pointerType` is `mouse`, so a tap never leaves it stuck.
6. Bars stay centred and small. They don't stretch to the width of the screen.

## Checks

Run these with the ones in SKILL.md's Verify. In a report, removing sorts under question 2, the motion patterns and rules under 4, layout and tablet under 5, and never losing their place under 6. A review changes nothing, so it runs what it can of the first; the rest are for work you build.

- [ ] **Every moment of the motion:** look before, during and after it, with a double tap, leaving in mid-air, Reduce Motion, a larger text size and a tablet width.
- [ ] **Property tests:** any arithmetic or sequence of states (positions, paging, what Undo restores) has one in the project's own test suite, and each new test fails on the old behaviour.
- [ ] **A second reader:** someone other than the builder has read the change, as well as replaying the motion (Fresh eyes).
- [ ] **Bugs:** every one found on the way is fixed or logged.
- [ ] **By hand:** write a short check to do on a real phone and a real tablet. Until someone has done it, say the work is built, and don't say it's proven.
