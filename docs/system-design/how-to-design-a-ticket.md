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

### 6. Answer the objection with arithmetic

The board asks the obvious objection out loud: "Can't one row per message be too many rows?" The
answer is "No", and under it sit the numbers. Bytes written per message, a bar chart of the two
options at 10, 100, 300 and 1000 messages, and a table of users, conversations, messages per year
and size per year.

Do this for the one objection that would kill the choice. Numbers end the argument that prose
cannot.

### 7. Cite who else does it this way

Two lines on that board carry a lot of weight: the chosen shape is the one Slack, Discord, Twilio
and Stream use, and Discord stores billions of messages as one row each. Precedent is evidence that
the shape survives growth.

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
2. Write down the constraints that already exist. Do not design around a guess.
3. Split the ticket into the questions it really asks. Most tickets hold two to four.
4. For each question, write at least two whole options. One option is not a decision.
5. Find the objection that would kill your favorite, and answer it with numbers.
6. Agree the answers with the owner before any code is written.
7. Draw one numbered frame per question in `tickets.excalidraw`.
8. Write the entry in `decisions.md`, including what it costs to change later.
9. Only then write the code.

## What not to put on a ticket board

Do not repeat a drawing that the system board already holds. The nine steps of a discovery run are
section 1 there, and the publish path is section 4. Do not write an issue number on the board,
because a reader cannot be expected to remember it.
