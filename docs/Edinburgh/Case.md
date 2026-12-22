# The Last Bell

**DC-007 v1 · Clockmaker Street · Edinburgh-inspired city, 1890**

Design for [street A](A.png). The opening ends here. Case interactions, character performances, props and audio are pending integration and testing.

## The main mystery

At dawn the tower bell rings after ten silent years. The clockmaker is found dead behind the locked door of his shop. Keep the case question pinned in the notebook throughout A and after its closing exchange.

> **Why did the tower bell ring again, and how did the clockmaker die inside the locked shop?**

**Key custody · Author only.** The toll drew Nell, his apprentice, to the window. She saw him slumped at his bench. The constable tried the locked door, borrowed Nell’s spare and admitted the surgeon. After the surgeon confirmed death and left, the constable locked up and sealed the door. He retains the spare. The clockmaker’s own key remains on the bench inside. Only the constable may reopen the shop, on the investigating inspector’s order.

## Opening lead · The second sound

Nell waits on the pavement with two cups of tea. The constable guards the door. The sign stays **CLOSED**. Trying the door yields “Police seal intact. I have the spare. I’ll need the inspector’s order.” Neither route requires entry.

Minutes later, as the detective arrives, a shorter ring echoes uphill.

> **Constable** — “Ten years without a peep. Now twice in one morning.”
>
> **Nell** — “Wait. There was a knock of wood with that one.”

**Find what made the second sound.** Start with no evidence cards. Replay both captioned moments in order from the incident card without awarding evidence.

| First minute | What the player can do |
| --- | --- |
| 0–15 s | Frame the belfry above the rising road and the projecting clock on the right. Opposite, a porter catches a tilting crate beside the bookshop. Nell looks across the street. |
| 15–35 s | Show one nearby action, “Inspect the window ticket” or “Ask about the delivery”. Open a readable detail and add one card per new fact. |
| 35–60 s | Match a number across the street or compare witnesses. Close restores movement in place. Keep the crossing clear of shafts and wheels. |

## Two ways to make a case

**Author only.** As the porter set down open crate 17, a felt wedge slipped from a handbell. Its clapper struck once. The wall reflected the note uphill. The shop dial cannot establish when the clockmaker died.

| Card | Source and repeatable action | Observation |
| --- | --- | --- |
| A1 | Read the repair ticket through the glass | “No. 17 · Castle Market handbell due at dawn. Wedge tongue with felt for carriage.” |
| A2 | Examine crate 17 at the kerb. Choose “Rock the handle” | Loose felt lies beneath the bell. The tongue visibly taps the rim. Replay the short ring and caption “Wood knocks, then a high note.” |
| A3 | Ask the bookseller what moved | “Box seventeen, by my shutter. I saw the tongue hit the rim as he set it down.” Two paces away, she could see inside but knows no owner. |
| A4 | Ask the porter what he carried | “Seventeen? The crier’s bell from Castle Market. Have I cracked it?” Watching his footing, he heard the note but missed the contact. |

At the constable, choose **“Market handbell”** or **“Tower again”** for the second sound. Require identity (A1 or A4) and a strike (A2 or A3), in either order. The ticket and crate suffice, as do the two witnesses. Apply these hints to mixed pairs in either order.

| Mixed cards | Feedback before the report | Result |
| --- | --- | --- |
| A1 + A4 | “Both name the delivery. Rock the handle in crate 17 or ask the bookseller what moved.” | Missing strike |
| A2 + A3 | “Both show a strike. Match 17 to the window ticket or ask the porter whose bell it was.” | Missing identity |
| A1 + A3 | “Compare the ticket number with the box the bookseller saw.” | Both facts present |
| A2 + A4 | “Match the number on the crate you tested to the porter’s delivery.” | Both facts present |

With a single card, use the relevant missing-fact hint without its first sentence. With none, point to the ticket or bookseller. Once both facts are present, accept **“Market handbell”** immediately. For **“Tower again”**, ask “Which sound came with the wooden knock?” Keep cards and choices on retry.

The constable crosses out **“twice”**. Nell sets one cup down. **“He waited ten years for that first bell. Did he hear it?”** Mark only **“Second sound explained”**. The tower toll and the death behind the locked door remain unexplained. The seal stays intact.

## A living street

The bookseller tends her shutter and doorstep. The porter checks the crate and harness. Both pause at either stop and resume on close. After A2 the porter relaxes. “Still rings true, then.” For vague questions offer “Tell me about the delivery.” Repeat topics offline without duplicate cards.

Brake the carriage at the kerb. The horse shifts weight, exhales and stamps. Localize hoof and harness creak together. Rain ticks on glass, wind rises at the bend. Soften both under speech. Pair the belfry with “Dawn · One deep toll uphill.” Pair the crate movement with “Minutes later · Wood knocks, then a high note.” Keep both captions when muted.

## Beyond the bend

Walking uphill, pass **C on the left** before **B on the right**. Both stubs read **“Study boundary”**. Leave room to turn back toward the projecting clock. Future leads follow.

- **[B · Castle Market](B.png)** — Below the fortress, ask who ordered the dawn delivery. The porter’s sister runs the carrier’s stall and leaves the daybook with the neighbouring trader at closing.
- **[C · Old Town Alleys](C.png)** — Descend through the gaslit arch. Ask the lamplighter who climbed the tower stair before the first toll. Frame the belfry above the arch for muted play.

## Checks before sign-off

1. Give a fresh player only “Investigate the clockmaker’s death.” After a minute, record their first interaction, next lead and first mistaken assumption.
2. Start fresh for A2 → A1 and A3 → A4. Check all four mixed pairs in both orders. Interrupt a witness, choose “Tower again”, then correct the report muted and offline. Confirm retained cards, the sealed door and the open case question.
3. Capture spawn → shop → tower turn → return at walking height. Check the slope, shoulder clearance, hoof contact and readable detail in rain. Compare a real frame and motion sample to A. Record temporary art and missing sound.
4. On GTX 1050 (4096 MiB), target 60 FPS at 1920 × 1080 with a 45 FPS floor. Follow the [performance protocol](README.md#performance-verification). LOD, occlusion culling, baked lighting, texture streaming and GPU instancing each need separate evidence. All five checks and hardware results are pending.
