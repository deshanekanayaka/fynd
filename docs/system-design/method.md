# How to draw the system design diagram

This file holds the method, not the diagram. Read it at the start of each drawing day.

The diagram lives in Excalidraw. The style comes from the Kinde system design board, saved in
[docs/reference/kinde-system-design/](../reference/kinde-system-design/). The worked example there is
MarshalDesk, a fictitious artificial intelligence support tool.

## The one idea behind the whole method

A box on the diagram is not a drawing. A box is a thing you must deploy, pay for, and debug at
two in the morning. So the diagram is a decision record. Draw the smallest set of boxes that still
tells the truth, and make each one earn its place.

A senior engineer does not start from technology. Starting from technology gives you a picture of
tools. Starting from people and data gives you a picture of the system.

## The order of work

Do these eight steps in order. Each step uses the output of the one before it.

### Step 1. List the actors

Write every person, clock, or outside system that starts something. Nothing else.

An actor is anyone who makes the system do work. For Fynd the actors are the student, the owner,
and later a schedule. That is three entry arrows, and no diagram needs more entry arrows than it
has actors.

Do not list databases here. A database never starts anything. It waits.

### Step 2. Walk one real journey end to end

Pick one actor and one thing they want. Follow the data from the first click to the last pixel.

Write down every place the data stops, changes shape, or waits. A stop is a candidate box. A
journey that produces two stops needs two boxes, however big the product feels.

Walk the owner journey and the pipeline journey too. Three walks give you the full candidate list.

### Step 3. Group the stops into frames

A frame is a colored rectangle around several boxes. The grouping rule is the part people get wrong.

Do not group by topic. Group by boundary. Two boxes belong in one frame when all three of these
are true:

- They run on the same host.
- They fail together.
- They appear on the same bill.

That rule is why the MarshalDesk board puts the chat widget and the dashboard in one frame, and the
database and the background jobs in another. The frames are failure boundaries wearing colors.

### Step 4. Name each frame after the real product

Write the runtime next to the frame name, for example "App, Next.js on Vercel" or "Data, Neon".

A frame with no named runtime is a wish and not a design. If you cannot name the product, you have
not made the decision yet. Mark the frame as open and move on.

### Step 5. Draw only the arrows that carry data

An arrow means data moves. Draw no arrow for a thing that merely relates to another thing.

Label every arrow with two facts: what moves, and who starts the move. Direction is the whole point.
A read path and a write path that look the same on paper hide the bug you will spend a weekend on.

Give the arrow kinds different colors, and put the color meanings in a legend. Three or four kinds
is the limit. The MarshalDesk legend separates the visitor request, the background work, the token,
and the read plus write.

### Step 6. Draw the failure case for every frame

Ask one question at each frame: what does the student see when this frame is down?

Write the answer under the frame in small text. The answer is a requirement. For Fynd, the answer
"the catalog still serves" is where NFR9 came from, and it changes how pages are built.

A frame with no answer is a frame you will discover in production.

### Step 7. Give the risky part its own frame, at full detail

One concept per frame. The overview frame stays shallow on purpose.

Then pick the part where the order of operations decides correctness, and draw it alone, numbered.
MarshalDesk does this for its middleware ladder, four checks in a fixed order. Fynd has the same
shape in the validation ladder, where the cheap hard checks run before the paid judge.

Draw that frame second, right after the overview. It carries most of the project risk.

### Step 8. Write the small notes

Under each box, write the one fact a reader cannot guess from the picture.

A good note states a limit, a cost, or a surprise. "The free tier pauses after five minutes of no
traffic" is a note. "This is the database" is not a note, because the box already says so.

These notes are where the design actually lives. The boxes are the index.

## Two habits that separate a good diagram from a pretty one

State what you left out. Add a short "not in this diagram" list in a corner. A reader cannot tell
the difference between a thing you decided against and a thing you forgot.

Keep the laziest version that is still true. Every extra box costs a deploy, a bill, and a failure
mode. When two layouts both tell the truth, the one with fewer boxes is the correct one.

## What Fynd skips from the reference board

The MarshalDesk board holds three areas Fynd has no use for. They are the authentication service,
the payment service, and the realtime chat layer. Do not copy a frame because the reference has one.

## Decisions made so far

| Decision | Why |
|---|---|
| Draw the overview frame first, at low detail | It tells us how many detail frames the project needs. |
| Three running pieces in the first version: a pipeline script on the laptop, a hosted site, one database | No queue and no second host. Scheduled runs move the same script into a worker later. |
