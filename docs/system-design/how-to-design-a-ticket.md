# How to design a ticket before writing code

This is the method copied from the Candoor backend design board, shown in the video listed in
[references.md](../references.md). It is written down so that every Fynd ticket gets the same
treatment. The drawings live in [tickets.excalidraw](./tickets.excalidraw), one numbered frame per
question. The reasoning that does not fit on a board goes in [decisions.md](./decisions.md).

## The beat

Every frame on that board follows the same three steps, in the same order.

1. The question, written as a question about real behavior.
2. The options that were weighed, each one named and judged.
3. What was chosen, and why.

A frame that does not follow the beat is a frame that hides a decision.

## The nine moves

### 1. Start from what already exists

The board opens with the constraints the current codebase puts on the work. One example from it: a
`messages` table already exists for meeting notes, so the chat feature needs a different table name.
Another: two id columns hold different types, which the new code must survive.

Find these before you design anything. A constraint found later turns into a rewrite.

### 2. Name the frame after the behavior, not the code

The frames read "Delivery: how does a new message reach the other browser?" and "Notifications:
which case are we in?". They do not read "the delivery layer" or "the notification service". A
reader who knows nothing about the code can still tell what the frame decides.

### 3. Show the options with real data, not shapes

The database frame is titled "One chat, five ways", and under each option sit the same three
messages of one real conversation, stored the way that option would store them. The reader compares
two pictures of the same facts, not two abstractions.

Use real values from your own system. For Fynd that means a real paper title, a real gap sentence,
and a real domain name.

### 4. Give every option a verdict in its title

The titles carry the answer: CHOSEN, NOT RECOMMENDED, SKIP, PHASE 1 (CHOSEN), PHASE 2, ALTERNATIVE.
Nobody has to read the small print to learn which one won.

### 5. List what each option buys and what it costs

Every option gets a PROS list and a CONS list, in the same place, in the same order. The chosen
option keeps its CONS list. An option with no listed cost is an option nobody examined.

### 6. Keep a number only when it decides the choice

The board answers its own hardest objection with arithmetic rather than argument, such as the bytes
written per message. Put a number on the board only when it settles the choice, and put it inside a
PROS or CONS line, never in a panel of its own. A board full of justification is a board nobody
reads.

### 7. Cite who else does it this way

One PROS line on that board carries a lot of weight: the chosen shape is the one Slack, Discord,
Twilio and Stream use. Precedent is evidence that a shape survives growth, and it costs one line.

### 8. Draw why the rejected option fails

The board does not only say that server-sent events were wrong. It draws four browser tabs each
holding one server worker, and the request that then waits in the queue. One picture replaces a
paragraph.

### 9. Draw the chosen one running, and name the phases

The last frames show the chosen design end to end, with labelled arrows and real values on them, and
then a roadmap strip: phase 1 ships now, phase 2 is the upgrade, phase 3 is the extra. "Later" is
written down, so it is a plan and not a hope.

## The colors

The board carries a key, and the colors mean the same thing on every frame.

| Color | Meaning |
|---|---|
| Green | Chosen |
| Red | Rejected, or a risk |
| Yellow | An alternative, or a cost that was accepted |
| Blue | A later phase |
| Gray | Context |

## Doing this for a Fynd ticket

Follow these steps when a ticket is ready for design.

1. Read the ticket, the product requirements, and the part of the codebase it touches.
2. Write one line at the top of the ticket saying what it is: a feature, a refactor, a fix, or a
   piece of groundwork.
3. Write down the constraints that already exist. Do not design around a guess.
4. Split the ticket into the questions it really asks. Most tickets hold two to four.
5. For each question, write at least two whole options. One option is not a decision.
6. Find the objection that would kill your favorite, and answer it with numbers.
7. Agree the answers with the owner before any code is written.
8. Draw one numbered frame per question in `tickets.excalidraw`.
9. Write the entry in `decisions.md`, including what it costs to change later.
10. Only then write the code.

## Keep it short

Every line on the board is a fragment, not a sentence. Three to five PROS and the same number of
CONS. The reader has to take in a whole frame at a glance, so a frame that needs reading has already
failed. The long form goes in `decisions.md`.

A decision that the ticket does not ask for does not get a frame. Where the database connection
travels inside the code is a choice, but it is not something the ticket asks anyone to deliver, so
it belongs in `decisions.md` and not on the board.

Define every word that a reader outside the project would not know, at the place it first appears.

## What not to put on a ticket board

Do not repeat a drawing that the system board already holds. The nine steps of a discovery run are
section 1 there, and the publish path is section 4. Do not write an issue number on the board,
because a reader cannot be expected to remember it.
